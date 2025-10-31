# TODO List for Text-to-Image Generation Game (Pure Python + HTML/CSS)

## Step 1: Refactor app.py to use pure Python HTTP server ✅
- Replace Flask with Python's http.server for serving pages and handling requests.
- Implement custom request handler for GET (serve index.html, level.html) and POST (/generate).
- Generate dynamic HTML for level pages using string templates.
- Keep image generation and comparison functions unchanged.

## Step 2: Update templates/index.html ✅
- HTML page for level selection: display 3 level buttons with descriptions (e.g., Level 1: Easy, 3 prompts).

## Step 3: Update templates/level.html ✅
- HTML page for a specific level: display target image, form for entering prompts (up to limit), submit button to generate.

## Step 4: Create static/ directory ✅
- Create static directory for any future static files (e.g., CSS, JS), though currently empty.

## Step 5: Update requirements.txt ✅
- Remove Flask, keep requests, pillow, scikit-image, numpy.

## Step 6: Create README.md ✅
- Provide project description, setup instructions, usage, and any other relevant info for GitHub.

## Step 7: Install dependencies ✅
- Run pip install -r requirements.txt to install required packages (in virtual environment).

## Step 8: Test the application ✅
- Run python app.py, open browser to localhost:8000, test level selection, prompt input, image generation, and comparison.
- Debug any issues with API, image download, or SSIM computation.
- Fixed form data parsing issue in /generate endpoint using cgi.FieldStorage.
