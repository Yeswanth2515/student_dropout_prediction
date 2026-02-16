import sqlite3
import joblib
import numpy as np
import os

# Load model
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")
MODEL_PATH = os.path.join(BASE_DIR, "models", "dropout_model.pkl")

model = joblib.load(MODEL_PATH)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Fetch latest semester data
cursor.execute("""
SELECT s.student_id,
       r.semester,
       r.attendance_percentage,
       r.gpa,
       r.backlogs,
       s.distance_from_college_km
FROM semester_academic_record r
JOIN students s
ON r.student_id = s.student_id
ORDER BY r.semester DESC
LIMIT 1
""")

row = cursor.fetchone()

if row is None:
    print("❌ No academic data found in database.")
    print("👉 Please insert semester data before prediction.")
    conn.close()
    exit()


student_id, semester, attendance, gpa, backlogs, distance = row

X = np.array([[semester, attendance, gpa, backlogs, distance]])

# Predict probability
prob = model.predict_proba(X)[0][1]

# Risk classification
if prob < 0.4:
    risk = "Low"
elif prob < 0.7:
    risk = "Medium"
else:
    risk = "High"

# Store prediction
cursor.execute("""
INSERT INTO dropout_prediction
(student_id, semester, dropout_probability, risk_level)
VALUES (?, ?, ?, ?)
""", (student_id, semester, round(prob, 2), risk))

conn.commit()
conn.close()

print("✅ Prediction stored successfully")
print("Student:", student_id)
print("Dropout Probability:", round(prob, 2))
print("Risk Level:", risk)
