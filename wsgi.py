"""
WSGI Entry Point for Production Servers
Use with Gunicorn, uWSGI, or other WSGI servers
"""

from app import app
from config import get_config
import os

# Load configuration
config = get_config()
app.config.from_object(config)

# For production logging
if not app.debug:
    import logging
    from logging.handlers import RotatingFileHandler

    if not os.path.exists('logs'):
        os.mkdir('logs')

    file_handler = RotatingFileHandler('logs/ausbildung_scraper.log',
                                      maxBytes=10240000, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)

    app.logger.setLevel(logging.INFO)
    app.logger.info('Ausbildung Scraper startup')

if __name__ == "__main__":
    app.run()
