import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh

# --- 1. CONFIGURATION & SESSION STATE ---
# This MUST be the first Streamlit command
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "history" not in st.session_state:
    st.session_state["history"] = []

# Page Config
st.set_page_config(page_title="AI Maintenance Dashboard", layout="wide")

API_URL = "FILL IT WITH YOUR API URL"

# --- 2. LOGIN PAGE FUNCTION ---
def login_page():
    # FIXED: Changed unsafe_allow_dict to unsafe_allow_html
    st.markdown("<br><br>", unsafe_allow_html=True)
    cols = st.columns([1, 2, 1])
    with cols[1]:
        st.title("🔐 IoT Maintenance Login")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login", use_container_width=True)
            
            if submit:
                if username == "admin" and password == "iot123":
                    st.session_state["authenticated"] = True
                    st.success("Login Successful!")
                    st.rerun()
                else:
                    st.error("Invalid Username or Password")

# --- 3. ACCESS CONTROL ---
if not st.session_state["authenticated"]:
    login_page()
    st.stop()

# --- 4. DASHBOARD CONTENT (Only runs if authenticated) ---
# Refresh every 1 second
st_autorefresh(interval=1000, key="datarefresh")

st.title("🚀 Real-Time Motor Health Dashboard")
st.markdown("---")

# Sidebar for Control and Status
with st.sidebar:
    st.header("System Control")
    try:
        res = requests.get(f"{API_URL}/status", timeout=1).json()
        st.success("✅ System Online")
        st.info(f"Connected to: {res.get('motor_id', 'Unknown')}")
    except:
        st.error("❌ Backend Offline")
    
    st.markdown("<br>" * 5, unsafe_allow_html=True)
    if st.button("🚪 Log Out", use_container_width=True):
        st.session_state["authenticated"] = False
        st.session_state["history"] = [] # Clear history on logout
        st.rerun()

# Data Fetching Logic
data = None
try:
    response = requests.get(f"{API_URL}/status", timeout=1)
    if response.status_code == 200:
        data = response.json()
        # Only add to history if the ESP32 has actually started sending real data
        if data.get("motor_id") != "WAITING":
            st.session_state["history"].append({
                "run_time": data["run_time"],
                "vibration": data["vibration"]
            })
            # Keep last 50 points for smooth graphing
            if len(st.session_state["history"]) > 50:
                st.session_state["history"].pop(0)
except Exception as e:
    pass

# UI Display
if data and len(st.session_state["history"]) > 0:
    # Top Row Metrics
    m1, m2, m3 = st.columns(3)
    
    m1.metric("Live Vibration", f"{data['vibration']:.3f} G")
    m2.metric("Motor Health", data['health'])
    m3.metric("Est. Remaining Life", f"{data['remaining_life_hours']} Hours")

    # The Graph
    df = pd.DataFrame(st.session_state["history"])
    fig = go.Figure()

    # Vibration Line
    fig.add_trace(go.Scatter(
        x=df["run_time"], 
        y=df["vibration"], 
        mode='lines+markers', 
        name='Vibration',
        line=dict(color='#00ffcc', width=2),
        marker=dict(size=4)
    ))

    # Danger Threshold Line
    fig.add_hline(y=1.8, line_dash="dash", line_color="#ff4b4b", 
                  annotation_text="Critical Failure Threshold")
    
    fig.update_layout(
        template="plotly_dark",
        height=500,
        xaxis_title="Time (Seconds)",
        yaxis_title="Vibration Intensity (G)",
        yaxis=dict(autorange=True),
        margin=dict(l=20, r=20, t=40, b=20)
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("📡 **Waiting for ESP32...** Please ensure the device is powered on and `main.py` is running.")