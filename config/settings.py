"""Environment-specific configuration settings"""

import os
from typing import Dict, Any

# Environment
ENVIRONMENT = os.environ.get('ENVIRONMENT', 'development')

# Database Configuration (for future use)
DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///game.db')

# Cache Configuration
CACHE_TYPE = os.environ.get('CACHE_TYPE', 'simple')
CACHE_REDIS_URL = os.environ.get('CACHE_REDIS_URL', 'redis://localhost:6379/0')

# Monitoring
ENABLE_METRICS = os.environ.get('ENABLE_METRICS', 'false').lower() == 'true'
METRICS_PORT = int(os.environ.get('METRICS_PORT', '9090'))

# Feature Flags
ENABLE_ADVANCED_LOGGING = os.environ.get('ENABLE_ADVANCED_LOGGING', 'false').lower() == 'true'
ENABLE_RATE_LIMITING = os.environ.get('ENABLE_RATE_LIMITING', 'true').lower() == 'true'

# External Services
STABLE_HORDE_TIMEOUT = int(os.environ.get('STABLE_HORDE_TIMEOUT', '300'))  # seconds
REQUEST_TIMEOUT = int(os.environ.get('REQUEST_TIMEOUT', '30'))  # seconds

# Performance Tuning
MAX_WORKERS = int(os.environ.get('MAX_WORKERS', '4'))
IMAGE_CACHE_SIZE = int(os.environ.get('IMAGE_CACHE_SIZE', '100'))

# Security
CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Development Settings
if ENVIRONMENT == 'development':
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    RELOAD_ON_CHANGE = True
else:
    DEBUG = False
    LOG_LEVEL = 'INFO'
    RELOAD_ON_CHANGE = False
