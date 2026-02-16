import sqlite3
import os
import random

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Fetch students
cursor.execute("SELECT student_id, year FROM students")
students = cursor.fetchall()

for student_id, year in students:
    min_sem = (year - 1) * 2
    max_sem = min_sem + 1

    for sem in range(min_sem, max_sem + 1):
        attendance = random.randint(55, 95)
        gpa = round(random.uniform(5.5, 9.5), 2)
        backlogs = random.choice([0, 0, 1, 2])

        cursor.execute("""
        INSERT INTO semester_academic_record
        (student_id, semester, attendance_percentage, gpa, backlogs)
        VALUES (?, ?, ?, ?, ?)
        """, (student_id, sem, attendance, gpa, backlogs))

conn.commit()
conn.close()

print("✅ Demo semester data inserted")
