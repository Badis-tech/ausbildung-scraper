"""
Production Configuration
Environment-specific settings for deployment
"""

import os
from datetime import timedelta

class Config:
    """Base configuration"""
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    FLASK_ENV = os.environ.get('FLASK_ENV') or 'production'

    # Database
    DATABASE_PATH = os.environ.get('DATABASE_PATH') or 'nursing_jobs.db'

    # Server
    HOST = os.environ.get('HOST') or '0.0.0.0'
    PORT = int(os.environ.get('PORT') or 5000)
    DEBUG = os.environ.get('DEBUG') or False

    # Rate Limiting (for scraper politeness)
    SCRAPER_DELAY = float(os.environ.get('SCRAPER_DELAY') or 1.5)
    MAX_JOBS_PER_KEYWORD = int(os.environ.get('MAX_JOBS_PER_KEYWORD') or 20)

    # Security
    SESSION_COOKIE_SECURE = True  # HTTPS only
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # CORS (adjust for your domain)
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')

    # File Upload
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max

    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL') or 'INFO'


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'
    SESSION_COOKIE_SECURE = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'
    # Override with environment variables in production


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DATABASE_PATH = ':memory:'  # In-memory database for tests


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': ProductionConfig
}


def get_config():
    """Get configuration based on environment"""
    env = os.environ.get('FLASK_ENV', 'production')
    return config.get(env, config['default'])
