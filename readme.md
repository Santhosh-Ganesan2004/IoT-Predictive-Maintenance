# Hybrid AI Predictive Maintenance System

This project is a full-stack IoT solution for monitoring motor health using real-time vibration analysis.

It is a **hybrid system**, which means it can process data from:
- Real hardware (ESP32 + MPU6050)
- A digital simulation source

## Project Gallery

### Live Monitoring Graph

![Live Monitoring Graph](assets/live_graph.jpg)

### Secure Login Page

![Secure Login Page](assets/loginpage.jpg)

### Hardware Setup

![Hardware Setup](assets/hardware_setup.jpeg)

### ESP32 Running

![ESP32 Running](assets/esp32_running.jpg)

## Key Highlights

- **Fail-safe heartbeat**: The ESP32 continuously monitors backend connectivity. If the backend goes offline, the motor performs an emergency stop.
- **Predictive AI**: Uses Isolation Forest for anomaly detection and Linear Regression to estimate Remaining Useful Life (RUL).
- **Secure dashboard**: Includes a login-protected monitoring interface.

## Project Files

| File | Role | Description |
|---|---|---|
| `backend.py` | Backend API | FastAPI server that receives sensor data and serves AI predictions |
| `dashboard.py` | Frontend UI | Streamlit dashboard with login and live Plotly charts |
| `predictor.py` | ML logic | Detects anomalies and calculates RUL |
| `main.py` | Hardware firmware | MicroPython code running on ESP32 |
| `machinedatasource.py` | Simulation | Generates virtual motor data for testing |

## How To Run

### 1. Start the Backend

```bash
python backend.py
```

### 2. Choose a Data Source

- **Real hardware**: Connect the ESP32; it will join Wi-Fi and start sending vibration data.
- **Simulation**: Run the virtual data generator in a new terminal:

```bash
python machinedatasource.py
```

### 3. Start the Dashboard

```bash
streamlit run dashboard.py
```

### 4. Login Credentials

- Username: `admin`
- Password: `iot123`

## Hardware Specifications

- Microcontroller: ESP32
- Sensor: MPU6050 (accelerometer)
- Actuator: DC motor + motor driver
- Wiring:
	- SCL: Pin 21
	- SDA: Pin 22
	- Motor PWM: Pin 26

## Why This Is a Hybrid System

This project demonstrates a **digital twin** workflow.

Using `machinedatasource.py`, you can simulate extreme failure conditions that would be unsafe to test on a real motor. The `backend.py` pipeline treats virtual and physical data the same way, which helps validate model behavior across both environments.