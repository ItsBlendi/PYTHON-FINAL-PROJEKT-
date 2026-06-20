import requests
import json
from config import FLIGHT_API_KEY, FLIGHT_API_URL


class FlightAPI:
    """Flight API integration with error handling"""

    def __init__(self):
        self.api_key = FLIGHT_API_KEY
        self.base_url = FLIGHT_API_URL

    def search_flights(self, departure, destination, date):
        """Search flights from API"""
        try:
            # Mock data for demo (replace with actual API call)
            # In production, you'd use:
            # response = requests.get(
            #     self.base_url,
            #     params={
            #         'fly_from': departure,
            #         'fly_to': destination,
            #         'date_from': date,
            #         'date_to': date,
            #         'api_key': self.api_key
            #     },
            #     timeout=10
            # )

            # For school project, use mock data
            mock_flights = [
                {
                    'id': 1,
                    'airline': 'British Airways',
                    'departure': departure,
                    'destination': destination,
                    'departure_time': f"{date} 08:00",
                    'price': 299.99,
                    'seats': 50
                },
                {
                    'id': 2,
                    'airline': 'Air France',
                    'departure': departure,
                    'destination': destination,
                    'departure_time': f"{date} 14:30",
                    'price': 275.50,
                    'seats': 30
                },
                {
                    'id': 3,
                    'airline': 'EasyJet',
                    'departure': departure,
                    'destination': destination,
                    'departure_time': f"{date} 19:45",
                    'price': 189.99,
                    'seats': 100
                }
            ]

            return mock_flights

        except requests.exceptions.RequestException as e:
            print(f"API Request Error: {e}")
            return []
        except json.JSONDecodeError as e:
            print(f"JSON Parsing Error: {e}")
            return []
        except Exception as e:
            print(f"General API Error: {e}")
            return []

    def get_featured_flights(self):
        """Get featured flight deals"""
        try:
            featured_flights = [
                {
                    'id': 101,
                    'airline': 'Emirates',
                    'departure': 'London',
                    'destination': 'Dubai',
                    'departure_time': '2024-06-15 10:00',
                    'price': 450.00,
                    'seats': 20
                },
                {
                    'id': 102,
                    'airline': 'Qantas',
                    'departure': 'Sydney',
                    'destination': 'Tokyo',
                    'departure_time': '2024-07-01 09:00',
                    'price': 520.00,
                    'seats': 15
                },
                {
                    'id': 103,
                    'airline': 'Delta',
                    'departure': 'New York',
                    'destination': 'Paris',
                    'departure_time': '2024-05-20 16:00',
                    'price': 380.00,
                    'seats': 25
                }
            ]
            return featured_flights
        except Exception as e:
            print(f"Featured flights error: {e}")
            return []

    def get_flight_details(self, flight_id):
        """Get detailed flight information"""
        try:
            # Mock flight details
            flights = {
                1: {'details': 'Direct flight, meals included'},
                2: {'details': 'Economy class, 1 stop'},
                3: {'details': 'Budget flight, no meals'}
            }
            return flights.get(flight_id, {'details': 'No information available'})
        except Exception as e:
            print(f"Flight details error: {e}")
            return {}