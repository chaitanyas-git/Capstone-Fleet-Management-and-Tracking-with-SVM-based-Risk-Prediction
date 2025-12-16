from flask import Flask, render_template, redirect, url_for
from flask_bootstrap import Bootstrap5
import sqlite3
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect, and_
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
from risk_prediction import run_risk_classification
from flask import request, jsonify
from flask_cors import CORS
import json


################
# # Sample trip data
# trips_data = [
#     {
#         'vehicle_number': 'MH12AB1234',
#         'driver_name': 'John Doe',
#         'from_location': 'Mumbai',
#         'to_location': 'Pune',
#         'distance': 150,
#         'harsh_acceleration': 20,
#         'harsh_braking': 15,
#         'harsh_cornering': 12,
#         'safety_score': 85,
#         'route': [
#             {'lat': 19.0760, 'lng': 72.8777},  # Start: Mumbai
#             {'lat': 18.7500, 'lng': 73.3000},  # Midpoint 1
#             {'lat': 18.6000, 'lng': 73.5000},  # Midpoint 2
#             {'lat': 18.5204, 'lng': 73.8567}   # End: Pune
#         ]
#     },
#     {
#         'vehicle_number': 'DL8CA5678',
#         'driver_name': 'Jane Smith',
#         'from_location': 'Delhi',
#         'to_location': 'Chandigarh',
#         'distance': 250,
#         'harsh_acceleration': 7,
#         'harsh_braking': 9,
#         'harsh_cornering': 11,
#         'safety_score': 92,
#         'route': [
#             {'lat': 28.7041, 'lng': 77.1025},  # Start: Delhi
#             {'lat': 29.2000, 'lng': 76.5000},  # Midpoint 1
#             {'lat': 30.0000, 'lng': 76.8000},  # Midpoint 2
#             {'lat': 30.7333, 'lng': 76.7794}   # End: Chandigarh
#         ]
#     },
# ]
#
# report_data = [
#         ("MH12AB1234", "John Doe", 120, 13, 12, 10),
#         ("MH12XY4567", "Jane Smith", 95, 12, 10, 7),
#         ("MH14CD7890", "Michael Johnson", 150, 2, 15, 8),
#         ("MH01EF2345", "Emily Davis", 180, 14, 3, 15),
#         ("MH04GH6789", "Chris Brown", 75, 10, 1, 10),
#         ("MH05IJ1234", "Olivia Wilson", 135, 12, 2, 11),
#         ("MH06KL4567", "Daniel Lee", 160, 11, 0, 13),
#         ("MH07MN7890", "Sophia Taylor", 110, 13, 11, 19),
#         ("MH08OP2345", "James Anderson", 140, 12, 13, 12),
#         ("MH09QR6789", "Isabella Martin", 90, 21, 10, 10),
#         ("MH10ST1234", "William Garcia", 200, 15, 14, 9),
#     ]
#
#
#
app = Flask(__name__)

# Configure SQLite database
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///C:/Users/Keshav Sawant/PycharmProjects/Capstone Project/fleet-data.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

CORS(app)

geolocator = Nominatim(user_agent="fleet-tracker")

def reverse_geocode(lat, lon):
    try:
        location = geolocator.reverse((lat, lon), exactly_one=True, timeout=10)
        return location.address if location else "Unknown"
    except GeocoderTimedOut:
        return "Timeout"

class Driver(db.Model):
    __tablename__ = 'drivers'
    driver_id = db.Column(db.Integer, primary_key=True)
    driver_name = db.Column(db.String(100))
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.vehicle_id'))

    trips = db.relationship("Trip", back_populates="driver", foreign_keys="Trip.driver_id")

    def __repr__(self):
        return f"<Driver {self.driver_id}: {self.driver_name} (Vehicle ID: {self.vehicle_id})>"

class Vehicle(db.Model):
    __tablename__ = 'vehicles'
    vehicle_id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(100))
    total_distance_weekly = db.Column(db.Integer)
    total_distance_monthly = db.Column(db.Integer)
    total_ha = db.Column(db.Integer)
    total_hb = db.Column(db.Integer)
    total_hc = db.Column(db.Integer)
    monthly_safety_score = db.Column(db.Integer)
    driver_id = db.Column(db.Integer, db.ForeignKey('drivers.driver_id'))

    driver = db.relationship('Driver', backref='vehicles', foreign_keys=[driver_id])
    trips = db.relationship("Trip", back_populates="vehicle", foreign_keys="Trip.vehicle_id")

    def __repr__(self):
        return f"<Vehicle {self.vehicle_id}: {self.vehicle_number}, Score: {self.monthly_safety_score}>"

class Trip(db.Model):
    __tablename__ = 'trips'
    trip_id = db.Column(db.Integer, primary_key=True)

    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.vehicle_id'))
    driver_id = db.Column(db.Integer, db.ForeignKey('drivers.driver_id'))

    start_time = db.Column(db.String(100))
    end_time = db.Column(db.String(100))
    start_latitude = db.Column(db.Float)
    start_longitude = db.Column(db.Float)
    end_latitude = db.Column(db.Float)
    end_longitude = db.Column(db.Float)
    distance_covered = db.Column(db.Integer)
    trip_score = db.Column(db.Integer)
    harsh_acceleration = db.Column(db.Integer)
    harsh_braking = db.Column(db.Integer)
    harsh_cornering = db.Column(db.Integer)

    vehicle = db.relationship("Vehicle", back_populates="trips", foreign_keys=[vehicle_id])
    driver = db.relationship("Driver", back_populates="trips", foreign_keys=[driver_id])

    def __repr__(self):
        return f"<Trip {self.trip_id}: Vehicle {self.vehicle_id}, Distance: {self.distance_covered} km, Score: {self.trip_score}>"


class EventLog(db.Model):
    __tablename__ = 'event_logs'
    event_id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.vehicle_id'))
    event_type = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

    def __repr__(self):
        return f"<Event {self.event_id}: {self.event_type} @ {self.timestamp} ({self.latitude}, {self.longitude})>"

class FleetSummary(db.Model):
    __tablename__ = 'fleet_summary'
    summary_id = db.Column(db.Integer, primary_key=True)
    month = db.Column(db.String(100))
    total_fleet_distance = db.Column(db.Integer)
    total_fleet_ha = db.Column(db.Integer)
    total_fleet_hb = db.Column(db.Integer)
    total_fleet_hc = db.Column(db.Integer)
    fleet_safety_score = db.Column(db.Integer)

    def __repr__(self):
        return f"<FleetSummary {self.month}: Distance={self.total_fleet_distance} km, Score={self.fleet_safety_score}>"

# Ensure tables exist
# with app.app_context():
#     db.create_all()
#     inspector = inspect(db.engine)
#     print(Driver.query.all())
#     print(Vehicle.query.all())
#     print(Trip.query.all())
#     print(EventLog.query.all())
#     print(FleetSummary.query.all())



# @app.route("/")
# def home():
#     overall_safety_score = 89
#     overall_harsh_acceleration = 27
#     overall_harsh_braking = 54
#     overall_harsh_cornering = 5
#
#     weekly_distance = [5, 15, 20, 30, 25, 40, 50]  # Example in km
#     monthly_distance = [150, 200, 250, 300, 350, 400]  # Example in km
#     monthly_safety_scores = [85, 88, 90, 82, 87, 91]
#
#     return render_template("index.html", overall_safety_score=overall_safety_score,
#                            overall_harsh_acceleration=overall_harsh_acceleration,
#                            overall_harsh_braking=overall_harsh_braking,
#                            overall_harsh_cornering=overall_harsh_cornering,
#                            weekly_distance=weekly_distance, monthly_distance=monthly_distance,
#                            monthly_safety_scores=monthly_safety_scores)

@app.route('/')
def home():
    conn = sqlite3.connect("fleet-data.db")
    cursor = conn.cursor()

    # Weekly distance: get the latest 7 vehicles' weekly distances
    cursor.execute("SELECT vehicle_id, vehicle_number, total_distance_weekly FROM vehicles ORDER BY vehicle_id DESC LIMIT 7")
    weekly_data_raw = cursor.fetchall()
    weekly_data_raw.reverse()
    weekly_data = [{"vehicle_id": row[0], "vehicle_number": row[1], "distance": row[2]} for row in weekly_data_raw]

    # Monthly distance: get the latest 6 vehicles' monthly distances
    cursor.execute("SELECT vehicle_id, vehicle_number, total_distance_monthly FROM vehicles ORDER BY vehicle_id DESC LIMIT 6")
    monthly_data_raw = cursor.fetchall()
    monthly_data_raw.reverse()
    monthly_data = [{"vehicle_id": row[0], "vehicle_number": row[1], "distance": row[2]} for row in monthly_data_raw]

    # Monthly safety score: get latest 6 vehicles' safety scores
    cursor.execute("SELECT vehicle_id, vehicle_number, monthly_safety_score FROM vehicles ORDER BY vehicle_id DESC LIMIT 6")
    safety_data_raw = cursor.fetchall()
    safety_data_raw.reverse()
    monthly_scores = [{"vehicle_id": row[0], "vehicle_number": row[1], "safety_score": row[2]} for row in safety_data_raw]

    # Overall stats (aggregated from vehicles table)
    cursor.execute("SELECT AVG(monthly_safety_score), SUM(total_ha), SUM(total_hb), SUM(total_hc) FROM vehicles")
    row = cursor.fetchone()
    overall_safety_score = round(row[0], 2) if row[0] else 0
    overall_harsh_acceleration = row[1] or 0
    overall_harsh_braking = row[2] or 0
    overall_harsh_cornering = row[3] or 0

    conn.close()

    return render_template('index.html',
                           weekly_data=weekly_data,
                           monthly_data=monthly_data,
                           monthly_scores=monthly_scores,
                           overall_safety_score=overall_safety_score,
                           overall_harsh_acceleration=overall_harsh_acceleration,
                           overall_harsh_braking=overall_harsh_braking,
                           overall_harsh_cornering=overall_harsh_cornering)



@app.route("/live-tracking")
def live_tracking():
    vehicle_locations = []

    # Get all vehicle IDs
    vehicles = Vehicle.query.all()
    for vehicle in vehicles:
        # Get the latest trip for this vehicle
        latest_trip = Trip.query.filter_by(vehicle_id=vehicle.vehicle_id).order_by(Trip.trip_id.desc()).first()

        if latest_trip:
            vehicle_locations.append({
                "vehicle_id": vehicle.vehicle_id,
                "vehicle_number": vehicle.vehicle_number,
                "latitude": latest_trip.end_latitude,
                "longitude": latest_trip.end_longitude,
                "last_updated": latest_trip.end_time
            })

    return render_template("live-tracking.html", vehicle_locations=vehicle_locations)


# @app.route("/trips")
# def trips():
#     return render_template("trips.html", trips = trips_data)

@app.route("/trips")
def trips():
    trips_data = Trip.query.order_by(Trip.trip_id.desc()).all()
    enriched_trips = []
    for trip in trips_data:
        from_location = reverse_geocode(trip.start_latitude, trip.start_longitude)
        to_location = reverse_geocode(trip.end_latitude, trip.end_longitude)

        enriched_trips.append({
            'trip': trip,
            'from_location': from_location,
            'to_location': to_location
        })

    return render_template("trips.html", trips=enriched_trips)

# @app.route("/trips/<int:trip_id>")
# def trip_detail(trip_id):
#     if trip_id < len(trips_data):
#         trip = trips_data[trip_id]
#         return render_template("trip-detail.html", trip=trip)
#     return "Trip not found", 404


@app.route("/trips/<int:trip_id>")
def trip_detail(trip_id):
    trip = Trip.query.get(trip_id)
    if not trip:
        return "Trip not found", 404

    from_location = reverse_geocode(trip.start_latitude, trip.start_longitude)
    to_location = reverse_geocode(trip.end_latitude, trip.end_longitude)

    def safe_to_datetime(ts):
        return ts if isinstance(ts, datetime) else datetime.fromisoformat(ts)

    trip_start = safe_to_datetime(trip.start_time)
    trip_end = safe_to_datetime(trip.end_time)

    # Fetch all events for the vehicle
    all_events = EventLog.query.filter(EventLog.vehicle_id == trip.vehicle_id).all()

    print("Trip time:", trip_start, "to", trip_end)
    for e in all_events:
        e_time = safe_to_datetime(e.timestamp)
        print(f"{'✅' if trip_start <= e_time <= trip_end else '❌'} {e.event_type} @ {e_time}")
    # Filter only those that are within the trip time
    events = []
    for e in all_events:
        e_time = safe_to_datetime(e.timestamp)
        if trip_start <= e_time <= trip_end:
            events.append({
                "event_type": e.event_type,
                "timestamp": e_time.strftime('%Y-%m-%d %H:%M:%S'),
                "latitude": e.latitude,
                "longitude": e.longitude
            })

    return render_template("trip-detail.html", trip=trip,
                           from_location=from_location,
                           to_location=to_location,
                           events=events)


# @app.route("/vehicle-reports")
# def vehicle_reports():
#     return render_template("vehicle-reports.html", vehicle_report_data=report_data)

@app.route("/vehicle-reports")
def vehicle_reports():
    vehicles = Vehicle.query.all()
    return render_template("vehicle-reports.html", vehicle_report_data=vehicles)

# @app.route("/driver-reports")
# def driver_reports():
#     return render_template("driver-reports.html", driver_report_data=report_data)


@app.route("/driver-reports")
def driver_reports():
    drivers = Driver.query.all()
    driver_report_data = []

    for driver in drivers:
        vehicles = driver.vehicles  # assuming relationship is defined
        total_distance = 0
        total_ha = 0
        total_hb = 0
        total_hc = 0
        total_score = 0
        vehicle_count = len(vehicles)

        for vehicle in vehicles:
            total_distance += vehicle.total_distance_monthly or 0
            total_ha += vehicle.total_ha or 0
            total_hb += vehicle.total_hb or 0
            total_hc += vehicle.total_hc or 0
            total_score += vehicle.monthly_safety_score or 0

        # To avoid division by zero
        avg_score = int(total_score / vehicle_count) if vehicle_count else 0

        driver_report_data.append({
            "name": driver.driver_name,
            "distance": round(total_distance, 2),
            "ha": total_ha,
            "hb": total_hb,
            "hc": total_hc,
            "score": avg_score
        })

    return render_template("driver-reports.html", driver_report_data=driver_report_data)

@app.route("/risk-prediction")
def risk_prediction():
    results = run_risk_classification()
    return render_template(
        "risk-prediction.html",
        safe_drivers=results['safe_drivers'],
        risky_drivers=results['risky_drivers'],
        best_vehicles=results['best_vehicles'],
        maintenance_vehicles=results['maintenance_vehicles']
    )

@app.route('/api/trip', methods=['POST'])
def receive_trip_data():
    data = request.json
    try:
        # Insert trip into trips table
        trip = Trip(
            vehicle_id=data['vehicle_id'],
            driver_id=data['driver_id'],
            start_time=data['start_time'],
            end_time=data['end_time'],
            start_latitude=data['start_latitude'],
            start_longitude=data['start_longitude'],
            end_latitude=data['end_latitude'],
            end_longitude=data['end_longitude'],
            distance_covered=data['distance'],
            trip_score=data['score'],
            harsh_acceleration=data['ha'],
            harsh_braking=data['hb'],
            harsh_cornering=data['hc']
        )
        db.session.add(trip)

        # Insert event logs
        for event in data.get('events', []):
            log = EventLog(
                vehicle_id=data['vehicle_id'],
                event_type=event['event_type'],
                timestamp=event['timestamp'],
                latitude=event['latitude'],
                longitude=event['longitude']
            )
            db.session.add(log)

        # ✅ Update vehicle table
        vehicle = Vehicle.query.get(data['vehicle_id'])
        if vehicle:
            vehicle.total_distance_weekly += data['distance']
            vehicle.total_distance_monthly += data['distance']
            vehicle.total_ha += data['ha']
            vehicle.total_hb += data['hb']
            vehicle.total_hc += data['hc']
            vehicle.monthly_safety_score = (vehicle.monthly_safety_score + data['score']) // 2  # Average score

        db.session.commit()
        return jsonify({'status': 'success'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route("/layout-static")
def layout_static():
    return render_template("layout-static.html")

@app.route("/light-sidenav")
def light_sidenav():
    return render_template("layout-sidenav-light.html")

@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/forgot-password")
def forgot_password():
    return render_template("password.html")

@app.route("/404")
def error_404():
    return render_template("404.html")

@app.route("/401")
def error_401():
    return render_template("401.html")

@app.route("/500")
def error_500():
    return render_template("500.html")

@app.route("/charts")
def charts():
    return render_template("charts.html")

@app.route("/tables")
def tables():
    return render_template("tables.html")


if __name__ == '__main__':
    app.run(debug=True, port=5002, host='0.0.0.0')

