import sqlite3
import os
import random

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("SELECT student_id FROM students")
students = cursor.fetchall()

for (student_id,) in students:
    distance = random.randint(1, 35)  # realistic daily travel distance
    cursor.execute("""
    UPDATE students
    SET distance = ?
    WHERE student_id = ?
    """, (distance, student_id))

conn.commit()
conn.close()

print("✅ Distance updated for all students")
