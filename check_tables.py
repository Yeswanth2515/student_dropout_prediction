import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
SELECT name FROM sqlite_master WHERE type='table'
""")

tables = cursor.fetchall()
print("Tables in database:")
for t in tables:
    print("-", t[0])

conn.close()
