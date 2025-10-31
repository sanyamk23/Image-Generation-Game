"""Main entry point for the AI Image Match Game"""

import sys
import logging
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from .web_server import run_server
from .config import SERVER_HOST, SERVER_PORT, LOG_LEVEL, LOG_FORMAT


def setup_logging():
    """Configure application logging"""
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL.upper()),
        format=LOG_FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("game.log", encoding="utf-8"),
        ],
    )


def main():
    """Application entry point"""
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info(
        "Environment: HF=%s, SH=%s, MODEL=%s",
        "<set>" if os.environ.get("HUGGINGFACE_API_KEY") else "<none>",
        "<set>" if os.environ.get("STABLE_HORDE_API_KEY") else "<none>",
        os.environ.get("HUGGINGFACE_MODEL", "<default>")
    )

    try:
        logger.info("AI Image Match Game starting up")
        run_server()
    except KeyboardInterrupt:
        logger.info("Application shutdown requested by user")
    except Exception as e:
        logger.error(f"Application error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
