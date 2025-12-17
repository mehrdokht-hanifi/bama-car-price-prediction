import sqlite3

conn = sqlite3.connect("cars.db")
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS cars (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand TEXT,
    model TEXT,
    year INTEGER,
    mileage INTEGER,
    trim TEXT,
    price INTEGER,
    location TEXT,
    url TEXT UNIQUE
)
""")

conn.commit()
conn.close()
print("Database created successfully.")
