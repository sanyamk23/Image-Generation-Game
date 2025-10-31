"""Image generation and processing services"""

import logging
import requests
from PIL import Image
import io
from skimage.metrics import structural_similarity as ssim
import numpy as np
from typing import Optional, Tuple
from .config import (
    STABLE_HORDE_API_KEY,
    STABLE_HORDE_BASE_URL,
    DEFAULT_GENERATION_PARAMS,
    IMAGE_COMPARISON_SIZE,
)

logger = logging.getLogger(__name__)


class ImageGenerationError(Exception):
    """Exception raised for image generation failures"""

    pass


class ImageProcessingError(Exception):
    """Exception raised for image processing failures"""

    pass


def generate_image(
    prompt: str,
    steps: Optional[int] = None,
    cfg_scale: Optional[float] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
) -> str:
    """
    Generate an image using Stable Horde API.

    Args:
        prompt: The text prompt for image generation.
        steps: Number of inference steps (optional, defaults from config).
        cfg_scale: Guidance scale (optional, defaults from config).
        width: Image width (optional, defaults from config).
        height: Image height (optional, defaults from config).

    Returns:
        URL of the generated image.

    Raises:
        ImageGenerationError: If generation fails.
    """
    if not STABLE_HORDE_API_KEY:
        raise ImageGenerationError("Stable Horde API key not configured")

    steps = steps or DEFAULT_GENERATION_PARAMS.get("steps", 30)
    cfg_scale = cfg_scale or DEFAULT_GENERATION_PARAMS.get("cfg_scale", 7.0)
    width = width or DEFAULT_GENERATION_PARAMS.get("width", 1024)
    height = height or DEFAULT_GENERATION_PARAMS.get("height", 1024)
    sampler = DEFAULT_GENERATION_PARAMS.get("sampler_name", "k_lms")
    seed = DEFAULT_GENERATION_PARAMS.get("seed", "-1")

    headers = {"apikey": STABLE_HORDE_API_KEY, "Content-Type": "application/json"}
    payload = {
        "prompt": prompt,
        "params": {
            "steps": steps,
            "cfg_scale": cfg_scale,
            "sampler_name": sampler,
            "width": width,
            "height": height,
            "seed": seed,
        },
        "nsfw": False,
    }

    try:
        logger.info("Submitting job to Stable Horde")
        resp = requests.post(
            f"{STABLE_HORDE_BASE_URL}/generate/async",
            json=payload,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        job_id = data.get("id")
        if not job_id:
            raise ImageGenerationError(f"Stable Horde: missing job id in response: {data}")

        # Poll for completion with bounded timeout
        import time
        start = time.time()
        status_url = f"{STABLE_HORDE_BASE_URL}/generate/status/{job_id}"
        while True:
            if time.time() - start > 180:  # 3 minutes timeout
                raise ImageGenerationError("Stable Horde: generation timed out")
            check = requests.get(status_url, headers=headers, timeout=30)
            check.raise_for_status()
            status = check.json()
            if status.get("done"):
                gens = status.get("generations") or []
                if gens and gens[0].get("img"):
                    image_url = gens[0]["img"]
                    logger.info("Stable Horde image generated: %s", image_url)
                    return image_url
                raise ImageGenerationError(
                    f"Stable Horde: completed but no image url: {status}"
                )
            time.sleep(5)
    except requests.RequestException as e:
        raise ImageGenerationError(f"Stable Horde request failed: {e}")


def generate_image(
    prompt: str,
    steps: Optional[int] = None,
    cfg_scale: Optional[float] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
) -> str:
    """
    Generate an image using Stable Horde API.
    """
    if not STABLE_HORDE_API_KEY:
        raise ImageGenerationError("Stable Horde API key not configured")

    # Resolve parameters with defaults
    steps = steps or DEFAULT_GENERATION_PARAMS.get("steps", 30)
    cfg_scale = cfg_scale or DEFAULT_GENERATION_PARAMS.get("cfg_scale", 7.0)
    width = width or DEFAULT_GENERATION_PARAMS.get("width", 1024)
    height = height or DEFAULT_GENERATION_PARAMS.get("height", 1024)
    sampler = DEFAULT_GENERATION_PARAMS.get("sampler_name", "k_lms")
    seed = DEFAULT_GENERATION_PARAMS.get("seed", "-1")

    headers = {"apikey": STABLE_HORDE_API_KEY, "Content-Type": "application/json"}
    payload = {
        "prompt": prompt,
        "params": {
            "steps": steps,
            "cfg_scale": cfg_scale,
            "sampler_name": sampler,
            "width": width,
            "height": height,
            "seed": seed,
        },
        "nsfw": False,
    }

    try:
        logger.info("Submitting job to Stable Horde")
        resp = requests.post(
            f"{STABLE_HORDE_BASE_URL}/generate/async",
            json=payload,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        job_id = data.get("id")
        if not job_id:
            raise ImageGenerationError(f"Stable Horde: missing job id in response: {data}")

        # Poll for completion with bounded timeout
        import time
        start = time.time()
        status_url = f"{STABLE_HORDE_BASE_URL}/generate/status/{job_id}"
        while True:
            if time.time() - start > 180:  # 3 minutes timeout
                raise ImageGenerationError("Stable Horde: generation timed out")
            check = requests.get(status_url, headers=headers, timeout=30)
            check.raise_for_status()
            status = check.json()
            if status.get("done"):
                gens = status.get("generations") or []
                if gens and gens[0].get("img"):
                    image_url = gens[0]["img"]
                    logger.info("Stable Horde image generated: %s", image_url)
                    return image_url
                raise ImageGenerationError(
                f"Stable Horde: completed but no image url: {status}"
                )
            time.sleep(5)
    except requests.RequestException as e:
        raise ImageGenerationError(f"Stable Horde request failed: {e}")


def download_image(url: str) -> Image.Image:
    """
    Download an image from a URL or handle data URLs.

    Args:
        url: URL of the image to download or data URL.

    Returns:
        PIL Image object.

    Raises:
        ImageProcessingError: If download or image processing fails.
    """
    try:
        logger.debug(f"Downloading image from: {url}")
        if url.startswith("data:"):
            # Handle data URLs
            import base64

            header, encoded = url.split(",", 1)
            if "base64" in header:
                image_data = base64.b64decode(encoded)
            else:
                image_data = encoded.encode("utf-8")
            return Image.open(io.BytesIO(image_data))
        else:
            # Regular URL
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return Image.open(io.BytesIO(response.content))
    except (requests.RequestException, IOError, ValueError) as e:
        logger.error(f"Failed to download image from {url}: {str(e)}")
        raise ImageProcessingError(f"Failed to download image: {str(e)}")


def calculate_similarity(image1: Image.Image, image2: Image.Image) -> float:
    """
    Calculate structural similarity between two images.

    Args:
        image1: First PIL Image.
        image2: Second PIL Image.

    Returns:
        Similarity percentage (0-100).

    Raises:
        ImageProcessingError: If similarity calculation fails.
    """
    try:
        logger.debug("Calculating image similarity")

        # Convert to grayscale and resize
        img1 = image1.convert("L").resize(IMAGE_COMPARISON_SIZE)
        img2 = image2.convert("L").resize(IMAGE_COMPARISON_SIZE)

        # Convert to numpy arrays
        img1_array = np.array(img1, dtype=np.float64)
        img2_array = np.array(img2, dtype=np.float64)

        # Calculate SSIM
        score, _ = ssim(img1_array, img2_array, full=True, data_range=255.0)

        # Convert to percentage
        percentage = max(0.0, min(100.0, score * 100.0))
        logger.info(f"Image similarity calculated: {percentage:.2f}%")
        return round(percentage, 2)

    except Exception as e:
        logger.error(f"Failed to calculate similarity: {str(e)}")
        raise ImageProcessingError(f"Failed to calculate similarity: {str(e)}")


def compare_images(target_url: str, generated_url: str) -> float:
    """
    Compare two images from URLs and return similarity score.

    Args:
        target_url: URL of the target image.
        generated_url: URL of the generated image.

    Returns:
        Similarity percentage (0-100).

    Raises:
        ImageProcessingError: If image comparison fails.
    """
    try:
        logger.info("Comparing images from URLs")

        # Download both images
        target_image = download_image(target_url)
        generated_image = download_image(generated_url)

        # Calculate similarity
        return calculate_similarity(target_image, generated_image)

    except (ImageProcessingError, ImageGenerationError) as e:
        logger.error(f"Image comparison failed: {str(e)}")
        raise ImageProcessingError(f"Failed to compare images: {str(e)}")
