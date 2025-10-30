#!/usr/bin/env python3
"""Script to run the AI Image Match Game server"""

import sys
import os
import logging
from pathlib import Path

# Add the src directory to the Python path
src_dir = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_dir))

from web_server import run_server
from config import SERVER_HOST, SERVER_PORT, LOG_LEVEL, LOG_FORMAT


def setup_logging():
    """Configure logging"""
    logging.basicConfig(level=getattr(logging, LOG_LEVEL.upper()), format=LOG_FORMAT)


def main():
    """Main entry point"""
    setup_logging()
    logger = logging.getLogger(__name__)

    try:
        logger.info("Starting AI Image Match Game server")
        run_server()
    except KeyboardInterrupt:
        logger.info("Server shutdown requested")
    except Exception as e:
        logger.error(f"Server error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
