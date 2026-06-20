import streamlit as st
from database.db_handler import DatabaseHandler
from auth.auth_handler import AuthHandler
from api.flight_api import FlightAPI
from api.scraper import TravelDealScraper
from utils.visualizations import create_visualizations
from utils.validators import validate_booking_data
import datetime


def main():
    st.set_page_config(
        page_title="Wanderlust Travel Booking System",
        page_icon="✈️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Initialize handlers
    db = DatabaseHandler()
    auth = AuthHandler(db)
    flight_api = FlightAPI()
    scraper = TravelDealScraper()

    # Session state variables
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None

    # Main application logic with conditional statements
    if not st.session_state.authenticated:
        show_login_register_page(auth, db)
    else:
        show_main_app(db, flight_api, scraper)


def show_login_register_page(auth, db):
    """Login and registration page"""
    st.title("🚀 Welcome to Wanderlust Travel Booking")

    tab1, tab2 = st.tabs(["Login", "Register"])

    # Login tab
    with tab1:
        st.subheader("Login to Your Account")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if username and password:
                user = auth.login(username, password)
                if user:
                    st.session_state.authenticated = True
                    st.session_state.user_id = user.id
                    st.session_state.user_role = user.role
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid credentials")
            else:
                st.error("Please fill all fields")

    # Register tab
    with tab2:
        st.subheader("Create New Account")

        new_username = st.text_input("Username")
        new_email = st.text_input("Email")
        new_password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")

        if st.button("Register"):
            if new_username and new_email and new_password:
                if new_password == confirm_password:
                    user = auth.register(new_username, new_email, new_password)
                    if user:
                        st.success("Registration successful! Please login.")
                    else:
                        st.error("Username or email already exists")
                else:
                    st.error("Passwords don't match")
            else:
                st.error("Please fill all fields")


def show_main_app(db, flight_api, scraper):
    """Main application after login"""
    st.sidebar.title(f"✈️ Welcome, {db.get_user(st.session_state.user_id).username}")

    # Navigation using loops for menu creation
    menu_items = [
        "🏠 Home",
        "✈️ Book Flight",
        "🏨 Book Hotel",
        "📋 My Bookings",
        "📊 Travel Insights"
    ]

    if st.session_state.user_role == 'admin':
        menu_items.append("👑 Admin Dashboard")

    page = st.sidebar.selectbox("Navigation", menu_items)

    # Conditional routing
    if page == "🏠 Home":
        show_home_page(db, flight_api, scraper)
    elif page == "✈️ Book Flight":
        show_flight_booking(db, flight_api)
    elif page == "🏨 Book Hotel":
        show_hotel_booking(db)
    elif page == "📋 My Bookings":
        show_my_bookings(db)
    elif page == "📊 Travel Insights":
        show_travel_insights(db)
    elif page == "👑 Admin Dashboard":
        show_admin_dashboard(db)


def show_home_page(db, flight_api, scraper):
    """Home page with featured content"""
    st.title("🌍 Wanderlust Travel Booking System")

    # Display featured flights using API
    st.subheader("🔥 Featured Flight Deals")
    featured_flights = flight_api.get_featured_flights()

    if featured_flights:
        for flight in featured_flights[:3]:  # Loop through flights
            with st.container():
                st.markdown(f"""
                **{flight['airline']}**
                - From: {flight['departure']} → To: {flight['destination']}
                - Price: ${flight['price']}
                - Departure: {flight['departure_time']}
                """)
                if st.button(f"Book {flight['airline']}", key=f"book_{flight['id']}"):
                    db.add_booking(st.session_state.user_id, flight['id'])
                    st.success("Booking added!")

    # Web scraping for deals
    st.subheader("💎 Latest Travel Deals")
    deals = scraper.get_deals()

    if deals:
        cols = st.columns(3)
        for i, deal in enumerate(deals[:3]):
            with cols[i]:
                st.info(f"{deal['title']}\nPrice: {deal['price']}")


def show_flight_booking(db, flight_api):
    """Flight booking page"""
    st.title("✈️ Flight Booking")

    # Booking form with variables
    departure = st.text_input("Departure City", value="London")
    destination = st.text_input("Destination City", value="Paris")
    date = st.date_input("Travel Date", datetime.date.today())
    passengers = st.number_input("Number of Passengers", min_value=1, max_value=10, value=1)

    # Search flights using API
    if st.button("Search Flights"):
        booking_data = {
            'departure': departure,
            'destination': destination,
            'date': date,
            'passengers': passengers
        }

        # Error handling with validation function
        if validate_booking_data(booking_data):
            flights = flight_api.search_flights(departure, destination, date)

            if flights:
                st.subheader("Available Flights")

                # Display flights in a structured way
                for flight in flights:
                    col1, col2, col3 = st.columns([3, 2, 1])
                    col1.write(f"**{flight['airline']}**")
                    col2.write(f"${flight['price']}")

                    if col3.button("Book", key=f"flight_{flight['id']}"):
                        try:
                            db.add_booking(st.session_state.user_id, flight['id'])
                            st.success("Flight booked successfully!")
                        except Exception as e:
                            st.error(f"Booking failed: {str(e)}")


def show_hotel_booking(db):
    """Hotel booking page"""
    st.title("🏨 Hotel Booking")

    # Data structure for hotel types
    hotel_types = ["Budget", "Standard", "Luxury", "Business"]

    location = st.text_input("Location")
    check_in = st.date_input("Check-in Date")
    check_out = st.date_input("Check-out Date")
    selected_type = st.selectbox("Hotel Type", hotel_types)
    guests = st.number_input("Number of Guests", min_value=1, max_value=10)

    if st.button("Search Hotels"):
        # Sample hotel data (replace with API)
        hotels = [
            {"name": "Grand Hotel", "price": 120, "type": "Luxury"},
            {"name": "City Inn", "price": 60, "type": "Budget"},
            {"name": "Business Suites", "price": 90, "type": "Business"}
        ]

        # Filter hotels based on selection
        filtered_hotels = [h for h in hotels if h['type'] == selected_type]

        for hotel in filtered_hotels:
            st.write(f"{hotel['name']} - ${hotel['price']}/night")


def show_my_bookings(db):
    """User bookings page"""
    st.title("📋 My Bookings")

    bookings = db.get_user_bookings(st.session_state.user_id)

    if bookings:
        for booking in bookings:  # Loop through bookings
            with st.expander(f"Booking #{booking.id} - {booking.status}"):
                st.write(f"Flight: {booking.flight.airline}")
                st.write(f"From: {booking.flight.departure}")
                st.write(f"To: {booking.flight.destination}")
                st.write(f"Booked on: {booking.booking_date}")

                # Conditional statements for booking management
                if booking.status == 'confirmed':
                    if st.button("Cancel Booking", key=f"cancel_{booking.id}"):
                        db.update_booking_status(booking.id, 'cancelled')
                        st.success("Booking cancelled")
                        st.rerun()
    else:
        st.info("No bookings found")


def show_travel_insights(db):
    """Data visualization page"""
    st.title("📊 Travel Insights")

    # Get data for visualization
    booking_stats = db.get_booking_statistics()

    if booking_stats:
        charts = create_visualizations(booking_stats)

        # Loop through charts and display
        for chart_name, chart in charts.items():
            st.subheader(chart_name)
            st.plotly_chart(chart)


def show_admin_dashboard(db):
    """Admin dashboard"""
    if st.session_state.user_role != 'admin':
        st.error("Access denied")
        return

    st.title("👑 Admin Dashboard")

    # Admin functionalities
    tab1, tab2, tab3 = st.tabs(["Users", "Flights", "Statistics"])

    with tab1:
        st.subheader("User Management")
        users = db.get_all_users()
        for user in users:
            st.write(f"{user.username} ({user.email}) - Role: {user.role}")

    with tab2:
        st.subheader("Flight Management")

        # Add new flight form
        with st.form("add_flight_form"):
            airline = st.text_input("Airline")
            departure = st.text_input("Departure")
            destination = st.text_input("Destination")
            price = st.number_input("Price", min_value=0.0)
            seats = st.number_input("Seats Available", min_value=1)

            if st.form_submit_button("Add Flight"):
                db.add_flight(airline, departure, destination, price, seats)
                st.success("Flight added")

    with tab3:
        st.subheader("Booking Statistics")
        stats = db.get_system_statistics()
        st.json(stats)


if __name__ == "__main__":
    main()