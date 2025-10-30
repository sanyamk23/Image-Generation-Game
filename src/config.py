"""Configuration settings for AI Image Match Game"""

import os
from typing import Dict, Any

# Server Configuration
SERVER_HOST = os.environ.get("SERVER_HOST", "localhost")
SERVER_PORT = int(os.environ.get("SERVER_PORT", "8000"))

# Stable Horde API Configuration
STABLE_HORDE_API_KEY = os.environ.get("STABLE_HORDE_API_KEY", "1GknAs4ZzddHOa5Rik0spA")
STABLE_HORDE_BASE_URL = os.environ.get(
    "STABLE_HORDE_BASE_URL", "https://stablehorde.net/api/v2"
)

# Image Generation Parameters
DEFAULT_GENERATION_PARAMS = {
    "steps": int(os.environ.get("GENERATION_STEPS", "30")),
    "cfg_scale": float(os.environ.get("CFG_SCALE", "7.0")),
    "sampler_name": os.environ.get("SAMPLER_NAME", "k_lms"),
    "width": int(os.environ.get("IMAGE_WIDTH", "1024")),
    "height": int(os.environ.get("IMAGE_HEIGHT", "1024")),
    "seed": os.environ.get("IMAGE_SEED", "-1"),
}

# Game Levels Configuration
LEVELS: Dict[int, Dict[str, Any]] = {
    1: {
        "name": "Easy",
        "target_image_url": os.environ.get(
            "LEVEL1_IMAGE_URL",
            "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1024&h=1024&fit=crop",
        ),
        "prompt_limit": int(os.environ.get("LEVEL1_PROMPT_LIMIT", "3")),
        "description": "Simple scene with 3 prompt attempts",
    },
    2: {
        "name": "Medium",
        "target_image_url": os.environ.get(
            "LEVEL2_IMAGE_URL",
            "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1024&h=1024&fit=crop",
        ),
        "prompt_limit": int(os.environ.get("LEVEL2_PROMPT_LIMIT", "5")),
        "description": "Moderate complexity with 5 prompt attempts",
    },
    3: {
        "name": "Hard",
        "target_image_url": os.environ.get(
            "LEVEL3_IMAGE_URL",
            "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1024&h=1024&fit=crop",
        ),
        "prompt_limit": int(os.environ.get("LEVEL3_PROMPT_LIMIT", "7")),
        "description": "Complex scene with 7 prompt attempts",
    },
}

# Image Processing Configuration
IMAGE_COMPARISON_SIZE = (256, 256)  # Size for SSIM comparison
SIMILARITY_THRESHOLD = 0.0  # Minimum similarity score (0-100)

# Logging Configuration
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Template Configuration
TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "..", "templates")
STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")

# Security Configuration
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
MAX_REQUEST_SIZE = int(os.environ.get("MAX_REQUEST_SIZE", "1048576"))  # 1MB

# Rate Limiting (requests per minute)
RATE_LIMIT_REQUESTS = int(os.environ.get("RATE_LIMIT_REQUESTS", "10"))
RATE_LIMIT_WINDOW = int(os.environ.get("RATE_LIMIT_WINDOW", "60"))  # seconds
