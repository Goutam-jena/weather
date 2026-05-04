import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import numpy as np

app = Flask(__name__)
CORS(app) # Allows your Node.js backend to call this API

# --- MOCK ML MODEL SETUP ---
# In a real scenario, you would load a .pkl file here.
# For now, let's create a logic that predicts risk based on 3 factors:
# 1. Historical Frequency, 2. Current Humidity, 3. Wind Speed
def train_mock_model():
    # Features: [FloodFreq, Humidity, WindSpeed] -> Label: 0(Low), 1(Med), 2(High)
    X = np.array([
        [0.1, 40, 5], [0.2, 45, 10], [0.8, 85, 40], 
        [0.9, 90, 50], [0.5, 60, 20], [0.3, 50, 15]
    ])
    y = np.array([0, 0, 2, 2, 1, 1])
    model = RandomForestClassifier(n_estimators=10)
    model.fit(X, y)
    return model

model = train_mock_model()

@app.route('/predict-risk', methods=['POST'])
def predict_risk():
    try:
        data = request.get_json()
        
        # Expecting coordinates or factors from backend
        # For this demo, let's assume the backend sends these values
        humidity = data.get('humidity', 50)
        wind_speed = data.get('wind_speed', 15)
        historical_score = data.get('historical_score', 0.5)

        # Make prediction
        input_data = np.array([[historical_score, humidity, wind_speed]])
        prediction = model.predict(input_data)[0]
        confidence = model.predict_proba(input_data).max()

        risk_levels = ["Low", "Moderate", "High"]
        
        return jsonify({
            "status": "success",
            "risk_score": int(prediction),
            "risk_level": risk_levels[prediction],
            "confidence": round(float(confidence), 2),
            "recommendation": get_recommendation(risk_levels[prediction])
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

def get_recommendation(level):
    if level == "High":
        return "Immediate evacuation drills recommended. Check emergency supplies."
    if level == "Moderate":
        return "Stay alert. Review safety modules and community guidelines."
    return "Risk is low. Continue routine preparedness checks."

if __name__ == '__main__':
    # Running on 5002 as per your main backend .env config
    port = int(os.environ.get("PORT", 5002))
    print(f"--- ML Risk Prediction Service running on port {port} ---")
    app.run(host='0.0.0.0', port=port)