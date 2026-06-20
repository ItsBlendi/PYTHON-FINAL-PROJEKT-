from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from database.models import Base, User, Flight, Booking, Hotel, Payment
from config import DATABASE_URL
import datetime


class DatabaseHandler:
    """Database handler with error handling and data manipulation"""

    def __init__(self):
        try:
            self.engine = create_engine(DATABASE_URL)
            Base.metadata.create_all(self.engine)
            self.Session = sessionmaker(bind=self.engine)
            print("Database initialized successfully")
        except Exception as e:
            print(f"Database initialization error: {e}")

    def add_user(self, username, email, password_hash, role='customer'):
        """Add new user with error handling"""
        session = self.Session()
        try:
            # Check if user already exists
            existing_user = session.query(User).filter(
                (User.username == username) | (User.email == email)
            ).first()

            if existing_user:
                return None

            new_user = User(
                username=username,
                email=email,
                password_hash=password_hash,
                role=role
            )
            session.add(new_user)
            session.commit()
            return new_user
        except Exception as e:
            session.rollback()
            print(f"Error adding user: {e}")
            return None
        finally:
            session.close()

    def get_user(self, user_id):
        """Get user by ID"""
        session = self.Session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            return user
        except Exception as e:
            print(f"Error getting user: {e}")
            return None
        finally:
            session.close()

    def get_all_users(self):
        """Get all users"""
        session = self.Session()
        try:
            users = session.query(User).all()
            return users
        except Exception as e:
            print(f"Error getting users: {e}")
            return []
        finally:
            session.close()

    def add_flight(self, airline, departure, destination, price, seats=100):
        """Add new flight"""
        session = self.Session()
        try:
            new_flight = Flight(
                airline=airline,
                departure=departure,
                destination=destination,
                departure_time=datetime.datetime.now() + datetime.timedelta(days=7),
                arrival_time=datetime.datetime.now() + datetime.timedelta(days=7, hours=2),
                price=price,
                seats_available=seats
            )
            session.add(new_flight)
            session.commit()
            return new_flight.id
        except Exception as e:
            session.rollback()
            print(f"Error adding flight: {e}")
            return None
        finally:
            session.close()

    def search_flights(self, departure=None, destination=None):
        """Search flights with filtering"""
        session = self.Session()
        try:
            query = session.query(Flight).filter(Flight.is_active == True)

            # Conditional filtering
            if departure:
                query = query.filter(Flight.departure.ilike(f"%{departure}%"))
            if destination:
                query = query.filter(Flight.destination.ilike(f"%{destination}%"))

            flights = query.all()

            # Data manipulation: format results
            formatted_flights = []
            for flight in flights:
                formatted_flights.append({
                    'id': flight.id,
                    'airline': flight.airline,
                    'departure': flight.departure,
                    'destination': flight.destination,
                    'departure_time': flight.departure_time.strftime("%Y-%m-%d %H:%M"),
                    'price': flight.price,
                    'seats': flight.seats_available
                })

            return formatted_flights
        except Exception as e:
            print(f"Error searching flights: {e}")
            return []
        finally:
            session.close()

    def add_booking(self, user_id, flight_id, hotel_id=None, passengers=1):
        """Add booking with transaction"""
        session = self.Session()
        try:
            # Get flight
            flight = session.query(Flight).filter(Flight.id == flight_id).first()
            if not flight or flight.seats_available < passengers:
                return None

            # Create booking
            new_booking = Booking(
                user_id=user_id,
                flight_id=flight_id,
                hotel_id=hotel_id,
                passenger_count=passengers,
                total_price=flight.price * passengers,
                booking_date=datetime.datetime.now()
            )

            # Update flight seats
            flight.seats_available -= passengers

            session.add(new_booking)
            session.commit()
            return new_booking.id
        except Exception as e:
            session.rollback()
            print(f"Error adding booking: {e}")
            return None
        finally:
            session.close()

    def get_user_bookings(self, user_id):
        """Get all bookings for a user"""
        session = self.Session()
        try:
            bookings = session.query(Booking).filter(
                Booking.user_id == user_id
            ).order_by(Booking.booking_date.desc()).all()
            return bookings
        except Exception as e:
            print(f"Error getting bookings: {e}")
            return []
        finally:
            session.close()

    def update_booking_status(self, booking_id, status):
        """Update booking status"""
        session = self.Session()
        try:
            booking = session.query(Booking).filter(Booking.id == booking_id).first()
            if booking:
                booking.status = status
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Error updating booking: {e}")
            return False
        finally:
            session.close()

    def get_booking_statistics(self):
        """Get booking statistics for visualization"""
        session = self.Session()
        try:
            # Complex query with aggregation
            stats = {}

            # Monthly bookings
            monthly_query = text("""
                                 SELECT strftime('%Y-%m', booking_date) as month,
                       COUNT(*) as count
                                 FROM bookings
                                 GROUP BY month
                                 ORDER BY month
                                 """)
            monthly_result = session.execute(monthly_query)
            stats['monthly_bookings'] = [{'month': row[0], 'count': row[1]} for row in monthly_result]

            # Popular destinations
            dest_query = text("""
                              SELECT f.destination, COUNT(*) as count
                              FROM bookings b
                                  JOIN flights f
                              ON b.flight_id = f.id
                              GROUP BY f.destination
                              ORDER BY count DESC
                                  LIMIT 5
                              """)
            dest_result = session.execute(dest_query)
            stats['popular_destinations'] = [{'destination': row[0], 'count': row[1]} for row in dest_result]

            # Revenue stats
            revenue_query = text("""
                                 SELECT SUM(total_price) as total_revenue,
                                        AVG(total_price) as avg_price
                                 FROM bookings
                                 WHERE status = 'confirmed'
                                 """)
            revenue_result = session.execute(revenue_query)
            row = revenue_result.fetchone()
            stats['revenue'] = {'total': row[0] if row[0] else 0, 'average': row[1] if row[1] else 0}

            return stats
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {}
        finally:
            session.close()

    def get_system_statistics(self):
        """Get system-wide statistics"""
        session = self.Session()
        try:
            stats = {
                'total_users': session.query(User).count(),
                'total_flights': session.query(Flight).count(),
                'total_bookings': session.query(Booking).count(),
                'active_bookings': session.query(Booking).filter(Booking.status == 'confirmed').count(),
                'cancelled_bookings': session.query(Booking).filter(Booking.status == 'cancelled').count()
            }
            return stats
        except Exception as e:
            print(f"Error getting system stats: {e}")
            return {}
        finally:
            session.close()