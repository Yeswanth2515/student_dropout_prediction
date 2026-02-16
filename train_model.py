import pandas as pd
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# --------------------------------------------------
# PATHS
# --------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "student_dropout_sample_dataset_600_rows.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "dropout_model.pkl")

# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------
df = pd.read_csv(DATA_PATH)

# --------------------------------------------------
# FEATURE ENGINEERING FUNCTION
# --------------------------------------------------
def extract_features(student_df):
    student_df = student_df.sort_values("semester")

    attendances = student_df["attendance_percentage"].tolist()
    gpas = student_df["gpa"].tolist()
    backlogs = student_df["backlogs"].tolist()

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
# BUILD TRAINING DATASET
# --------------------------------------------------
X = []
y = []

for student_id, student_data in df.groupby("student_id"):
    features = extract_features(student_data)
    latest = student_data.sort_values("semester").iloc[-1]
    attendance = latest["attendance_percentage"]
    gpa = latest["gpa"]
    backlogs = latest["backlogs"]

# Rule-based dropout label
    label = 1 if (attendance < 65 or gpa < 6.0 or backlogs >= 2) else 0

    X.append(features)
    y.append(label)

# --------------------------------------------------
# TRAIN / TEST SPLIT
# --------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# --------------------------------------------------
# TRAIN MODEL
# --------------------------------------------------
model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

# --------------------------------------------------
# EVALUATION
# --------------------------------------------------
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print("Model Accuracy:", accuracy)

# --------------------------------------------------
# SAVE MODEL
# --------------------------------------------------
joblib.dump(model, MODEL_PATH)
print("✅ Model trained and saved successfully")
