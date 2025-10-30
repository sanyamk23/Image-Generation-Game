"""Game logic and level management"""

import logging
from typing import Dict, Any, List, Optional
from .config import LEVELS

logger = logging.getLogger(__name__)


class GameError(Exception):
    """Exception raised for game-related errors"""
    pass


def get_level_config(level_id: int) -> Dict[str, Any]:
    """
    Get configuration for a specific level.

    Args:
        level_id: The level number (1-3).

    Returns:
        Level configuration dictionary.

    Raises:
        GameError: If level doesn't exist.
    """
    if level_id not in LEVELS:
        raise GameError(f"Invalid level: {level_id}")
    return LEVELS[level_id]


def validate_prompts(prompts: List[str], level_id: int) -> List[str]:
    """
    Validate and filter prompts for a level.

    Args:
        prompts: List of prompt strings.
        level_id: The level number.

    Returns:
        Filtered list of valid prompts.

    Raises:
        GameError: If validation fails.
    """
    level_config = get_level_config(level_id)
    prompt_limit = level_config['prompt_limit']

    # Filter out empty prompts
    valid_prompts = [p.strip() for p in prompts if p.strip()]

    if not valid_prompts:
        raise GameError("At least one prompt is required")

    if len(valid_prompts) > prompt_limit:
        raise GameError(f"Too many prompts. Limit is {prompt_limit}")

    logger.info(f"Validated {len(valid_prompts)} prompts for level {level_id}")
    return valid_prompts


def combine_prompts(prompts: List[str]) -> str:
    """
    Combine multiple prompts into a single prompt.

    Args:
        prompts: List of prompt strings.

    Returns:
        Combined prompt string.
    """
    return ', '.join(prompts)


def calculate_score(similarity: float, level_id: int, prompt_count: int) -> Dict[str, Any]:
    """
    Calculate game score based on similarity and level.

    Args:
        similarity: Similarity percentage (0-100).
        level_id: The level number.
        prompt_count: Number of prompts used.

    Returns:
        Score information dictionary.
    """
    level_config = get_level_config(level_id)
    prompt_limit = level_config['prompt_limit']

    # Base score from similarity
    base_score = similarity

    # Bonus for using fewer prompts
    prompt_bonus = (prompt_limit - prompt_count) * 5.0
    prompt_bonus = max(0, prompt_bonus)

    # Level multiplier
    level_multiplier = level_id * 1.2

    # Final score
    final_score = (base_score + prompt_bonus) * level_multiplier
    final_score = min(1000.0, final_score)  # Cap at 1000

    return {
        'similarity': similarity,
        'base_score': round(base_score, 2),
        'prompt_bonus': round(prompt_bonus, 2),
        'level_multiplier': level_multiplier,
        'final_score': round(final_score, 2),
        'grade': get_grade(final_score)
    }


def get_grade(score: float) -> str:
    """
    Get letter grade based on score.

    Args:
        score: Final score.

    Returns:
        Letter grade (A+, A, B, C, D, F).
    """
    if score >= 900:
        return "A+"
    elif score >= 800:
        return "A"
    elif score >= 700:
        return "B"
    elif score >= 600:
        return "C"
    elif score >= 500:
        return "D"
    else:
        return "F"


def get_available_levels() -> Dict[int, Dict[str, Any]]:
    """
    Get all available levels.

    Returns:
        Dictionary of level configurations.
    """
    return LEVELS.copy()


def is_level_unlocked(level_id: int, completed_levels: Optional[List[int]] = None) -> bool:
    """
    Check if a level is unlocked based on completed levels.

    Args:
        level_id: The level to check.
        completed_levels: List of completed level IDs.

    Returns:
        True if level is unlocked, False otherwise.
    """
    if completed_levels is None:
        completed_levels = []

    # Level 1 is always unlocked
    if level_id == 1:
        return True

    # Other levels require previous levels to be completed
    return (level_id - 1) in completed_levels
