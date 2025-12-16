from main import db, Vehicle, Driver, FleetSummary, Trip, EventLog
from sqlalchemy import inspect
from main import app, db

with app.app_context():
    inspector = inspect(db.engine)
    print(inspector.get_table_names())  # This will list all tables
    # Check if there's data in FleetSummary
    print(FleetSummary.query.all())
    inspector = inspect(db.engine)
    print("Tables:", inspector.get_table_names())

    # Check if data exists in all tables
    print("FleetSummary Data:", FleetSummary.query.all())
    print("Vehicle Data:", Vehicle.query.all())
    print("Driver Data:", Driver.query.all())
    print("Trip Data:", Trip.query.all())
    print("EventLog Data:", EventLog.query.all())
