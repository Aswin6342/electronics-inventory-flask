import sqlite3

conn = sqlite3.connect("components.db")

conn.execute("""
CREATE TABLE components (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    value TEXT NOT NULL,
    quantity INTEGER NOT NULL
)
""")

conn.close()

print("Database created successfully!")
