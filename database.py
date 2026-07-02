import sqlite3
import time

class DatabaseManager:
    def __init__(self, db_name="fuel_data.db"):
        self.db_name = db_name
        self.init_db()

    def init_db(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS trips (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    distance REAL,
                    liters REAL,
                    price REAL,
                    consumption REAL,
                    cost REAL,
                    image_path TEXT,
                    date_timestamp INTEGER
                )
            """)
            conn.commit()

    def add_trip(self, distance, liters, price, consumption, cost, image_path):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO trips (distance, liters, price, consumption, cost, image_path, date_timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (distance, liters, price, consumption, cost, image_path, int(time.time())))
            conn.commit()

    def get_all_trips(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT distance, liters, price, consumption, cost, image_path FROM trips ORDER BY id DESC")
            return cursor.fetchall()