import pandas as pd
import json
import time
import joblib
import paho.mqtt.client as mqtt

# MQTT settings
BROKER = "localhost"
PORT = 1883
TOPIC = "smartfactory/production"

# Load dataset
df = pd.read_csv("factory_data.csv")

# Load trained ML model
model = joblib.load("bottleneck_model.pkl")

# Connect to MQTT broker
client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2
)

client.connect(BROKER, PORT, 60)

print("Connected to MQTT broker!")
print("Sending ML predictions...")

# Features used for ML prediction
features = [
    "machine_id",
    "production_rate",
    "cycle_time",
    "idle_time",
    "utilization"
]

for _, row in df.iterrows():

    # Prepare input data
    input_data = pd.DataFrame([row[features]])

    # Predict bottleneck
    prediction = int(model.predict(input_data)[0])

    # Prediction probability
    probability = model.predict_proba(input_data)[0]
    confidence = float(probability[prediction])

    # Create MQTT message
    data = {
        "timestamp": str(row["timestamp"]),
        "machine_id": str(row["machine_id"]),
        "production_rate": float(row["production_rate"]),
        "cycle_time": float(row["cycle_time"]),
        "idle_time": float(row["idle_time"]),
        "utilization": float(row["utilization"]),
        "predicted_bottleneck": prediction,
        "prediction_confidence": round(confidence, 4)
    }

    # Convert to JSON
    message = json.dumps(data)

    # Publish message
    client.publish(TOPIC, message)

    print("Published:", message)

    time.sleep(2)

client.disconnect()

print("ML data transmission completed!")