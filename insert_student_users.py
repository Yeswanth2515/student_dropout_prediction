import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Fetch all students
cursor.execute("SELECT student_id FROM students")
students = cursor.fetchall()

student_users = []
for (student_id,) in students:
    username = student_id
    password = f"Stud@{student_id[1:]}"  # e.g., Stud@1001
    role = "student"
    student_users.append((username, password, role))

cursor.executemany("""
INSERT OR IGNORE INTO users (username, password, role)
VALUES (?, ?, ?)
""", student_users)

conn.commit()
conn.close()

print("✅ Student login users inserted")
