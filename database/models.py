from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import datetime

Base = declarative_base()


class User(Base):
    """User model with OOP inheritance"""
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    role = Column(String(20), default='customer')
    created_at = Column(DateTime, default=datetime.datetime.now)
    is_active = Column(Boolean, default=True)

    # Relationships
    bookings = relationship("Booking", back_populates="user")
    preferences = relationship("UserPreference", back_populates="user")

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, role={self.role})>"


class UserPreference(Base):
    """User preferences model"""
    __tablename__ = 'user_preferences'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    preferred_destination = Column(String(100))
    budget_range = Column(String(50))
    travel_style = Column(String(50))

    user = relationship("User", back_populates="preferences")


class Flight(Base):
    """Flight model"""
    __tablename__ = 'flights'

    id = Column(Integer, primary_key=True)
    airline = Column(String(100), nullable=False)
    flight_code = Column(String(20), unique=True)
    departure = Column(String(100), nullable=False)
    destination = Column(String(100), nullable=False)
    departure_time = Column(DateTime, nullable=False)
    arrival_time = Column(DateTime)
    price = Column(Float, nullable=False)
    seats_available = Column(Integer, default=100)
    is_active = Column(Boolean, default=True)

    bookings = relationship("Booking", back_populates="flight")

    def update_seats(self, booked_seats):
        """Method to update seats after booking"""
        self.seats_available -= booked_seats
        return self.seats_available


class Hotel(Base):
    """Hotel model"""
    __tablename__ = 'hotels'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    location = Column(String(100), nullable=False)
    price_per_night = Column(Float, nullable=False)
    rooms_available = Column(Integer, default=50)
    rating = Column(Float)
    amenities = Column(String(500))  # JSON string of amenities


class Booking(Base):
    """Booking model with complex relationships"""
    __tablename__ = 'bookings'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    flight_id = Column(Integer, ForeignKey('flights.id'))
    hotel_id = Column(Integer, ForeignKey('hotels.id'), nullable=True)
    booking_date = Column(DateTime, default=datetime.datetime.now)
    status = Column(String(20), default='confirmed')
    total_price = Column(Float)
    passenger_count = Column(Integer, default=1)

    # Relationships
    user = relationship("User", back_populates="bookings")
    flight = relationship("Flight", back_populates="bookings")
    hotel = relationship("Hotel")

    def calculate_total(self):
        """Method to calculate total price"""
        if self.flight and self.hotel:
            return self.flight.price + self.hotel.price_per_night * 3  # 3 nights default
        elif self.flight:
            return self.flight.price
        else:
            return 0


class Payment(Base):
    """Payment model"""
    __tablename__ = 'payments'

    id = Column(Integer, primary_key=True)
    booking_id = Column(Integer, ForeignKey('bookings.id'))
    amount = Column(Float, nullable=False)
    payment_method = Column(String(50))
    payment_date = Column(DateTime, default=datetime.datetime.now)
    status = Column(String(20), default='completed')

    booking = relationship("Booking")