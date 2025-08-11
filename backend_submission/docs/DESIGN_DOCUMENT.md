# URL Shortener Microservice Design Document

## Overview
This document outlines the architectural and design choices for the HTTP URL Shortener Microservice developed for Afford Medical Technologies' Campus Hiring Evaluation (Backend Track). The microservice provides URL shortening and analytics capabilities, integrated with a custom logging middleware that sends logs to the test server (`http://20.244.56.144/evaluation-service/logs`).

## Architecture
- **Microservice Architecture**: A single Flask-based microservice handles URL shortening, redirection, and analytics via RESTful API endpoints.
- **Components**:
  - **Flask Application**: Manages HTTP requests and routes (`src/app.py`).
  - **SQLite Database**: Stores URL mappings and click data (`src/database.py`).
  - **GeoIP2**: Provides coarse-grained geolocation for click tracking.
  - **Logging Middleware**: Reusable package (`logging_middleware/logger.py`) sends logs to the test server using provided credentials.
- **Design Principles**:
  - **Modularity**: Code is split into `shortener.py`, `analytics.py`, `database.py`, and `middleware/logger.py` for maintainability.
  - **Scalability**: SQLite is used for simplicity, but the design supports swapping to PostgreSQL or Redis.
  - **Error Handling**: Comprehensive validation and HTTP status codes ensure robustness.
  - **Logging**: All significant events are logged to the test server with descriptive messages.

## Data Model
- **urls Table**:
  - `shortcode` (TEXT, PRIMARY KEY): Unique identifier for the shortened URL.
  - `original_url` (TEXT, NOT NULL): The original long URL.
  - `created_at` (TIMESTAMP): Creation timestamp.
  - `expires_at` (TIMESTAMP): Expiry timestamp.
  - `click_count` (INTEGER): Number of clicks.
- **clicks Table**:
  - `id` (INTEGER, PRIMARY KEY, AUTOINCREMENT): Unique click identifier.
  - `shortcode` (TEXT, FOREIGN KEY): References the `urls` table.
  - `timestamp` (TIMESTAMP): Click timestamp.
  - `referrer` (TEXT): Source of the click.
  - `country` (TEXT): Coarse-grained location.

## Technology Choices
- **Flask**: Lightweight Python framework for rapid RESTful API development.
- **SQLite**: Serverless database suitable for the evaluation scope.
- **GeoIP2**: Reliable geolocation for click analytics.
- **ua-parser**: Parses user-agent strings for referrer information.
- **Requests**: Handles HTTP requests to the test server for logging.
- **python-dotenv**: Manages environment variables for credentials.

## Key Design Decisions
1. **Logging Middleware**:
   - Implemented as a reusable package (`logging_middleware`) that sends logs to the test server using the provided `access_token`.
   - Validates `stack` (backend), `level` (debug, info, warn, error, fatal), and `package` (e.g., handler, db, middleware) per constraints.
   - Integrated throughout the application for lifecycle event logging (e.g., request handling, database operations).
2. **Shortcode Generation**:
   - Generates 6-character alphanumeric shortcodes if none provided.
   - Validates custom shortcodes (4-10 alphanumeric characters) for format and uniqueness.
   - Checks for collisions in the database to ensure global uniqueness.
3. **Default Validity**: URLs default to 30-minute validity, stored as an expiry timestamp.
4. **Redirection**: Uses HTTP 301 for permanent redirects to preserve SEO and user experience.
5. **Analytics**:
   - Tracks click count, referrer, and geolocation using GeoIP2.
   - Stores detailed click data for comprehensive statistics.
6. **Error Handling**:
   - Validates URLs, shortcodes, and validity periods.
   - Returns HTTP status codes (400, 404, 409, 410, 500) with JSON error messages.
7. **Testing**: Unit tests cover all endpoints and edge cases, with logging to the test server.

## Assumptions
- Users are pre-authorized; no authentication is implemented for API access.
- `GeoLite2-City.mmdb` is available in `backend_submission/`.
- The test server is accessible with the provided credentials.
- The service runs on a single host for evaluation.
- Input URLs are HTTP/HTTPS; other schemes are invalid.

## Scalability Considerations
- **Database**: SQLite is sufficient for small-scale use but can be replaced with PostgreSQL or Redis for high traffic.
- **Shortcode Generation**: Random generation may slow with large datasets; a hash-based approach could be used.
- **Caching**: Redis could cache frequently accessed URLs.
- **Load Balancing**: The service can be deployed behind a load balancer.

## Error Handling
- **400 Bad Request**: Invalid URL, validity, shortcode, or empty request body.
- **404 Not Found**: Non-existent shortcode.
- **409 Conflict**: Shortcode already in use.
- **410 Gone**: Expired shortcode.
- **500 Internal Server Error**: Database or server issues.

## Logging Strategy
- Logs are sent to the test server for all significant events (e.g., request receipt, validation errors, database operations).
- Descriptive messages include relevant context (e.g., input values, error details).
- Uses `info`, `warn`, `error`, and `fatal` levels appropriately, with `debug` for detailed validation steps.

## Testing
- Unit tests in `tests/test_shortener.py` cover:
  - URL creation with valid/invalid inputs.
  - Shortcode collision handling.
  - Redirection (valid and expired cases).
  - Statistics retrieval.
- Tests use Flask’s test client and log events to the test server.

## Submission
- **Screenshots**: Captured using Postman/Insomnia for:
  - `POST /shorturls` (request body, response, response time).
  - `GET /<shortcode>` (redirection).
  - `GET /shorturls/<shortcode>` (stats).
- **GitHub**: Regular commits at logical milestones, with `.gitignore` excluding sensitive files (e.g., `.env`, `urls.db`).

## Future Improvements
- Implement rate limiting to prevent abuse.
- Support batch URL creation.
- Enhance analytics with device and browser metrics.

## Conclusion
The microservice is robust, maintainable, and compliant with all requirements. The logging middleware ensures observability by sending logs to the test server, and the modular design supports future scalability.