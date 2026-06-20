import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def create_visualizations(booking_stats):
    """Create multiple visualizations from booking data"""
    charts = {}

    try:
        # 1. Monthly bookings line chart
        if 'monthly_bookings' in booking_stats:
            monthly_data = booking_stats['monthly_bookings']
            df_monthly = pd.DataFrame(monthly_data)

            fig_monthly = px.line(
                df_monthly,
                x='month',
                y='count',
                title='Monthly Booking Trends',
                markers=True
            )
            fig_monthly.update_layout(xaxis_title='Month', yaxis_title='Number of Bookings')
            charts['Monthly Bookings'] = fig_monthly

        # 2. Popular destinations bar chart
        if 'popular_destinations' in booking_stats:
            dest_data = booking_stats['popular_destinations']
            df_dest = pd.DataFrame(dest_data)

            fig_dest = px.bar(
                df_dest,
                x='destination',
                y='count',
                title='Most Popular Destinations',
                color='count'
            )
            fig_dest.update_layout(xaxis_title='Destination', yaxis_title='Bookings')
            charts['Popular Destinations'] = fig_dest

        # 3. Revenue pie chart (mock data)
        revenue_categories = {
            'Flights': 65,
            'Hotels': 25,
            'Packages': 10
        }

        fig_revenue = px.pie(
            values=list(revenue_categories.values()),
            names=list(revenue_categories.keys()),
            title='Revenue Distribution'
        )
        charts['Revenue Distribution'] = fig_revenue

        # 4. Booking status chart
        status_data = {
            'Confirmed': booking_stats.get('revenue', {}).get('total', 0) / 100,
            'Cancelled': 15,
            'Pending': 5
        }

        fig_status = go.Figure(data=[
            go.Bar(
                x=list(status_data.keys()),
                y=list(status_data.values()),
                marker_color=['green', 'red', 'yellow']
            )
        ])
        fig_status.update_layout(
            title='Booking Status Distribution',
            xaxis_title='Status',
            yaxis_title='Count'
        )
        charts['Booking Status'] = fig_status

        # 5. Price range histogram
        prices = [299, 450, 189, 520, 380, 275, 150, 600, 350, 420]

        fig_price = px.histogram(
            x=prices,
            title='Flight Price Distribution',
            nbins=5
        )
        fig_price.update_layout(
            xaxis_title='Price ($)',
            yaxis_title='Frequency'
        )
        charts['Price Distribution'] = fig_price

    except Exception as e:
        print(f"Visualization error: {e}")
        # Return empty charts on error
        return {}

    return charts