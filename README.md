# Text-to-Image Generation Game

A web-based game where players attempt to recreate target images using text prompts within limited attempts. The game uses AI image generation to create images from user prompts and compares them to predefined target images using structural similarity metrics.

## Features

- **Three Difficulty Levels**: Easy (3 prompts), Medium (5 prompts), Hard (7 prompts)
- **Fast Image Generation**: Uses Hugging Face API (primary) with Stable Horde fallback for AI-powered image creation
- **Similarity Scoring**: Automatic comparison using SSIM (Structural Similarity Index)
- **Responsive Web Interface**: Clean, modern UI built with Flask and vanilla JavaScript
- **Professional Architecture**: Modular codebase with proper separation of concerns

## Architecture

```
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── image_service.py       # Image generation and processing
│   ├── game_service.py        # Game logic and level management
│   └── web_server.py         # Flask application routes
├── templates/
│   ├── index.html            # Level selection page
│   └── level.html            # Game play page
├── static/                   # Static assets (CSS, JS, images)
├── config/
│   └── settings.py           # Application settings
├── scripts/
│   └── run_server.py        # Server startup script
├── tests/
│   └── test_app.py           # Unit tests
├── docs/
│   ├── ARCHITECTURE.md       # Detailed architecture documentation
│   └── CONTRIBUTING.md       # Contribution guidelines
├── requirements.txt          # Python dependencies
├── pyproject.toml           # Project configuration
├── Makefile                 # Build and development tasks
└── README.md                # This file
```

## Prerequisites

- Python 3.8+
- Virtual environment (recommended)

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd text-to-image-game
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up your Stable Horde API key**:
   - Sign up for a free account at [Stable Horde](https://stablehorde.net/)
   - Replace the `STABLE_HORDE_API_KEY` in `app.py` with your API key

5. **Run the application**:
   ```bash
   python app.py
   # or
   python scripts/run_server.py
   ```

6. Open your browser and navigate to `http://localhost:8000`

## Configuration

Key settings in `config/settings.py`:

- `LEVELS`: Game level configurations
- `IMAGE_SIZE`: Generated image dimensions
- `SIMILARITY_THRESHOLD`: Minimum similarity for "success"

## Testing

Run the test suite:

```bash
python -m pytest tests/
```

## Contributing

See [CONTRIBUTING.md](docs/CONTRIBUTING.md) for detailed contribution guidelines.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Stable Horde](https://stablehorde.net/) for AI image generation
- [Unsplash](https://unsplash.com/) for sample target images
- [Flask](https://flask.palletsprojects.com/) for the web framework
