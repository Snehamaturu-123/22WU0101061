from flask import Flask
from src.shortener import create_short_url, redirect_url
from src.analytics import get_url_stats
from src.middleware.logger import setup_logging
from src.database import init_db
from logging_middleware.logger import Log

app = Flask(__name__)

# Initialize database
init_db()
Log('backend', 'info', 'db', 'Database initialized successfully')

# Setup logging middleware
setup_logging()

# Register routes
app.route('/shorturls', methods=['POST'])(create_short_url)
app.route('/<shortcode>')(redirect_url)
app.route('/shorturls/<shortcode>', methods=['GET'])(get_url_stats)

if __name__ == '__main__':
    Log('backend', 'info', 'route', 'Starting Flask application')
    app.run(host='0.0.0.0', port=5000)