import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "pharmacy.db"

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS medicines(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            category TEXT NOT NULL,
            unit TEXT NOT NULL DEFAULT 'упак.',
            price REAL NOT NULL CHECK(price >= 0),
            min_stock INTEGER NOT NULL DEFAULT 0 CHECK(min_stock >= 0)
        );
        CREATE TABLE IF NOT EXISTS batches(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medicine_id INTEGER NOT NULL REFERENCES medicines(id),
            pharmacy_id INTEGER NOT NULL REFERENCES pharmacies(id),
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            expiry_date TEXT NOT NULL,
            purchase_price REAL NOT NULL CHECK(purchase_price >= 0)
        );
        CREATE TABLE IF NOT EXISTS pharmacies(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            address TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS prescriptions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_code TEXT NOT NULL,
            doctor TEXT NOT NULL,
            issue_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'новый'
        );
        CREATE TABLE IF NOT EXISTS prescription_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prescription_id INTEGER NOT NULL REFERENCES prescriptions(id),
            medicine_id INTEGER NOT NULL REFERENCES medicines(id),
            quantity INTEGER NOT NULL CHECK(quantity > 0)
        );
        CREATE TABLE IF NOT EXISTS movements(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medicine_id INTEGER NOT NULL REFERENCES medicines(id),
            pharmacy_id INTEGER NOT NULL REFERENCES pharmacies(id),
            movement_type TEXT NOT NULL CHECK(movement_type IN ('ПРИХОД','РАСХОД')),
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            unit_price REAL NOT NULL CHECK(unit_price >= 0),
            movement_date TEXT NOT NULL,
            note TEXT
        );
        """)
        # Ensure pharmacies exist before batches can reference them.
        con.execute("INSERT OR IGNORE INTO pharmacies(id,name,address) VALUES(1,'Аптека №1','Центральная точка')")
        con.execute("INSERT OR IGNORE INTO pharmacies(id,name,address) VALUES(2,'Аптека №2','Северная точка')")
        con.execute("INSERT OR IGNORE INTO pharmacies(id,name,address) VALUES(3,'Аптека №3','Южная точка')")
