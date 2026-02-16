import joblib
import numpy as np

# Load model
model = joblib.load("models/dropout_model.pkl")
label_encoder = joblib.load("models/label_encoder.pkl")

# Example input (NEW STUDENT DATA)
# semester, attendance, gpa, backlogs, distance
input_data = np.array([[5, 62, 6.1, 2, 18]])

# Predict probability
probability = model.predict_proba(input_data)[0][1]

# Risk classification
if probability < 0.4:
    risk = "Low"
elif probability < 0.7:
    risk = "Medium"
else:
    risk = "High"

print("Dropout Probability:", round(probability, 2))
print("Risk Level:", risk)
