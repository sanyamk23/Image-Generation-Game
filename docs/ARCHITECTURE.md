# Architecture Overview

## System Architecture

The AI Image Match Game is built as a pure Python web application using the built-in `http.server` module, providing a lightweight and dependency-free server implementation.

### Core Components

#### 1. HTTP Server (`app.py`)
- **GameRequestHandler**: Custom request handler extending `BaseHTTPRequestHandler`
- **Routes**:
  - `GET /`: Serves level selection page
  - `GET /level/<id>`: Serves game page for specific level
  - `POST /generate`: Handles image generation and comparison

#### 2. Image Generation Module
- **Stable Horde API Integration**: Asynchronous image generation
- **Polling Mechanism**: Monitors generation status until completion
- **Error Handling**: Robust API interaction with retry logic

#### 3. Image Comparison Engine
- **SSIM Algorithm**: Structural Similarity Index using scikit-image
- **Preprocessing**: Image resizing and grayscale conversion for comparison
- **Scoring**: Percentage-based similarity calculation

#### 4. Template System
- **Dynamic HTML Generation**: Server-side template rendering
- **Level Configuration**: JSON-like data structure for game levels
- **Responsive Design**: CSS-based mobile-friendly interface

### Data Flow

```
User Request → HTTP Server → Route Handler → Business Logic → Template Rendering → Response
                                      ↓
                               Image Generation API
                                      ↓
                            Similarity Comparison
                                      ↓
                                 Result Display
```

### Key Design Decisions

#### Pure Python HTTP Server
- **Pros**: No external dependencies, lightweight, full control
- **Cons**: Manual request parsing, no built-in templating
- **Rationale**: Keep dependencies minimal, educational value

#### Client-Side JavaScript
- **Dynamic Forms**: Add/remove prompt inputs without page reload
- **AJAX Requests**: Asynchronous image generation and result display
- **Progressive Enhancement**: Works without JavaScript (basic functionality)

#### Image Processing Pipeline
- **Download**: Fetch images from URLs (generated and target)
- **Preprocessing**: Convert to grayscale, resize for consistent comparison
- **Comparison**: SSIM calculation with error handling

### Security Considerations

- **Input Validation**: Sanitize user prompts and level IDs
- **API Key Protection**: Store sensitive credentials securely
- **Rate Limiting**: Respect API provider limits
- **Error Handling**: Prevent information leakage in error messages

### Performance Optimizations

- **Image Caching**: Consider caching frequently used target images
- **Async Processing**: Non-blocking image generation polling
- **Efficient Algorithms**: Optimized SSIM computation
- **Minimal DOM**: Lightweight HTML structure

### Extensibility

- **Modular Design**: Easy to add new levels or change APIs
- **Configuration-Driven**: Level settings in data structures
- **Plugin Architecture**: Potential for different generation backends
- **Template System**: Flexible UI customization

### Deployment Considerations

- **Containerization**: Docker support for easy deployment
- **Environment Variables**: Configuration through env vars
- **Static File Serving**: Efficient handling of CSS/JS assets
- **Logging**: Comprehensive logging for monitoring and debugging
