import sqlite3
import os
import random

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# -----------------------------
# 1️⃣ INSERT TEACHERS
# -----------------------------
# -----------------------------
# 1️⃣ INSERT TEACHERS (REALISTIC)
# -----------------------------
teachers = [
    ("anil.kumar", "Anil@123", "teacher"),
    ("sneha.reddy", "Sneha@234", "teacher"),
    ("rahul.sharma", "Rahul@345", "teacher"),
    ("priya.verma", "Priya@456", "teacher"),
    ("vijay.naik", "Vijay@567", "teacher"),
]

cursor.executemany("""
INSERT OR IGNORE INTO users (username, password, role)
VALUES (?, ?, ?)
""", teachers)


# Fetch teacher IDs
cursor.execute("SELECT user_id FROM users WHERE role='teacher'")
teacher_ids = [row[0] for row in cursor.fetchall()]

# -----------------------------
# 2️⃣ INSERT STUDENTS
# -----------------------------
students = []
year = student_year   # fetched from students table
min_sem = (year - 1) * 2
max_sem = min_sem + 1

for sem in range(min_sem, max_sem + 1):
    # insert semester record

for i in range(1, 31):
    student_id = f"S{1000 + i}"
    name = f"Student_{i}"
    dept = random.choice(["CSE", "ECE", "EEE", "MECH"])
    year = random.choice([2, 3, 4])
    distance = round(random.uniform(2, 30), 1)
    students.append((student_id, name, dept, year, distance))

cursor.executemany("""
INSERT OR IGNORE INTO students
(student_id, name, department, year, distance_from_college_km)
VALUES (?, ?, ?, ?, ?)
""", students)

# -----------------------------
# 3️⃣ ASSIGN STUDENTS TO TEACHERS
# -----------------------------
assignments = []
for idx, student in enumerate(students):
    mentor_id = teacher_ids[idx % len(teacher_ids)]
    assignments.append((mentor_id, student[0]))

cursor.executemany("""
INSERT INTO mentor_assignment (mentor_id, student_id)
VALUES (?, ?)
""", assignments)

# -----------------------------
# 4️⃣ INSERT SEMESTER-WISE DATA
# -----------------------------
semester_records = []

for student in students:
    student_id = student[0]
    base_attendance = random.randint(70, 90)
    base_gpa = round(random.uniform(6.0, 8.5), 2)
    backlogs = 0

    for sem in range(1, random.randint(4, 6)):
        attendance = max(45, base_attendance - random.randint(0, 10))
        gpa = max(4.5, round(base_gpa - random.uniform(0, 1.0), 2))
        backlogs += random.choice([0, 0, 1])

        semester_records.append((
            student_id,
            sem,
            attendance,
            gpa,
            backlogs
        ))

cursor.executemany("""
INSERT INTO semester_academic_record
(student_id, semester, attendance_percentage, gpa, backlogs)
VALUES (?, ?, ?, ?, ?)
""", semester_records)

conn.commit()
conn.close()

print("✅ Inserted:")
print("   • 5 Teachers")
print("   • 30 Students")
print("   • Mentor assignments")
print("   • Semester-wise academic records")
