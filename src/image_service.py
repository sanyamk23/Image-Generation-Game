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
    IMAGE_COMPARISON_SIZE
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
    height: Optional[int] = None
) -> str:
    """
    Generate an image using Stable Horde API.

    Args:
        prompt: The text prompt for image generation.
        steps: Number of inference steps (optional, uses default if not provided).
        cfg_scale: Classifier-free guidance scale (optional).
        width: Image width (optional).
        height: Image height (optional).

    Returns:
        URL of the generated image.

    Raises:
        ImageGenerationError: If image generation fails.
    """
    headers = {"apikey": STABLE_HORDE_API_KEY}

    # Merge provided params with defaults
    params = DEFAULT_GENERATION_PARAMS.copy()
    if steps is not None:
        params['steps'] = steps
    if cfg_scale is not None:
        params['cfg_scale'] = cfg_scale
    if width is not None:
        params['width'] = width
    if height is not None:
        params['height'] = height

    payload = {
        "prompt": prompt,
        "params": params,
        "nsfw": False,
    }

    try:
        logger.info(f"Submitting image generation job for prompt: {prompt[:50]}...")
        response = requests.post(f"{STABLE_HORDE_BASE_URL}/generate/async", json=payload, headers=headers)
        response.raise_for_status()
        response_data = response.json()

        job_id = response_data.get("id")
        if not job_id:
            raise ImageGenerationError("No job ID in response")

        logger.info(f"Job submitted with ID: {job_id}")

        # Poll for completion
        while True:
            check_response = requests.get(f"{STABLE_HORDE_BASE_URL}/generate/status/{job_id}")
            check_response.raise_for_status()
            status = check_response.json()

            if status.get("done", False):
                generations = status.get("generations", [])
                if generations and generations[0].get("img"):
                    image_url = generations[0]["img"]
                    logger.info("Image generated successfully")
                    return image_url
                else:
                    raise ImageGenerationError("No image URL in completed job")

            logger.debug("Waiting for image generation...")
            import time
            time.sleep(5)

    except requests.RequestException as e:
        logger.error(f"API request failed: {str(e)}")
        raise ImageGenerationError(f"Failed to generate image: {str(e)}")


def download_image(url: str) -> Image.Image:
    """
    Download an image from a URL.

    Args:
        url: URL of the image to download.

    Returns:
        PIL Image object.

    Raises:
        ImageProcessingError: If download or image processing fails.
    """
    try:
        logger.debug(f"Downloading image from: {url}")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return Image.open(io.BytesIO(response.content))
    except (requests.RequestException, IOError) as e:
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
        img1 = image1.convert('L').resize(IMAGE_COMPARISON_SIZE)
        img2 = image2.convert('L').resize(IMAGE_COMPARISON_SIZE)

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
