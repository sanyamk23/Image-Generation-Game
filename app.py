"""
Text-to-Image Generation Game

A pure Python web application using http.server that implements a text-to-image generation game with multiple levels.
Users select a level, view a target image, enter prompts within a limit, generate an image,
and receive a similarity score compared to the target image.

Author: BLACKBOXAI
License: MIT
"""

import os
import logging
import requests
import json
import urllib.parse
import sys

sys.path.insert(0, "./venv/lib/python3.12/site-packages")
from http.server import HTTPServer, BaseHTTPRequestHandler
from PIL import Image
import io
from skimage.metrics import structural_similarity as ssim
import numpy as np
import mimetypes

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Stable Horde API configuration
STABLE_HORDE_API_KEY = "HalvGmZrjNFi4E1sfqnEfw"  # Replace with your API key
STABLE_HORDE_BASE_URL = "https://stablehorde.net/api/v2"

# Game levels configuration
LEVELS = {
    1: {
        "name": "Easy",
        "target_image_url": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1024&h=1024&fit=crop",
        "prompt_limit": 3,
        "description": "Simple scene with 3 prompt attempts",
    },
    2: {
        "name": "Medium",
        "target_image_url": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1024&h=1024&fit=crop",
        "prompt_limit": 5,
        "description": "Moderate complexity with 5 prompt attempts",
    },
    3: {
        "name": "Hard",
        "target_image_url": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1024&h=1024&fit=crop",
        "prompt_limit": 7,
        "description": "Complex scene with 7 prompt attempts",
    },
}


def generate_image(prompt, steps=30, cfg_scale=7, width=1024, height=1024):
    """
    Generate an image using Stable Horde API.

    Args:
        prompt (str): The text prompt for image generation.
        steps (int): Number of inference steps.
        cfg_scale (float): Classifier-free guidance scale.
        width (int): Image width.
        height (int): Image height.

    Returns:
        str: URL of the generated image, or None if failed.
    """
    headers = {"apikey": STABLE_HORDE_API_KEY}

    payload = {
        "prompt": prompt,
        "params": {
            "steps": steps,
            "cfg_scale": cfg_scale,
            "sampler_name": "k_lms",
            "width": width,
            "height": height,
            "seed": "-1",
        },
        "nsfw": False,
    }

    try:
        response = requests.post(
            f"{STABLE_HORDE_BASE_URL}/generate/async", json=payload, headers=headers
        )
        response.raise_for_status()
        response_data = response.json()

        job_id = response_data.get("id")
        if not job_id:
            logger.error("No job ID in response: %s", response_data)
            return None

        logger.info("Job submitted with ID: %s", job_id)

        # Poll for completion
        while True:
            check_response = requests.get(
                f"{STABLE_HORDE_BASE_URL}/generate/status/{job_id}"
            )
            check_response.raise_for_status()
            status = check_response.json()

            if status.get("done", False):
                generations = status.get("generations", [])
                if generations and generations[0].get("img"):
                    image_url = generations[0]["img"]
                    logger.info("Image generated successfully: %s", image_url)
                    return image_url
                else:
                    logger.error("No image URL in completed job: %s", status)
                    return None

            logger.info("Waiting for image generation...")
            import time

            time.sleep(5)

    except Exception as e:
        # Catch broad exceptions (including mocked Exceptions in tests)
        logger.error("Error generating image: %s", str(e))
        return None


def download_image(url):
    """
    Download an image from a URL and return as PIL Image.

    Args:
        url (str): URL of the image.

    Returns:
        PIL.Image: The downloaded image, or None if failed.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()

        content = response.content

        # If we received raw bytes, wrap in BytesIO for PIL.
        if isinstance(content, (bytes, bytearray)):
            return Image.open(io.BytesIO(content))

        # Otherwise, try to let PIL handle file-like objects or mocks (useful in tests).
        try:
            return Image.open(content)
        except Exception:
            # Fall back: attempt BytesIO if content can be converted to bytes
            try:
                return Image.open(io.BytesIO(bytes(content)))
            except Exception as e:
                logger.error("Error opening image content from %s: %s", url, str(e))
                return None

    except Exception as e:
        # Catch broad exceptions (including mocked Exceptions in tests)
        logger.error("Error downloading image from %s: %s", url, str(e))
        return None


def calculate_similarity(image1, image2):
    """
    Calculate structural similarity between two images.

    Args:
        image1 (PIL.Image): First image.
        image2 (PIL.Image): Second image.

    Returns:
        float: Similarity percentage (0-100), or None if failed.
    """
    try:
        # Convert to grayscale and resize to same size
        img1 = image1.convert("L").resize((256, 256))
        img2 = image2.convert("L").resize((256, 256))

        # Convert to numpy arrays
        img1_array = np.array(img1)
        img2_array = np.array(img2)

        # Calculate SSIM
        score, _ = ssim(img1_array, img2_array, full=True, data_range=255)

        # Convert to percentage
        percentage = max(0, min(100, score * 100))
        return round(percentage, 2)

    except Exception as e:
        logger.error("Error calculating similarity: %s", str(e))
        return None


class GameRequestHandler(BaseHTTPRequestHandler):
    """Custom request handler for the text-to-image game."""

    def do_GET(self):
        """Handle GET requests."""
        if self.path == "/" or self.path == "/index.html":
            self.serve_index()
        elif self.path.startswith("/level/"):
            self.serve_level()
        elif self.path.startswith("/static/"):
            self.serve_static()
        else:
            self.send_error(404, "Page not found")

    def do_POST(self):
        """Handle POST requests."""
        if self.path == "/generate":
            self.handle_generate()
        else:
            self.send_error(404, "Endpoint not found")

    def serve_index(self):
        """Serve the index page with level selection."""
        try:
            with open("templates/index.html", "r") as f:
                template = f.read()
        except FileNotFoundError:
            self.send_error(500, "Template not found")
            return

        # Generate level cards dynamically
        level_cards = ""
        for level_id, level in LEVELS.items():
            difficulty_class = (
                "easy" if level_id == 1 else "medium" if level_id == 2 else "hard"
            )
            level_cards += f"""
            <div class="level-card">
                <h2>Level {level_id}</h2>
                <span class="level-difficulty {difficulty_class}">
                    {level['name']}
                </span>
                <p class="description">{level['description']}</p>
                <div class="level-stats">
                    <span>🎯 {level['prompt_limit']} Prompts</span>
                    <span>⭐ Match Score</span>
                </div>
                <a href="/level/{level_id}" class="level-button">Start Challenge</a>
            </div>
        """

        # Replace the placeholder
        content = template.replace(
            "<!-- Level cards will be inserted here by the server -->", level_cards
        )

        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(content.encode())

    def serve_level(self):
        """Serve the level page with dynamic content."""
        try:
            level_id = int(self.path.split("/")[-1])
            if level_id not in LEVELS:
                self.send_error(404, "Level not found")
                return

            level_data = LEVELS[level_id]

            # Read template
            with open("templates/level.html", "r") as f:
                template = f.read()

            # Replace placeholders
            content = template.replace("{{ level_id }}", str(level_id))
            content = content.replace("{{ level.name }}", level_data["name"])
            content = content.replace(
                "{{ level.target_image_url }}", level_data["target_image_url"]
            )
            content = content.replace(
                "{{ level.prompt_limit }}", str(level_data["prompt_limit"])
            )

        except (ValueError, FileNotFoundError):
            self.send_error(500, "Error loading level")
            return

        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(content.encode())

    def serve_static(self):
        """Serve static files."""
        filepath = self.path[1:]  # Remove leading /
        if os.path.exists(filepath):
            self.send_response(200)
            mime_type, _ = mimetypes.guess_type(filepath)
            if mime_type:
                self.send_header("Content-type", mime_type)
            self.end_headers()
            with open(filepath, "rb") as f:
                self.wfile.write(f.read())
        else:
            self.send_error(404, "File not found")

    def handle_generate(self):
        """Handle image generation and comparison."""
        import cgi

        form = cgi.FieldStorage(
            fp=self.rfile,
            headers=self.headers,
            environ={
                "REQUEST_METHOD": "POST",
                "CONTENT_TYPE": self.headers.get("Content-Type", ""),
            },
        )

        level_id = int(form.getvalue("level_id", 0))
        prompts = form.getlist("prompt")

        if level_id not in LEVELS:
            self.send_json_response({"error": "Invalid level"}, 400)
            return

        level_data = LEVELS[level_id]
        prompt_limit = level_data["prompt_limit"]

        if len(prompts) > prompt_limit:
            self.send_json_response(
                {"error": f"Too many prompts. Limit is {prompt_limit}"}, 400
            )
            return

        # Filter out empty prompts and join
        valid_prompts = [p.strip() for p in prompts if p.strip()]
        if not valid_prompts:
            self.send_json_response({"error": "At least one prompt is required"}, 400)
            return

        combined_prompt = ", ".join(valid_prompts)

        # Generate image
        generated_image_url = generate_image(combined_prompt)
        if not generated_image_url:
            self.send_json_response({"error": "Failed to generate image"}, 500)
            return

        # Download images
        target_image = download_image(level_data["target_image_url"])
        generated_image = download_image(generated_image_url)

        if not target_image or not generated_image:
            self.send_json_response(
                {"error": "Failed to download images for comparison"}, 500
            )
            return

        # Calculate similarity
        similarity = calculate_similarity(target_image, generated_image)
        if similarity is None:
            self.send_json_response({"error": "Failed to calculate similarity"}, 500)
            return

        self.send_json_response(
            {"generated_image_url": generated_image_url, "similarity": similarity}
        )

    def send_json_response(self, data, status=200):
        """Send a JSON response."""
        self.send_response(status)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())


def run_server(port=8000):
    """Run the HTTP server."""
    server_address = ("", port)
    httpd = HTTPServer(server_address, GameRequestHandler)
    logger.info(f"Server running on port {port}")
    print(f"Server running on http://localhost:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    run_server()
