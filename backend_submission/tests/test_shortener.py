import unittest
from src.app import app
from src.database import init_db
import sqlite3
import os
from logging_middleware.logger import Log

class TestURLShortener(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.app = app.test_client()
        init_db()
        Log('backend', 'info', 'utils', 'Test setup completed')

    def test_create_short_url(self):
        response = self.app.post('/shorturls', json={
            'url': 'https://example.com',
            'validity': 60,
            'shortcode': 'test123'
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn('shortLink', response.json)
        self.assertIn('expiry', response.json)
        Log('backend', 'info', 'utils', 'Test create_short_url passed')

    def test_create_invalid_url(self):
        response = self.app.post('/shorturls', json={
            'url': 'invalid-url',
            'validity': 30
        })
        self.assertEqual(response.status_code, 400)
        Log('backend', 'info', 'utils', 'Test create_invalid_url passed')

    def test_create_shortcode_collision(self):
        self.app.post('/shorturls', json={
            'url': 'https://example.com',
            'shortcode': 'collide'
        })
        response = self.app.post('/shorturls', json={
            'url': 'https://another.com',
            'shortcode': 'collide'
        })
        self.assertEqual(response.status_code, 409)
        Log('backend', 'info', 'utils', 'Test create_shortcode_collision passed')

    def test_redirect(self):
        self.app.post('/shorturls', json={
            'url': 'https://example.com',
            'shortcode': 'test456'
        })
        response = self.app.get('/test456')
        self.assertEqual(response.status_code, 301)
        Log('backend', 'info', 'utils', 'Test redirect passed')

    def test_redirect_expired(self):
        with sqlite3.connect('config/config.py:DATABASE_PATH') as conn:
            conn.execute('INSERT INTO urls (shortcode, original_url, created_at, expires_at, click_count) VALUES (?, ?, ?, ?, ?)',
                        ('expired', 'https://example.com', datetime.utcnow() - timedelta(minutes=60), datetime.utcnow() - timedelta(minutes=30), 0))
            conn.commit()
        response = self.app.get('/expired')
        self.assertEqual(response.status_code, 410)
        Log('backend', 'info', 'utils', 'Test redirect_expired passed')

    def test_get_stats(self):
        self.app.post('/shorturls', json={
            'url': 'https://example.com',
            'shortcode': 'stats123'
        })
        response = self.app.get('/shorturls/stats123')
        self.assertEqual(response.status_code, 200)
        self.assertIn('click_count', response.json)
        Log('backend', 'info', 'utils', 'Test get_stats passed')

if __name__ == '__main__':
    unittest.main()