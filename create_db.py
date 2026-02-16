import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_DIR, "student_dropout.db")

os.makedirs(DB_DIR, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    name TEXT,
    department TEXT,
    year INTEGER,
    distance_from_college_km REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS semester_academic_record (
    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    semester INTEGER,
    attendance_percentage REAL,
    gpa REAL,
    backlogs INTEGER
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS dropout_prediction (
    prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    semester INTEGER,
    dropout_probability REAL,
    risk_level TEXT,
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT CHECK(role IN ('admin','teacher','student'))
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS mentor_assignment (
    mentor_id INTEGER,
    student_id TEXT,
    FOREIGN KEY (mentor_id) REFERENCES users(user_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS intervention_notes (
    note_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    mentor_id INTEGER,
    notes TEXT,
    note_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (mentor_id) REFERENCES users(user_id)
)
""")





conn.commit()
conn.close()

print("✅ Database created at:", DB_PATH)
