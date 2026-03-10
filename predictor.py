import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression

def train_models():
    df = pd.read_csv("machine_data.csv")
    df["vibration_delta"] = df["vibration"].diff().fillna(0)
    
    # Watchdog
    watchdog = IsolationForest(contamination=0.02, random_state=42)
    watchdog.fit(df[["vibration_delta"]])

    # Oracle (Linear Regression)
    # We force a real-world threshold for your small motor
    slope = 0.0002 
    failure_threshold = 1.8  # Real-world limit for your motor
    
    return watchdog, slope, failure_threshold

watchdog, slope, FAILURE_THRESHOLD = train_models()

class Predictor:
    def __init__(self):
        self.prev_vibration = None

    def predict(self, run_time, vibration):
        if self.prev_vibration is None:
            delta = 0
        else:
            delta = vibration - self.prev_vibration
        self.prev_vibration = vibration

        # Anomaly
        delta_df = pd.DataFrame([[delta]], columns=["vibration_delta"])
        anomaly = watchdog.predict(delta_df)[0]

        # RUL Math
        time_to_failure = (FAILURE_THRESHOLD - vibration) / slope
        time_to_failure = max(0, time_to_failure)

        return {
            "anomaly": int(anomaly),
            "remaining_life_hours": round(time_to_failure, 1),
            "predicted_failure_hour": round(run_time + time_to_failure, 1)
        }