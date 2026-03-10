import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt

from MachineDataSource import MachineDataSource
from MachineLogger import MachineLogger

# =======================================================
# LAYER 3 — OFFLINE TRAINING (WATCHDOG + ORACLE)
# =======================================================

# 1. Load historical data
df = pd.read_csv("machine_data.csv")

# ---------------- WATCHDOG (ANOMALY DETECTION) ----------------

# Drift-aware feature
df["vibration_delta"] = df["vibration"].diff().fillna(0)

# 3-sigma filter to keep "mostly normal" behavior
threshold = 3 * df["vibration_delta"].std()
normal_deltas = df[df["vibration_delta"].abs() < threshold]

# Train Isolation Forest ONLY on normal-ish data
X_train = normal_deltas[["vibration_delta"]]

watchdog = IsolationForest(contamination=0.02, random_state=42)
watchdog.fit(X_train)

# Tag dataset for your own verification (optional)
df["anomaly"] = watchdog.predict(df[["vibration_delta"]])
print(df[["run_time","vibration","vibration_delta","anomaly"]].iloc[30:60])

# ---------------- ORACLE (RUL REGRESSOR) ----------------

# Train wear model ONLY on normal data
df_clean = df[df["anomaly"] == 1].copy()

X = df_clean[["run_time"]]
y = df_clean[["vibration"]]

oracle = LinearRegression()
oracle.fit(X, y)

# Extract physics
slope = oracle.coef_[0][0]
intercept = oracle.intercept_[0]

# Define failure threshold (you can change this later)
FAILURE_THRESHOLD = df["vibration"].max() * 1.5
print("Failure Threshold:", FAILURE_THRESHOLD)

print(f"\nTrained Wear Model: vibration ≈ {slope:.5f} * run_time + {intercept:.3f}")

# -------------------------------------------------------
# (Optional) Visualization of wear trend
# -------------------------------------------------------
plt.figure(figsize=(10, 6))
plt.scatter(df_clean['run_time'], df_clean['vibration'],
            color='blue', alpha=0.3, s=10, label='Normal Wear')

future_x = pd.DataFrame({"run_time": [0, 1000]})
future_y = oracle.predict(future_x)


plt.plot(future_x, future_y, color='red', linestyle='--',
         linewidth=2, label='Trend Line')

plt.axhline(FAILURE_THRESHOLD, color='black', linestyle=':',
            label='Failure Threshold')

plt.title("Wear Trend (Clean Data Only)")
plt.xlabel("Run Time (Hours)")
plt.ylabel("Vibration")
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()

# =======================================================
# LAYER 4 — REAL-TIME PREDICTION (WATCHDOG + ORACLE)
# =======================================================

class AnomalyPredictor:
    def __init__(self, watchdog, slope, failure_threshold):
        self.watchdog = watchdog
        self.slope = slope
        self.failure_threshold = failure_threshold
        self.prev_vibration = None

    def predict(self, payload):
        vib = payload["vibration"]
        t = payload["run_time"]

        # ---- Drift-aware delta ----
        if self.prev_vibration is None:
            delta = 0
        else:
            delta = vib - self.prev_vibration

        self.prev_vibration = vib

        # ---- ANOMALY DETECTION (feature-name safe) ----
        delta_df = pd.DataFrame([[delta]], columns=["vibration_delta"])
        anomaly = self.watchdog.predict(delta_df)[0]

        # ---- RUL (Current-State Anchored — NO CLONE ASSUMPTION) ----
        time_to_failure = (self.failure_threshold - vib) / self.slope
        time_to_failure = max(0, time_to_failure)  # safety clamp

        predicted_fail_time = t + time_to_failure
        remaining_life = time_to_failure

        return {
            "run_time": t,
            "vibration": vib,
            "vibration_delta": delta,
            "anomaly": anomaly,
            "predicted_failure_hour": round(predicted_fail_time, 1),
            "remaining_life_hours": round(remaining_life, 1)
        }

# =======================================================
# LIVE STREAMING LOOP (REAL SYSTEM BEHAVIOR)
# =======================================================

predictor = AnomalyPredictor(
    watchdog=watchdog,
    slope=slope,
    failure_threshold=FAILURE_THRESHOLD
)

machine = MachineDataSource()
logger = MachineLogger(machine)

print("\n--- REAL-TIME MONITORING + RUL START ---\n")

for _ in range(50):
    record = logger.collect()
    decision = predictor.predict(record)

    print(decision)

    if decision["anomaly"] == -1:
        print("🚨 FAULT DETECTED!")

    if decision["remaining_life_hours"] < 50:
        print("⚠️ WARNING: LOW REMAINING LIFE")
