from flask import jsonify
from src.database import get_url, get_click_stats
from datetime import datetime
from logging_middleware.logger import Log

def get_url_stats(shortcode):
    """Retrieve statistics for a shortened URL."""
    Log('backend', 'info', 'handler', f"Fetching stats for shortcode: {shortcode}")
    
    result = get_url(shortcode)
    if not result:
        Log('backend', 'error', 'handler', f"Shortcode not found: {shortcode}")
        return jsonify({'error': 'Shortcode not found'}), 404

    original_url, created_at, expires_at, click_count = result
    if datetime.utcnow() > expires_at:
        Log('backend', 'warn', 'handler', f"Stats requested for expired shortcode: {shortcode}")

    try:
        clicks = get_click_stats(shortcode)
        click_data = [
            {
                'timestamp': click[0].isoformat() + 'Z',
                'referrer': click[1],
                'country': click[2]
            } for click in clicks
        ]

        response = {
            'shortcode': shortcode,
            'original_url': original_url,
            'created_at': created_at.isoformat() + 'Z',
            'expires_at': expires_at.isoformat() + 'Z',
            'click_count': click_count,
            'clicks': click_data
        }
        Log('backend', 'info', 'handler', f"Returning stats for shortcode: {shortcode}")
        return jsonify(response), 200
    except Exception as e:
        Log('backend', 'error', 'db', f"Database error while fetching stats: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500