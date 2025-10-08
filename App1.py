
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st


def load_data():
    from datetime import datetime, timedelta
    import random
    users = ['user001', 'user002', 'user003', 'user004']
    locations = ['Head Office', 'Branch A', 'Remote', 'External IP']
    actions = ['download', 'upload', 'delete', 'access']

    def random_timestamp():
        days_ago = random.randint(0, 30)
        random_time = datetime.now() - timedelta(days=days_ago, hours=random.randint(0, 23), minutes=random.randint(0, 59))
        return random_time.strftime("%Y-%m-%d %H:%M:%S")

    data = []
    for _ in range(100):
        timestamp = random_timestamp()
        user = random.choice(users)
        action = random.choice(actions)
        file_size = random.randint(10, 1500)
        ip = f"192.168.{random.randint(0, 255)}.{random.randint(0, 255)}"
        location = random.choice(locations)
        data.append([timestamp, user, action, file_size, ip, location])

    df = pd.DataFrame(data, columns=["Timestamp", "User", "Action", "File_Size_MB", "IP_Address", "Location"])
    df['Timestamp'] = pd.to_datetime(df['Timestamp'])
    df['Hour'] = df['Timestamp'].dt.hour
    return df

def detect_anomalies(df):
    from sklearn.ensemble import IsolationForest
    model = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
    df['Anomaly'] = model.fit_predict(df[['File_Size_MB', 'Hour']])
    return df


if __name__ == '__main__':
    df = load_data()
    df = detect_anomalies(df)

    print("\nAnomaly Detection Summary")
    print("---------------------------")
    print(f"Total Records: {len(df)}")
    print(f"Anomalies Detected: {len(df[df['Anomaly'] == -1])}\n")

    print("Sample Anomalies:")
    print(df[df['Anomaly'] == -1].head())


    plt.figure(figsize=(10, 6))
    sns.histplot(data=df, x='File_Size_MB', hue='Anomaly', kde=True, palette='Set2')
    plt.title('File Size Distribution by Anomaly')
    plt.xlabel('File Size (MB)')
    plt.ylabel('Frequency')
    plt.tight_layout()
    st.pyplot()

     
    