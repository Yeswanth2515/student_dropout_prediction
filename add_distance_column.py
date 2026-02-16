import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("ALTER TABLE students ADD COLUMN distance INTEGER;")

conn.commit()
conn.close()

print("✅ distance column added")
