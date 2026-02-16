import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
INSERT OR IGNORE INTO students
(student_id, name, department, year, distance_from_college_km)
VALUES (?, ?, ?, ?, ?)
""", ("S1001", "Rahul", "CSE", 3, 18))

cursor.execute("""
INSERT INTO semester_academic_record
(student_id, semester, attendance_percentage, gpa, backlogs)
VALUES (?, ?, ?, ?, ?)
""", ("S1001", 5, 62, 6.1, 2))

conn.commit()
conn.close()

print("✅ Data inserted successfully")
