import streamlit as st
import paho.mqtt.client as mqtt
import json
import queue
import pandas as pd
from streamlit_autorefresh import st_autorefresh

# ------------------ Dashboard Settings ------------------

st.set_page_config(
    page_title="Smart Factory Dashboard",
    page_icon="🏭",
    layout="wide"
)

BROKER = "localhost"
PORT = 1883
TOPIC = "smartfactory/production"

# ------------------ Dashboard Title ------------------

st.title("🏭 Smart Factory Production Bottleneck Prediction")
st.caption("Machine monitoring using MQTT and Machine Learning")

# ------------------ MQTT Setup ------------------

if "mqtt_queue" not in st.session_state:
    st.session_state.mqtt_queue = queue.Queue()

if "mqtt_data" not in st.session_state:
    st.session_state.mqtt_data = []

if "mqtt_client" not in st.session_state:

    data_queue = st.session_state.mqtt_queue

    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            print("Dashboard connected to MQTT!")
            client.subscribe(TOPIC)

    def on_message(client, userdata, msg):
        try:
            data = json.loads(msg.payload.decode())
            data_queue.put(data)
        except Exception as e:
            print("Message error:", e)

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2
    )

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, 60)
    client.loop_start()

    st.session_state.mqtt_client = client

# ------------------ Receive Data ------------------

while not st.session_state.mqtt_queue.empty():

    data = st.session_state.mqtt_queue.get()

    st.session_state.mqtt_data.append(data)

# Keep only the latest 500 records
st.session_state.mqtt_data = st.session_state.mqtt_data[-500:]

# ------------------ Auto Refresh ------------------

st_autorefresh(interval=1000, key="refresh")

# ------------------ Display Data ------------------

if st.session_state.mqtt_data:

    df = pd.DataFrame(st.session_state.mqtt_data)

    latest = df.iloc[-1]

    # Latest machine records
    latest_machines = df.drop_duplicates(
        subset="machine_id",
        keep="last"
    )

    st.subheader("Machine Status")

    cols = st.columns(4)

    for i, machine in enumerate(["M1", "M2", "M3", "M4"]):

        machine_data = latest_machines[
            latest_machines["machine_id"] == machine
        ]

        with cols[i]:

            st.markdown(f"### {machine}")

            if not machine_data.empty:

                row = machine_data.iloc[0]

                if row["predicted_bottleneck"] == 1:
                    st.error("⚠️ BOTTLENECK")
                else:
                    st.success("✅ NORMAL")

                st.metric(
                    "Production Rate",
                    row["production_rate"]
                )

                st.metric(
                    "Cycle Time",
                    f'{row["cycle_time"]} sec'
                )

                st.metric(
                    "Utilization",
                    f'{row["utilization"]}%'
                )

                st.metric(
                    "Idle Time",
                    f'{row["idle_time"]} sec'
                )

                st.metric(
                    "Prediction Confidence",
                    f'{row["prediction_confidence"] * 100:.2f}%'
                )

            else:
                st.info("Waiting for data...")

    # ------------------ Bottleneck Alert ------------------

    st.divider()

    st.subheader("🚨 Bottleneck Prediction Alerts")

    bottlenecks = latest_machines[
        latest_machines["predicted_bottleneck"] == 1
    ]

    if not bottlenecks.empty:

        for _, row in bottlenecks.iterrows():

            st.warning(
                f'Machine {row["machine_id"]} '
                f'is predicted to have a bottleneck! '
                f'Confidence: {row["prediction_confidence"] * 100:.2f}%'
            )

    else:
        st.success("No bottlenecks predicted in the latest machine records.")

    # ------------------ Charts ------------------

    st.divider()

    st.subheader("📊 Production Metrics")

    st.line_chart(
        df.set_index("timestamp")["production_rate"]
    )

    st.subheader("⏱️ Cycle Time")

    st.line_chart(
        df.set_index("timestamp")["cycle_time"]
    )

    st.subheader("🛑 Idle Time")

    st.line_chart(
        df.set_index("timestamp")["idle_time"]
    )

    st.subheader("📈 Machine Utilization")

    st.line_chart(
        df.set_index("timestamp")["utilization"]
    )

    # ------------------ Prediction History ------------------

    st.divider()

    st.subheader("📋 Prediction Data")

    st.dataframe(
        df.tail(20),
        use_container_width=True
    )

else:

    st.info(
        "Waiting for MQTT data... "
        "Start the publisher to receive production data."
    )