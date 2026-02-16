import sqlite3
import os
import random

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Fetch students with their year
cursor.execute("SELECT student_id, year FROM students")
students = cursor.fetchall()

for student_id, year in students:
    max_completed_sem = year * 2 - 1   # 4th year → sem 7

    for sem in range(1, max_completed_sem + 1):

        # Check if semester already exists
        cursor.execute("""
        SELECT 1 FROM semester_academic_record
        WHERE student_id = ? AND semester = ?
        """, (student_id, sem))

        if cursor.fetchone() is None:
            attendance = random.randint(55, 95)
            gpa = round(random.uniform(5.5, 9.5), 2)
            backlogs = random.choice([0, 0, 1])

            cursor.execute("""
            INSERT INTO semester_academic_record
            (student_id, semester, attendance_percentage, gpa, backlogs)
            VALUES (?, ?, ?, ?, ?)
            """, (student_id, sem, attendance, gpa, backlogs))

conn.commit()
conn.close()

print("✅ All missing semester records filled correctly")
