.PHONY: help install run test clean lint format docs

# Default target
help:
	@echo "Available commands:"
	@echo "  install    Install dependencies"
	@echo "  run        Run the application"
	@echo "  test       Run tests"
	@echo "  clean      Clean up generated files"
	@echo "  lint       Run linting"
	@echo "  format     Format code"
	@echo "  docs       Generate documentation"

# Install dependencies
install:
	pip install -r requirements.txt

# Run the application
run:
	python app.py

# Run tests
test:
	python -m pytest tests/ -v

# Clean up
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache/
	rm -rf dist/
	rm -rf build/

# Lint code
lint:
	flake8 app.py tests/
	pylint app.py tests/ --errors-only

# Format code
format:
	black app.py tests/
	isort app.py tests/

# Generate documentation (placeholder)
docs:
	@echo "Documentation generation not implemented yet"
	@echo "See docs/ directory for manual documentation"

# Development setup
dev-setup: install
	pre-commit install

# Run with debug mode
debug:
	python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
import app
app.run_server()
"

# Test API endpoints
test-api:
	@echo "Testing API endpoints..."
	curl -s http://localhost:8000 | head -5
	@echo "\n---\n"
	curl -s http://localhost:8000/level/1 | grep -o "<title>.*</title>"
	@echo "\n---\n"
	curl -X POST -d "level_id=1&prompt=test" http://localhost:8000/generate | head -1

# Docker commands (if using Docker)
docker-build:
	docker build -t ai-image-match .

docker-run:
	docker run -p 8000:8000 ai-image-match

# Deployment (placeholder)
deploy:
	@echo "Deployment not implemented yet"
	@echo "Consider using Heroku, Railway, or similar platforms"
