"""Web server implementation using Python's http.server"""

import http.server
import socketserver
import json
import cgi
import logging
import os
from typing import Dict, Any, Optional
from urllib.parse import urlparse, parse_qs
from .config import (
    SERVER_HOST,
    SERVER_PORT,
    TEMPLATE_DIR,
    STATIC_DIR,
    LEVELS,
    SECRET_KEY,
)
from .image_service import (
    generate_image,
    download_image,
    calculate_similarity,
    ImageGenerationError,
    ImageProcessingError,
)
from .game_service import (
    validate_prompts,
    combine_prompts,
    calculate_score,
    get_level_config,
    GameError,
)

logger = logging.getLogger(__name__)


class GameRequestHandler(http.server.BaseHTTPRequestHandler):
    """Custom request handler for the AI Image Match Game"""

    def __init__(self, *args, **kwargs):
        self.templates_dir = TEMPLATE_DIR
        self.static_dir = STATIC_DIR
        super().__init__(*args, **kwargs)

    def log_message(self, format, *args):
        """Override to use our logger"""
        logger.info(f"{self.address_string()} - {format % args}")

    def do_GET(self):
        """Handle GET requests"""
        try:
            parsed_path = urlparse(self.path)
            path = parsed_path.path

            if path == "/" or path == "/index":
                self.serve_index_page()
            elif path.startswith("/level/"):
                self.serve_level_page(path)
            elif path.startswith("/static/"):
                self.serve_static_file(path)
            elif path == "/welcome":
                self.handle_welcome()
            else:
                self.send_error(404, "Page not found")

        except Exception as e:
            logger.error(f"GET request error: {str(e)}")
            self.send_error(500, "Internal server error")

    def do_POST(self):
        """Handle POST requests"""
        try:
            if self.path == "/generate":
                self.handle_generate_request()
            else:
                self.send_error(404, "Endpoint not found")

        except Exception as e:
            logger.error(f"POST request error: {str(e)}")
            self.send_error(500, "Internal server error")

    def serve_index_page(self):
        """Serve the level selection page"""
        try:
            template_path = os.path.join(self.templates_dir, "index.html")
            with open(template_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Generate level cards HTML
            levels_html = ""
            for level_id, level_data in LEVELS.items():
                difficulty_class = level_data["name"].lower()
                levels_html += f"""
                <div class="level-card">
                    <h2>Level {level_id}: {level_data["name"]}</h2>
                    <span class="level-difficulty {difficulty_class}">{level_data["name"]}</span>
                    <p class="description">{level_data["description"]}</p>
                    <div class="level-stats">
                        <span>Prompts: {level_data["prompt_limit"]}</span>
                    </div>
                    <a href="/level/{level_id}" class="level-button">Play Level {level_id}</a>
                </div>
                """

            # Insert level cards into the template
            content = content.replace(
                "<!-- Level cards will be inserted here by the server -->", levels_html
            )

            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))

        except FileNotFoundError:
            self.send_error(404, "Template not found")
        except Exception as e:
            logger.error(f"Error serving index page: {str(e)}")
            self.send_error(500, "Failed to load page")

    def serve_level_page(self, path: str):
        """Serve a specific level page"""
        try:
            # Extract level ID from path
            parts = path.split("/")
            if len(parts) != 3 or not parts[2].isdigit():
                self.send_error(400, "Invalid level ID")
                return

            level_id = int(parts[2])

            # Validate level exists
            if level_id not in LEVELS:
                self.send_error(404, "Level not found")
                return

            level_data = LEVELS[level_id]

            template_path = os.path.join(self.templates_dir, "level.html")
            with open(template_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Replace template variables
            content = content.replace("{{ level_id }}", str(level_id))
            content = content.replace("{{ level.name }}", level_data["name"])
            content = content.replace(
                "{{ level.target_image_url }}", level_data["target_image_url"]
            )
            content = content.replace(
                "{{ level.prompt_limit }}", str(level_data["prompt_limit"])
            )
            content = content.replace(
                "{{ level.description }}", level_data["description"]
            )

            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))

        except FileNotFoundError:
            self.send_error(404, "Template not found")
        except Exception as e:
            logger.error(f"Error serving level page: {str(e)}")
            self.send_error(500, "Failed to load page")

    def serve_static_file(self, path: str):
        """Serve static files (CSS, JS, images)"""
        try:
            file_path = os.path.join(self.static_dir, path[len("/static/") :])

            # Security check - prevent directory traversal
            if not os.path.abspath(file_path).startswith(
                os.path.abspath(self.static_dir)
            ):
                self.send_error(403, "Access denied")
                return

            if not os.path.exists(file_path):
                self.send_error(404, "File not found")
                return

            # Determine content type
            if file_path.endswith(".css"):
                content_type = "text/css"
            elif file_path.endswith(".js"):
                content_type = "application/javascript"
            elif file_path.endswith((".png", ".jpg", ".jpeg", ".gif")):
                content_type = f'image/{file_path.split(".")[-1]}'
            else:
                content_type = "application/octet-stream"

            with open(file_path, "rb") as f:
                content = f.read()

            self.send_response(200)
            self.send_header("Content-type", content_type)
            self.end_headers()
            self.wfile.write(content)

        except Exception as e:
            logger.error(f"Error serving static file: {str(e)}")
            self.send_error(500, "Failed to load file")

    def handle_generate_request(self):
        """Handle image generation and comparison request"""
        try:
            logger.info("Starting generate request processing")

            # Parse form data
            environ = {
                "REQUEST_METHOD": "POST",
                "CONTENT_LENGTH": self.headers.get("Content-Length", "0"),
            }
            form = cgi.FieldStorage(
                fp=self.rfile, headers=self.headers, environ=environ
            )
            logger.info("Form data parsed")

            # Extract data
            level_id = form.getvalue("level_id")
            if not level_id or not level_id.isdigit():
                logger.error(f"Invalid level ID: {level_id}")
                self.send_json_error("Invalid level ID", 400)
                return

            level_id = int(level_id)
            logger.info(f"Level ID: {level_id}")

            # Get prompts
            prompts = []

            # Check for multiple prompt fields first
            prompt_values = form.getlist("prompt")
            if prompt_values:
                prompts = [p.strip() for p in prompt_values if p.strip()]
            else:
                # Check for indexed prompts
                prompt_index = 0
                while f"prompt[{prompt_index}]" in form:
                    prompt_value = form.getvalue(f"prompt[{prompt_index}]")
                    if prompt_value and prompt_value.strip():
                        prompts.append(prompt_value.strip())
                    prompt_index += 1

            logger.info(f"Prompts received: {prompts}")

            # Validate prompts
            try:
                valid_prompts = validate_prompts(prompts, level_id)
                logger.info(f"Prompts validated: {valid_prompts}")
            except GameError as e:
                logger.error(f"Prompt validation failed: {str(e)}")
                self.send_json_error(str(e), 400)
                return

            # Combine prompts
            combined_prompt = combine_prompts(valid_prompts)
            logger.info(f"Combined prompt: {combined_prompt}")

            # Generate image
            try:
                logger.info("Starting image generation")
                generated_image_url = generate_image(combined_prompt)
                logger.info(f"Image generated: {generated_image_url}")
            except ImageGenerationError as e:
                logger.error(f"Image generation failed: {str(e)}")
                self.send_json_error("Failed to generate image", 500)
                return

            # Get target image URL
            level_config = get_level_config(level_id)
            target_url = level_config["target_image_url"]
            logger.info(f"Target image URL: {target_url}")

            # Calculate similarity
            try:
                logger.info("Starting image comparison")
                similarity = calculate_similarity(
                    download_image(target_url), download_image(generated_image_url)
                )
                logger.info(f"Similarity calculated: {similarity}%")
            except ImageProcessingError as e:
                logger.error(f"Image comparison failed: {str(e)}")
                self.send_json_error("Failed to compare images", 500)
                return

            # Calculate score
            score_info = calculate_score(similarity, level_id, len(valid_prompts))
            logger.info(f"Score calculated: {score_info}")

            # Return response
            response_data = {
                "generated_image_url": generated_image_url,
                "similarity": similarity,
                "score": score_info,
                "prompts_used": len(valid_prompts),
                "level": level_id,
            }

            logger.info("Sending response")
            self.send_json_response(response_data)

        except Exception as e:
            logger.error(f"Generate request error: {str(e)}", exc_info=True)
            self.send_json_error("Internal server error", 500)

    def send_json_response(self, data: Dict[str, Any], status: int = 200):
        """Send JSON response"""
        self.send_response(status)
        self.send_header("Content-type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def send_json_error(self, message: str, status: int = 400):
        """Send JSON error response"""
        self.send_json_response({"error": message}, status)

    def handle_welcome(self):
        """Handle welcome endpoint"""
        logger.info(f"Request received: {self.command} {self.path}")
        response_data = {"message": "Welcome to the AI Image Match Game!"}
        self.send_json_response(response_data)


def run_server(host: str = SERVER_HOST, port: int = SERVER_PORT):
    """Run the web server"""
    server_address = (host, port)

    with socketserver.TCPServer(server_address, GameRequestHandler) as httpd:
        logger.info(f"Server running on http://{host}:{port}")
        print(f"Server running on http://{host}:{port}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            logger.info("Server stopped by user")
            print("\nServer stopped.")


if __name__ == "__main__":
    run_server()
