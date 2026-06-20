import datetime
import re


def validate_booking_data(data):
    """Validate booking input data"""
    errors = []

    # Check required fields
    required_fields = ['departure', 'destination', 'date', 'passengers']
    for field in required_fields:
        if field not in data or not data[field]:
            errors.append(f"Missing required field: {field}")

    # Validate passengers
    if 'passengers' in data:
        if not isinstance(data['passengers'], int):
            errors.append("Passengers must be integer")
        elif data['passengers'] <= 0:
            errors.append("Passengers must be positive")
        elif data['passengers'] > 10:
            errors.append("Maximum 10 passengers allowed")

    # Validate date
    if 'date' in data:
        if isinstance(data['date'], datetime.date):
            if data['date'] < datetime.date.today():
                errors.append("Date cannot be in the past")
        else:
            errors.append("Invalid date format")

    # Validate city names
    if 'departure' in data and 'destination' in data:
        if data['departure'] == data['destination']:
            errors.append("Departure and destination cannot be same")

        # Simple regex for city name validation
        city_pattern = r'^[A-Za-z\s\-]+$'
        if not re.match(city_pattern, data['departure']):
            errors.append("Invalid departure city name")
        if not re.match(city_pattern, data['destination']):
            errors.append("Invalid destination city name")

    return len(errors) == 0, errors


def validate_user_data(username, email, password):
    """Validate user registration data"""
    errors = []

    # Username validation
    if len(username) < 3 or len(username) > 20:
        errors.append("Username must be 3-20 characters")

    # Email validation
    email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    if not re.match(email_pattern, email):
        errors.append("Invalid email format")

    # Password validation
    if len(password) < 6:
        errors.append("Password must be at least 6 characters")

    return len(errors) == 0, errors


def validate_price(price):
    """Validate price input"""
    try:
        price_num = float(price)
        if price_num <= 0:
            return False, "Price must be positive"
        if price_num > 10000:
            return False, "Price cannot exceed $10,000"
        return True, None
    except ValueError:
        return False, "Price must be a number"


def handle_api_error(response):
    """Handle API response errors"""
    if response.status_code != 200:
        return f"API Error: Status code {response.status_code}"

    try:
        data = response.json()
        if 'error' in data:
            return f"API Error: {data['error']}"
        return None
    except ValueError:
        return "API Error: Invalid JSON response"


def validate_hotel_booking(data):
    """Validate hotel booking data"""
    errors = []

    if 'check_in' not in data or 'check_out' not in data:
        errors.append("Missing check-in/check-out dates")
    else:
        if data['check_in'] >= data['check_out']:
            errors.append("Check-in must be before check-out")

    if 'guests' not in data:
        errors.append("Missing number of guests")
    else:
        if data['guests'] <= 0 or data['guests'] > 10:
            errors.append("Guests must be 1-10")

    return len(errors) == 0, errors