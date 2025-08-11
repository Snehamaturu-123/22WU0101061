from logging_middleware.logger import Log

def setup_logging():
    """Setup logging middleware by importing Log function."""
    Log('backend', 'info', 'middleware', 'Logging middleware initialized')