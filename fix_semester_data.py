import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
SELECT student_id, year FROM students
""")

students = cursor.fetchall()

for student_id, year in students:
    min_sem = (year - 1) * 2
    max_sem = min_sem + 1

    cursor.execute("""
    DELETE FROM semester_academic_record
    WHERE student_id = ?
      AND (semester < ? OR semester > ?)
    """, (student_id, min_sem, max_sem))

conn.commit()
conn.close()

print("✅ Invalid semester records cleaned based on academic year")
