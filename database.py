import sqlite3

def get_db_connection():
    conn = sqlite3.connect('delivery_prod.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.executescript('''
    CREATE TABLE IF NOT EXISTS Locations (
        location_id INTEGER PRIMARY KEY,
        area_name TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS Routes (
        route_id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_id INTEGER,
        destination_id INTEGER,
        distance_km REAL NOT NULL,
        traffic_multiplier REAL DEFAULT 1.0,
        FOREIGN KEY (source_id) REFERENCES Locations(location_id),
        FOREIGN KEY (destination_id) REFERENCES Locations(location_id)
    );

    CREATE TABLE IF NOT EXISTS Drivers (
        driver_id INTEGER PRIMARY KEY,
        driver_name TEXT NOT NULL,
        current_location_id INTEGER,
        is_available INTEGER DEFAULT 1,
        FOREIGN KEY (current_location_id) REFERENCES Locations(location_id)
    );

    CREATE TABLE IF NOT EXISTS Orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT NOT NULL,
        restaurant_loc_id INTEGER,
        customer_loc_id INTEGER,
        priority INTEGER,
        assigned_driver_id INTEGER,
        total_distance REAL,
        status TEXT DEFAULT 'PENDING'
    );

    CREATE INDEX IF NOT EXISTS idx_driver_avail ON Drivers(is_available);
    ''')

    cursor.execute("SELECT COUNT(*) FROM Locations")
    if cursor.fetchone()[0] == 0:
        cursor.executemany('INSERT INTO Locations VALUES (?, ?)', [
            (1, 'Restaurant_Hub'), (2, 'MG_Road'), (3, 'Kukatpally'),
            (4, 'Hitech_City'), (5, 'Gachibowli')
        ])
        cursor.executemany('INSERT INTO Routes (source_id, destination_id, distance_km, traffic_multiplier) VALUES (?, ?, ?, ?)', [
            (1, 2, 4.0, 1.2), (2, 1, 4.0, 1.2),
            (1, 3, 2.0, 1.0), (3, 1, 2.0, 1.0),
            (2, 3, 1.0, 1.5), (3, 2, 1.0, 1.5),
            (2, 4, 5.0, 1.1), (4, 2, 5.0, 1.1),
            (3, 5, 10.0, 1.3), (5, 3, 10.0, 1.3),
            (4, 5, 2.0, 1.0), (5, 4, 2.0, 1.0)
        ])
        cursor.executemany('INSERT INTO Drivers VALUES (?, ?, ?, ?)', [
            (101, 'Ravi', 2, 1), (102, 'Suresh', 4, 1), (103, 'Kiran', 5, 1)
        ])
    conn.commit()
    conn.close()