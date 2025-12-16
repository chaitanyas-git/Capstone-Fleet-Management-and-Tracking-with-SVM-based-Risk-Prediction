import sqlite3
import random
# from main import db, Driver, Vehicle, app
#
# with app.app_context():
#     # Check if driver with ID 12 already exists
#     existing_driver = Driver.query.get(12)
#     if not existing_driver:
#         driver_12 = Driver(driver_id=12, driver_name="Test Driver", vehicle_id=12)
#         db.session.add(driver_12)
#         print("✅ Driver with ID 12 added.")
#     else:
#         print("⚠️ Driver with ID 12 already exists.")
#
#     # Check if vehicle with ID 12 already exists
#     existing_vehicle = Vehicle.query.get(12)
#     if not existing_vehicle:
#         vehicle_12 = Vehicle(
#             vehicle_id=12,
#             vehicle_number="TEST1234",
#             total_distance_weekly=0,
#             total_distance_monthly=0,
#             total_ha=0,
#             total_hb=0,
#             total_hc=0,
#             monthly_safety_score=0,
#             driver_id=12
#         )
#         db.session.add(vehicle_12)
#         print("✅ Vehicle with ID 12 added.")
#     else:
#         print("⚠️ Vehicle with ID 12 already exists.")
#
#     db.session.commit()
#     print("🚀 Database updated successfully.")

# def insert_data():
#
#     try:
#         fleet_db = sqlite3.connect("fleet-data.db")
#         cursor = fleet_db.cursor()
#         print("Connected to SQLite Database")
#
#         # Insert Drivers and Vehicles Data
#         report_data = [
#             ("MH12AB1234", "John Doe", 120, 13, 12, 10),
#             ("MH12XY4567", "Jane Smith", 95, 12, 10, 7),
#             ("MH14CD7890", "Michael Johnson", 150, 2, 15, 8),
#             ("MH01EF2345", "Emily Davis", 180, 14, 3, 15),
#             ("MH04GH6789", "Chris Brown", 75, 10, 1, 10),
#             ("MH05IJ1234", "Olivia Wilson", 135, 12, 2, 11),
#             ("MH06KL4567", "Daniel Lee", 160, 11, 0, 13),
#             ("MH07MN7890", "Sophia Taylor", 110, 13, 11, 19),
#             ("MH08OP2345", "James Anderson", 140, 12, 13, 12),
#             ("MH09QR6789", "Isabella Martin", 90, 21, 10, 10),
#             ("MH10ST1234", "William Garcia", 200, 15, 14, 9),
#         ]
#
#         for vehicle_number, driver_name, total_distance, ha, hb, hc in report_data:
#             cursor.execute('''INSERT OR IGNORE INTO vehicles (vehicle_number, total_distance_monthly, total_ha, total_hb, total_hc)
#                               VALUES (?, ?, ?, ?, ?)''', (vehicle_number, total_distance, ha, hb, hc))
#             cursor.execute('''INSERT OR IGNORE INTO drivers (driver_name, vehicle_id)
#                               VALUES (?, (SELECT vehicle_id FROM vehicles WHERE vehicle_number = ?))''', (driver_name, vehicle_number))
#
#         Insert Trips Data
#         trips_data = [
#             {
#                 'vehicle_number': 'MH12AB1234',
#                 'start_time': '2024-03-20 08:00:00',
#                 'end_time': '2024-03-20 12:00:00',
#                 'start_latitude': 19.0760,
#                 'start_longitude': 72.8777,
#                 'end_latitude': 18.5204,
#                 'end_longitude': 73.8567,
#                 'distance': 150,
#                 'harsh_acceleration': 20,
#                 'harsh_braking': 15,
#                 'harsh_cornering': 12,
#                 'safety_score': 85
#             },
#             {
#                 'vehicle_number': 'MH05IJ1234',
#                 'start_time': '2024-03-19 09:00:00',
#                 'end_time': '2024-03-19 14:00:00',
#                 'start_latitude': 28.7041,
#                 'start_longitude': 77.1025,
#                 'end_latitude': 30.7333,
#                 'end_longitude': 76.7794,
#                 'distance': 250,
#                 'harsh_acceleration': 7,
#                 'harsh_braking': 9,
#                 'harsh_cornering': 11,
#                 'safety_score': 92
#             }
#         ]
#
#         for trip in trips_data:
#             cursor.execute('''INSERT INTO trips (vehicle_id, start_time, end_time, start_latitude, start_longitude,
#                               end_latitude, end_longitude, distance_covered, trip_score, harsh_acceleration, harsh_braking, harsh_cornering)
#                               VALUES ((SELECT vehicle_id FROM vehicles WHERE vehicle_number = ?), ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
#                               (trip['vehicle_number'], trip['start_time'], trip['end_time'], trip['start_latitude'],
#                                trip['start_longitude'], trip['end_latitude'], trip['end_longitude'], trip['distance'],
#                                trip['safety_score'], trip['harsh_acceleration'], trip['harsh_braking'], trip['harsh_cornering']))

#         print("Data inserted successfully")
#         fleet_db.commit()
#
#     except Exception as e:
#         print(f"Error: {e}")
#     finally:
#         fleet_db.close()
#
# if __name__ == "__main__":
#     insert_data()


# def insert_fleet_data():
#     try:
#         fleet_db = sqlite3.connect("fleet-data.db")
#         cursor = fleet_db.cursor()
#
#         # Insert fleet summary data
#         fleet_summary_data = ("March 2025", 1200, 27, 54, 5, 89)
#         cursor.execute('''INSERT INTO fleet_summary (month, total_fleet_distance, total_fleet_ha, total_fleet_hb, total_fleet_hc, fleet_safety_score)
#                           VALUES (?, ?, ?, ?, ?, ?)''', fleet_summary_data)
#
#         # Insert weekly and monthly distance data into vehicles
#         vehicle_data = [
#             (150, 350, 85),
#             (200, 400, 88),
#             (250, 450, 90),
#             (300, 500, 82),
#             (350, 550, 87),
#             (400, 600, 91)
#         ]
#
#         for data in vehicle_data:
#             cursor.execute('''UPDATE vehicles
#                               SET total_distance_weekly = ?,
#                                   total_distance_monthly = ?,
#                                   monthly_safety_score = ?
#                               WHERE vehicle_id = ?''', data + (data[0] // 50,))
#
#         fleet_db.commit()
#         print("Fleet data inserted successfully")
#     except Exception as e:
#         print(f"Error: {e}")
#     finally:
#         fleet_db.close()
#
# if __name__ == "__main__":
#     insert_fleet_data()


# def insert_event_logs():
#     try:
#         fleet_db = sqlite3.connect("fleet-data.db")
#         cursor = fleet_db.cursor()
#
#         # Sample event log data including location
#         event_logs = [
#             ("MH12AB1234", "2024-03-20 08:30:00", "HB", 19.0760, 72.8777),
#             ("MH12AB1234", "2024-03-20 09:15:00", "HA", 18.5204, 73.8567),
#             ("MH14CD7890", "2024-03-21 10:00:00", "HC", 19.2183, 72.9781),
#             ("MH05IJ1234", "2024-03-22 11:45:00", "HB", 18.6500, 73.7700),
#             ("MH06KL4567", "2024-03-23 14:30:00", "HA", 19.0330, 73.0297),
#         ]
#
#         for vehicle_number, timestamp, event_type, lat, lon in event_logs:
#             cursor.execute('''INSERT INTO event_logs (vehicle_id, timestamp, event_type, latitude, longitude)
#                               VALUES ((SELECT vehicle_id FROM vehicles WHERE vehicle_number = ?), ?, ?, ?, ?)''',
#                            (vehicle_number, timestamp, event_type, lat, lon))
#
#         fleet_db.commit()
#         print("Event log data inserted successfully")
#     except Exception as e:
#         print(f"Error: {e}")
#     finally:
#         fleet_db.close()
#
# if __name__ == "__main__":
#     insert_event_logs()


# def update_driver_ids():
#     try:
#         fleet_db = sqlite3.connect("fleet-data.db")
#         cursor = fleet_db.cursor()
#
#         report_data = [
#             ("MH12AB1234", "John Doe"),
#             ("MH12XY4567", "Jane Smith"),
#             ("MH14CD7890", "Michael Johnson"),
#             ("MH01EF2345", "Emily Davis"),
#             ("MH04GH6789", "Chris Brown"),
#             ("MH05IJ1234", "Olivia Wilson"),
#             ("MH06KL4567", "Daniel Lee"),
#             ("MH07MN7890", "Sophia Taylor"),
#             ("MH08OP2345", "James Anderson"),
#             ("MH09QR6789", "Isabella Martin"),
#             ("MH10ST1234", "William Garcia"),
#         ]
#
#         for vehicle_number, driver_name in report_data:
#             cursor.execute('''UPDATE vehicles
#                               SET driver_id = (SELECT driver_id FROM drivers WHERE driver_name = ?)
#                               WHERE vehicle_number = ?''', (driver_name, vehicle_number))
#
#         fleet_db.commit()
#         print("Driver IDs updated successfully.")
#     except Exception as e:
#         print(f"Error: {e}")
#     finally:
#         fleet_db.close()
#
# update_driver_ids()


# def update_null_columns_with_random_values():
#     try:
#         fleet_db = sqlite3.connect("fleet-data.db")
#         cursor = fleet_db.cursor()
#
#         # Fetch all vehicles with NULL total_distance_weekly or monthly_safety_score
#         cursor.execute('''
#             SELECT vehicle_id FROM vehicles
#             WHERE total_distance_weekly IS NULL OR monthly_safety_score IS NULL
#         ''')
#         vehicles = cursor.fetchall()
#
#         for (vehicle_id,) in vehicles:
#             # Generate random values
#             weekly_distance = random.randint(50, 100)  # Example: 50 to 250 km
#             safety_score = random.randint(60, 100)     # Example: score between 60 to 100
#
#             # Update the row
#             cursor.execute('''
#                 UPDATE vehicles
#                 SET total_distance_weekly = ?, monthly_safety_score = ?
#                 WHERE vehicle_id = ?
#             ''', (weekly_distance, safety_score, vehicle_id))
#
#         fleet_db.commit()
#         print("Random values inserted into NULL columns successfully.")
#     except Exception as e:
#         print(f"Error: {e}")
#     finally:
#         fleet_db.close()
#
# update_null_columns_with_random_values()

# def insert_clean_trips():
#     try:
#         fleet_db = sqlite3.connect("fleet-data.db")
#         cursor = fleet_db.cursor()
#         print("Connected to SQLite")
#
#         trips_data = [
#             {
#                 'vehicle_number': 'MH12AB1234',
#                 'start_time': '2024-03-20 08:00:00',
#                 'end_time': '2024-03-20 12:00:00',
#                 'start_latitude': 19.0760,
#                 'start_longitude': 72.8777,
#                 'end_latitude': 18.5204,
#                 'end_longitude': 73.8567,
#                 'distance': 150,
#                 'harsh_acceleration': 12,
#                 'harsh_braking': 8,
#                 'harsh_cornering': 5,
#                 'safety_score': 88
#             },
#             {
#                 'vehicle_number': 'MH05IJ1234',
#                 'start_time': '2024-03-19 09:00:00',
#                 'end_time': '2024-03-19 14:00:00',
#                 'start_latitude': 28.7041,
#                 'start_longitude': 77.1025,
#                 'end_latitude': 30.7333,
#                 'end_longitude': 76.7794,
#                 'distance': 250,
#                 'harsh_acceleration': 15,
#                 'harsh_braking': 10,
#                 'harsh_cornering': 9,
#                 'safety_score': 91
#             }
#         ]
#
#         for trip in trips_data:
#             # Get vehicle_id and driver_id from vehicles table
#             cursor.execute("SELECT vehicle_id, driver_id FROM vehicles WHERE vehicle_number = ?", (trip['vehicle_number'],))
#             result = cursor.fetchone()
#
#             if result:
#                 vehicle_id, driver_id = result
#                 cursor.execute('''INSERT INTO trips (vehicle_id, driver_id, start_time, end_time,
#                                   start_latitude, start_longitude, end_latitude, end_longitude,
#                                   distance_covered, trip_score, harsh_acceleration, harsh_braking, harsh_cornering)
#                                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
#                                (vehicle_id, driver_id, trip['start_time'], trip['end_time'],
#                                 trip['start_latitude'], trip['start_longitude'],
#                                 trip['end_latitude'], trip['end_longitude'],
#                                 trip['distance'], trip['safety_score'],
#                                 trip['harsh_acceleration'], trip['harsh_braking'], trip['harsh_cornering']))
#             else:
#                 print(f"[!] Vehicle {trip['vehicle_number']} not found in DB — skipping.")
#
#         fleet_db.commit()
#         print("✅ Clean trips inserted successfully.")
#
#     except Exception as e:
#         print(f"❌ Error: {e}")
#     finally:
#         fleet_db.close()
#
# insert_clean_trips()



# def calculate_score(distance, ha, hb, hc):
#     # Adjusted weights — more punishing
#     weight_ha = 2.0
#     weight_hb = 1.5
#     weight_hc = 1.2
#
#     harsh_penalty = (ha * weight_ha) + (hb * weight_hb) + (hc * weight_hc)
#
#     # Reduce max bonus from distance
#     distance_bonus = min(distance / 20, 7)  # Max 7 pts for distance
#
#     base_score = 100
#     score = base_score - harsh_penalty + distance_bonus
#
#     return max(0, min(100, int(score)))  # Clamp between 0 and 100
#
# def overwrite_data_with_logical_scores():
#     try:
#         fleet_db = sqlite3.connect("fleet-data.db")
#         cursor = fleet_db.cursor()
#
#         # Improved dummy data: Mix of good, average, and clearly risky behavior
#         dummy_data = [
#             (150, 5, 6, 4),  # Moderate driver                 ~86
#             (70, 17, 15, 13),  # Worst case (red zone)           ~35
#             (210, 2, 1, 1),  # Very safe, high distance        ~100
#             (100, 11, 10, 9),  # Clearly risky driver            ~61
#             (140, 7, 5, 5),  # Borderline harsh                ~82
#             (90, 13, 11, 10),  # Very risky                      ~54
#             (170, 4, 4, 3),  # Decent, but harsher             ~92
#             (120, 10, 9, 7),  # Risky, not totally unsafe       ~69
#             (190, 3, 2, 2),  # Safe, some events               ~97
#             (130, 8, 7, 6),  # On the riskier side             ~76
#             (80, 15, 13, 11),  # Extremely risky                 ~45
#         ]
#
#         # Fetch all vehicle IDs
#         cursor.execute('SELECT vehicle_id FROM vehicles')
#         vehicles = cursor.fetchall()
#
#         for idx, (vehicle_id,) in enumerate(vehicles):
#             if idx >= len(dummy_data):
#                 break  # Just in case there are more vehicles than entries
#
#             distance, ha, hb, hc = dummy_data[idx]
#             score = calculate_score(distance, ha, hb, hc)
#             weekly_distance = int(distance / 4)
#
#             # Update the values
#             cursor.execute('''
#                 UPDATE vehicles
#                 SET total_distance_monthly = ?, total_ha = ?, total_hb = ?, total_hc = ?,
#                     total_distance_weekly = ?, monthly_safety_score = ?
#                 WHERE vehicle_id = ?
#             ''', (distance, ha, hb, hc, weekly_distance, score, vehicle_id))
#
#         fleet_db.commit()
#         print("✅ Updated with more realistic dummy data and logical safety scores.")
#     except Exception as e:
#         print(f"❌ Error: {e}")
#     finally:
#         fleet_db.close()
#
# overwrite_data_with_logical_scores()

def insert_bulk_driver_vehicle_data():
    def calculate_score(distance, ha, hb, hc):
        weight_ha = 2.0
        weight_hb = 1.5
        weight_hc = 1.2
        harsh_penalty = (ha * weight_ha) + (hb * weight_hb) + (hc * weight_hc)
        distance_bonus = min(distance / 20, 7)
        score = 100 - harsh_penalty + distance_bonus
        return max(0, min(100, int(score)))

    try:
        fleet_db = sqlite3.connect("fleet-data.db")
        cursor = fleet_db.cursor()

        for i in range(13, 213):  # IDs 13 to 212
            vehicle_number = f"MH{random.randint(11, 99):02d}ZT{i}"
            driver_name = f"Driver {i}"
            monthly_distance = random.randint(100, 300)
            weekly_distance = monthly_distance // 4
            ha = random.randint(0, 20)
            hb = random.randint(0, 20)
            hc = random.randint(0, 20)
            score = calculate_score(monthly_distance, ha, hb, hc)

            # Insert into vehicles
            cursor.execute('''INSERT INTO vehicles (
                vehicle_id, vehicle_number, total_distance_weekly, total_distance_monthly,
                total_ha, total_hb, total_hc, monthly_safety_score, driver_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (i, vehicle_number, weekly_distance, monthly_distance, ha, hb, hc, score, i))

            # Insert into drivers
            cursor.execute('''INSERT INTO drivers (
                driver_id, driver_name, vehicle_id)
                VALUES (?, ?, ?)''', (i, driver_name, i))

        fleet_db.commit()
        print("✅ Successfully inserted 200 new drivers and vehicles.")
    except Exception as e:
        print(f"❌ Error inserting driver/vehicle data: {e}")
    finally:
        fleet_db.close()

# Call the function
insert_bulk_driver_vehicle_data()