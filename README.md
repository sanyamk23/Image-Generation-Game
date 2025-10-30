# Text-to-Image Generation Game

A fun and interactive web application that challenges users to recreate target images using text prompts within limited attempts. Built with Flask and powered by Stable Horde's AI image generation API.

## Features

- **Three Difficulty Levels**: Easy (3 prompts), Medium (5 prompts), Hard (7 prompts)
- **Real-time Image Generation**: Uses Stable Horde API for high-quality AI-generated images
- **Similarity Scoring**: Compares generated images to target images using Structural Similarity Index (SSIM)
- **Responsive Design**: Works on desktop and mobile devices
- **Interactive UI**: Dynamic prompt input with JavaScript

## How to Play

1. Select a difficulty level from the home page
2. View the target image you need to recreate
3. Enter up to the allowed number of text prompts describing the image
4. Click "Generate Image" to create your version
5. See your similarity score and compare your creation to the target

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/text-to-image-game.git
   ```

2. Create a virtual environment (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up your Stable Horde API key:
   - Sign up for a free account at [Stable Horde](https://stablehorde.net/)
   - Replace the `STABLE_HORDE_API_KEY` in `app.py` with your API key

5. Run the application:
   ```bash
   python3 app.py
   ```

6. Open your browser and navigate to `http://localhost:8000`

## Configuration

### API Key
Update the `STABLE_HORDE_API_KEY` variable in `app.py` with your Stable Horde API key.

### Levels
Modify the `LEVELS` dictionary in `app.py` to customize:
- Target image URLs
- Prompt limits
- Level names and descriptions

### Image Generation Parameters
Adjust generation parameters in the `generate_image` function:
- `steps`: Number of inference steps (higher = better quality, slower)
- `cfg_scale`: Classifier-free guidance scale
- `width` and `height`: Image dimensions

## Dependencies

- Requests: HTTP library for API calls
- Pillow: Image processing
- Scikit-Image: Image similarity calculation
- NumPy: Numerical computations

## Project Structure

```
text-to-image-game/
├── app.py                 # Main Python HTTP server application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── TODO.md               # Development tasks
├── templates/
│   ├── index.html        # Level selection page
│   └── level.html        # Game page for each level
└── static/               # Static files (CSS, JS, images)
```

## API Usage

This application uses the Stable Horde API for image generation. Please respect their terms of service and usage limits.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [Stable Horde](https://stablehorde.net/) for providing the image generation API
- [Unsplash](https://unsplash.com/) for sample target images
- [Flask](https://flask.palletsprojects.com/) for the web framework
