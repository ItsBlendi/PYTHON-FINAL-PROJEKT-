import os

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///travel.db")

# API configurations
FLIGHT_API_KEY = os.getenv("FLIGHT_API_KEY", "demo_key")
FLIGHT_API_URL = "https://api.skypicker.com/flights"

# Web scraping URLs
DEAL_URLS = [
    "https://www.travelzoo.com/top20/",
    "https://www.tripadvisor.com/Deals"
]

# Application settings
SECRET_KEY = os.getenv("SECRET_KEY", "travel_system_secret")
SESSION_TIMEOUT = 3600  # 1 hour

# User roles
USER_ROLES = ['customer', 'admin']

# Booking statuses
BOOKING_STATUSES = ['confirmed', 'pending', 'cancelled', 'completed']

# Price ranges for filtering
PRICE_RANGES = {
    'budget': (0, 100),
    'standard': (100, 300),
    'luxury': (300, 1000)
}