import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import requests
import random
from datetime import datetime, timedelta

st.set_page_config(page_title="Cybersecurity Dashboard", layout="wide")

if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not st.session_state["authenticated"]:
    st.title("🔐 Employee Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        response = requests.post("http://127.0.0.1:5000/login", json={
            "username": username,
            "password": password
        })
        if response.status_code == 200:
            st.session_state["authenticated"] = True
            st.success("Login successful ✅")
        else:
            st.error("Invalid credentials ❌")
    st.stop()


def load_data():
    users = ['user001', 'user002', 'user003', 'user004']
    actions = ['download', 'upload', 'delete', 'access']
    locations = ['Head Office', 'Branch A', 'Remote', 'External IP']

    def random_timestamp():
        days_ago = random.randint(0, 10)
        return datetime.now() - timedelta(days=days_ago, hours=random.randint(0, 23))

    data = []
    for _ in range(200):
        ts = random_timestamp()
        data.append([
            ts,
            random.choice(users),
            random.choice(actions),
            random.randint(10, 2000),
            random.choice(locations)
        ])
    df = pd.DataFrame(data, columns=["Timestamp", "User", "Action", "File_Size_MB", "Location"])
    df['Hour'] = df['Timestamp'].dt.hour
    return df


def detect_anomalies(df):
    model = IsolationForest(contamination=0.1, random_state=42)
    df['Anomaly'] = model.fit_predict(df[['File_Size_MB', 'Hour']])
    return df

st.sidebar.title("📊 Dashboard Menu")
page = st.sidebar.radio("Navigate", ["Overview", "Anomalies by User", "Raw Logs"])

df = detect_anomalies(load_data())

if page == "Overview":
    st.title("🚨 Cybersecurity Monitoring Dashboard")
    st.metric("Total Records", len(df))
    st.metric("Unauthorized Activities", len(df[df['Anomaly'] == -1]))

    st.bar_chart(df['Action'].value_counts())

elif page == "Anomalies by User":
    st.title("👥 Anomalies per User")
    anomaly_count = df[df['Anomaly'] == -1].groupby("User").size()
    st.bar_chart(anomaly_count)

    st.write("Detailed Anomalous Records")
    st.dataframe(df[df['Anomaly'] == -1])

elif page == "Raw Logs":
    st.title("📜 Activity Logs")
    st.dataframe(df)
