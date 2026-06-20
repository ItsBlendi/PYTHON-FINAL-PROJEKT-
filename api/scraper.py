import requests
from bs4 import BeautifulSoup
from config import DEAL_URLS


class TravelDealScraper:
    """Web scraping for travel deals with error handling"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def get_deals(self):
        """Scrape travel deals from multiple sources"""
        all_deals = []

        # Loop through multiple URLs
        for url in DEAL_URLS:
            try:
                deals = self.scrape_site(url)
                all_deals.extend(deals)
            except Exception as e:
                print(f"Error scraping {url}: {e}")

        # Data manipulation: sort by price (assuming price is numeric)
        return self.sort_deals(all_deals)

    def scrape_site(self, url):
        """Scrape individual site"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            deals = []

            # Mock scraping logic (since real sites require specific parsing)
            # For school project, return mock data

            mock_deals = [
                {'title': 'Paris Weekend Getaway', 'price': '$299', 'source': url},
                {'title': 'Tokyo Cultural Tour', 'price': '$899', 'source': url},
                {'title': 'Barcelona Beach Holiday', 'price': '$450', 'source': url}
            ]

            return mock_deals

        except requests.exceptions.Timeout:
            print(f"Timeout when accessing {url}")
            return []
        except requests.exceptions.HTTPError as e:
            print(f"HTTP error {e.response.status_code} for {url}")
            return []
        except Exception as e:
            print(f"General scraping error for {url}: {e}")
            return []

    def sort_deals(self, deals):
        """Sort deals by extracting numeric price"""
        try:
            # Extract numeric price from string
            for deal in deals:
                # Simple price extraction (for demo)
                price_str = deal['price'].replace('$', '').split('-')[0]
                try:
                    deal['numeric_price'] = float(price_str)
                except ValueError:
                    deal['numeric_price'] = 0

            # Sort by numeric price
            sorted_deals = sorted(deals, key=lambda x: x['numeric_price'])
            return sorted_deals[:5]  # Return top 5

        except Exception as e:
            print(f"Sorting error: {e}")
            return deals