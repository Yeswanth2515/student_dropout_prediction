import sqlite3
import os
import joblib
import numpy as np
from datetime import datetime

# --------------------------------------------------
# PATH SETUP
# --------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")
MODEL_PATH = os.path.join(BASE_DIR, "models", "dropout_model.pkl")

# --------------------------------------------------
# LOAD TRAINED MODEL
# --------------------------------------------------
model = joblib.load(MODEL_PATH)

# --------------------------------------------------
# FEATURE EXTRACTION FUNCTION
# --------------------------------------------------
def extract_features(semester_records):
    """
    semester_records: list of tuples
    (semester, attendance, gpa, backlogs)
    """

    semester_records = sorted(semester_records, key=lambda x: x[0])

    attendances = [r[1] for r in semester_records]
    gpas = [r[2] for r in semester_records]
    backlogs = [r[3] for r in semester_records]

    latest_attendance = attendances[-1]
    avg_attendance = sum(attendances) / len(attendances)

    attendance_drop = (
        attendances[-2] - attendances[-1]
        if len(attendances) > 1 else 0
    )

    latest_gpa = gpas[-1]
    avg_gpa = sum(gpas) / len(gpas)

    gpa_trend = (
        gpas[-1] - gpas[-2]
        if len(gpas) > 1 else 0
    )

    total_backlogs = backlogs[-1]

    return [
        latest_attendance,
        avg_attendance,
        attendance_drop,
        latest_gpa,
        avg_gpa,
        gpa_trend,
        total_backlogs
    ]

# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# --------------------------------------------------
# FETCH ALL STUDENTS
# --------------------------------------------------
cursor.execute("""
SELECT student_id, year
FROM students
""")

students = cursor.fetchall()

# --------------------------------------------------
# RUN PREDICTION FOR EACH STUDENT
# --------------------------------------------------
for student_id, year in students:

    # Academic semester limits (REALISTIC)
    min_sem = (year - 1) * 2
    max_sem = min_sem + 1

    cursor.execute("""
    SELECT semester, attendance_percentage, gpa, backlogs
    FROM semester_academic_record
    WHERE student_id = ?
      AND semester BETWEEN ? AND ?
    ORDER BY semester
    """, (student_id, min_sem, max_sem))

    semester_records = cursor.fetchall()

    # Skip if no valid data
    if not semester_records:
        continue

    # Extract trend-based features
    features = extract_features(semester_records)
    X = np.array([features])

    # Predict probability
    prob = model.predict_proba(X)[0][1]

    # Risk categorization
    if prob >= 0.75:
        risk = "High"
    elif prob >= 0.40:
        risk = "Medium"
    else:
        risk = "Low"

    # Store prediction
    cursor.execute("""
    INSERT INTO dropout_prediction
    (student_id, dropout_probability, risk_level, prediction_date)
    VALUES (?, ?, ?, ?)
    """, (student_id, prob, risk, datetime.now()))

# --------------------------------------------------
# COMMIT & CLOSE
# --------------------------------------------------
conn.commit()
conn.close()

print("✅ Dropout prediction successfully completed for ALL students")
