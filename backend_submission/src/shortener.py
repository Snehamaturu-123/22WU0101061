from flask import request, jsonify, redirect, abort
import string
import random
import urllib.parse
import re
from datetime import datetime
import geoip2.database
from ua_parser import user_agent_parser
from config.config import GEOIP_DB_PATH, DATABASE_PATH
from src.database import store_url, get_url, increment_click_count, store_click
from logging_middleware.logger import Log
import sqlite3

geoip_reader = geoip2.database.Reader(GEOIP_DB_PATH)

def generate_shortcode(length=6):
    """Generate a random unique shortcode."""
    characters = string.ascii_letters + string.digits
    with sqlite3.connect(DATABASE_PATH) as conn:
        while True:
            shortcode = ''.join(random.choice(characters) for _ in range(length))
            cursor = conn.execute('SELECT shortcode FROM urls WHERE shortcode = ?', (shortcode,))
            if not cursor.fetchone():
                Log('backend', 'info', 'utils', f"Generated unique shortcode: {shortcode}")
                return shortcode
            Log('backend', 'debug', 'utils', f"Shortcode collision detected: {shortcode}, retrying")

def validate_url(url):
    """Validate URL format."""
    try:
        result = urllib.parse.urlparse(url)
        is_valid = all([result.scheme, result.netloc]) and result.scheme in ['http', 'https']
        Log('backend', 'debug', 'utils', f"URL validation {'successful' if is_valid else 'failed'} for: {url}")
        return is_valid
    except Exception as e:
        Log('backend', 'error', 'utils', f"URL validation error for {url}: {str(e)}")
        return False

def validate_shortcode(shortcode):
    """Validate custom shortcode format."""
    is_valid = bool(shortcode and re.match('^[a-zA-Z0-9]{4,10}$', shortcode))
    Log('backend', 'debug', 'utils', f"Shortcode validation {'successful' if is_valid else 'failed'} for: {shortcode}")
    return is_valid

def create_short_url():
    """Create a new shortened URL."""
    Log('backend', 'info', 'handler', f"Received request to create short URL: {request.json}")
    
    data = request.json
    if not data:
        Log('backend', 'error', 'handler', 'Request body is empty')
        return jsonify({'error': 'Request body is empty'}), 400

    original_url = data.get('url')
    validity = data.get('validity', 30)
    custom_shortcode = data.get('shortcode')

    # Input validation
    if not original_url or not validate_url(original_url):
        Log('backend', 'error', 'handler', f"Invalid URL format: {original_url}")
        return jsonify({'error': 'Invalid URL format'}), 400

    if not isinstance(validity, int) or validity < 1:
        Log('backend', 'error', 'handler', f"Invalid validity period: {validity}")
        return jsonify({'error': 'Validity must be a positive integer'}), 400

    # Handle shortcode
    shortcode = custom_shortcode if custom_shortcode else generate_shortcode()
    if custom_shortcode and not validate_shortcode(custom_shortcode):
        Log('backend', 'error', 'handler', f"Invalid custom shortcode: {custom_shortcode}")
        return jsonify({'error': 'Invalid shortcode format. Must be 4-10 alphanumeric characters'}), 400

    # Check for shortcode collision
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.execute('SELECT shortcode FROM urls WHERE shortcode = ?', (shortcode,))
        if cursor.fetchone():
            Log('backend', 'error', 'handler', f"Shortcode already exists: {shortcode}")
            return jsonify({'error': 'Shortcode already in use'}), 409

    # Store URL
    try:
        created_at, expires_at = store_url(shortcode, original_url, validity)
        Log('backend', 'info', 'handler', f"Created short URL: {shortcode} for {original_url}")
        return jsonify({
            'shortLink': f'http://{request.host}/{shortcode}',
            'expiry': expires_at.isoformat() + 'Z'
        }), 201
    except Exception as e:
        Log('backend', 'error', 'db', f"Database error while storing URL: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

def redirect_url(shortcode):
    """Redirect to original URL and track click."""
    Log('backend', 'info', 'handler', f"Redirect request for shortcode: {shortcode}")
    
    result = get_url(shortcode)
    if not result:
        Log('backend', 'error', 'handler', f"Shortcode not found: {shortcode}")
        abort(404, description="Shortcode not found")

    original_url, created_at, expires_at, _ = result
    if datetime.utcnow() > expires_at:
        Log('backend', 'error', 'handler', f"Shortcode expired: {shortcode}")
        abort(410, description="Shortcode has expired")

    # Track click
    referrer = request.headers.get('Referer', 'direct')
    country = 'unknown'
    try:
        ip = request.remote_addr
        response = geoip_reader.city(ip)
        country = response.country.name or 'unknown'
        Log('backend', 'info', 'handler', f"GeoIP lookup successful for IP {ip}: {country}")
    except Exception as e:
        Log('backend', 'warn', 'handler', f"GeoIP lookup failed for IP {ip}: {str(e)}")

    try:
        increment_click_count(shortcode)
        store_click(shortcode, referrer, country)
        Log('backend', 'info', 'handler', f"Redirecting to: {original_url}")
        return redirect(original_url, code=301)
    except Exception as e:
        Log('backend', 'error', 'db', f"Database error while tracking click: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500