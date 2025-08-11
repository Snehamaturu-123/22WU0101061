import requests
from config import TEST_SERVER_URL, ACCESS_TOKEN

def Log(stack, level, package, message):
    """
    Send logs to the test server.

    Args:
        stack (str): 'backend' or 'frontend'
        level (str): 'debug', 'info', 'warn', 'error', 'fatal'
        package (str): Valid package name (e.g., 'handler', 'db', 'middleware')
        message (str): Descriptive log message
    Returns:
        dict: Response from the test server or error details
    """
    valid_stacks = ['backend', 'frontend']
    valid_levels = ['debug', 'info', 'warn', 'error', 'fatal']
    valid_packages = [
        'cache', 'controller', 'cron job', 'db', 'domain', 'handler', 'repository',
        'route', 'service', 'auth', 'config', 'middleware', 'utils'
    ]  # Only backend-relevant packages

    # Input validation
    if stack not in valid_stacks:
        print(f"Invalid stack: {stack}. Must be one of {valid_stacks}")
        return {'error': f"Invalid stack: {stack}"}
    if level not in valid_levels:
        print(f"Invalid level: {level}. Must be one of {valid_levels}")
        return {'error': f"Invalid level: {level}"}
    if package not in valid_packages:
        print(f"Invalid package: {package}. Must be one of {valid_packages}")
        return {'error': f"Invalid package: {package}"}
    if not isinstance(message, str) or not message:
        print("Message must be a non-empty string")
        return {'error': 'Message must be a non-empty string'}

    headers = {
        'Authorization': f'Bearer {ACCESS_TOKEN}',
        'Content-Type': 'application/json'
    }
    payload = {
        'stack': stack,
        'level': level,
        'package': package,
        'message': message
    }

    try:
        response = requests.post(f"{TEST_SERVER_URL}/logs", json=payload, headers=headers, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Failed to send log to test server: {str(e)}")
        return {'error': str(e)}