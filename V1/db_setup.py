import sqlite3

def create_database():
    try:
        fleet_db = sqlite3.connect("fleet-data.db")
        cursor = fleet_db.cursor()
        print("Connected to SQLite Database")

        # Create Drivers Table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS drivers (
            driver_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            vehicle_id INTEGER UNIQUE
        );
        ''')

        # Create Vehicles Table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS vehicles (
            vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT UNIQUE NOT NULL,
            driver_id INTEGER UNIQUE,
            total_ha INTEGER DEFAULT 0,
            total_hb INTEGER DEFAULT 0,
            total_hc INTEGER DEFAULT 0,
            total_distance_weekly REAL DEFAULT 0.0,
            total_distance_monthly REAL DEFAULT 0.0,
            monthly_safety_score REAL DEFAULT 0.0
        );
        ''')

        # Create Trips Table with HA, HB, HC
        cursor.execute('''CREATE TABLE IF NOT EXISTS trips (
                                trip_id INTEGER PRIMARY KEY AUTOINCREMENT,
                                vehicle_id INTEGER,
                                start_time TEXT,
                                end_time TEXT,
                                start_latitude REAL,
                                start_longitude REAL,
                                end_latitude REAL,
                                end_longitude REAL,
                                distance_covered REAL,
                                trip_score REAL,
                                harsh_acceleration INTEGER DEFAULT 0,
                                harsh_braking INTEGER DEFAULT 0,
                                harsh_cornering INTEGER DEFAULT 0,
                                FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
                            )''')

        # Create Event Logs Table
        cursor.execute('''CREATE TABLE IF NOT EXISTS event_logs (
                                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                                vehicle_id INTEGER,
                                event_type TEXT CHECK (event_type IN ('HA', 'HB', 'HC')),
                                timestamp TEXT,
                                latitude REAL,
                                longitude REAL,
                                FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
                            )''')

        # Create Fleet Summary Table
        cursor.execute('''CREATE TABLE IF NOT EXISTS fleet_summary (
                                summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
                                month TEXT,
                                total_fleet_distance REAL,
                                total_fleet_ha INTEGER,
                                total_fleet_hb INTEGER,
                                total_fleet_hc INTEGER,
                                fleet_safety_score REAL
                            )''')

        print("Tables created successfully")
        fleet_db.commit()
    except Exception as e:
        print(f"Error: {e}")
    finally:
        fleet_db.close()

if __name__ == "__main__":
    create_database()
