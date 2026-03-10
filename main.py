import network
import urequests
import time
import math
from machine import Pin, I2C, PWM
from mpu6050 import MPU6050

# --- CONFIGURATION ---
SSID = "wifiname"
PASSWORD = "password"
SERVER_URL = "http://laptopIP:8000/sensor"
MOTOR_ID = "MOTOR_01"

# --- MOTOR SETUP ---
motor_pwm = PWM(Pin(26))
motor_pwm.freq(20000)
motor_dir = Pin(27, Pin.OUT)
motor_dir.value(0)
motor_pwm.duty(0) # Start with motor OFF for safety

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(SSID, PASSWORD)
    print("Connecting to WiFi...", end="")
    while not wlan.isconnected():
        print(".", end="")
        time.sleep(1)
    print("\n✅ WiFi Connected! IP:", wlan.ifconfig()[0])

def setup_sensor():
    print("🔍 Searching for MPU6050 Sensor...")
    while True:
        try:
            bus = I2C(0, scl=Pin(21), sda=Pin(22), freq=400000)
            device = MPU6050(bus)
            device.get_accel()
            print("✅ Sensor Found!")
            return bus, device
        except:
            print("❌ Sensor Error. Check Wires...")
            time.sleep(2)

# --- STARTUP ---
connect_wifi()
i2c, mpu = setup_sensor()

start_time = time.time()
samples = []

print("🚀 System Guard Active: Motor only runs if Backend is Online.")

while True:
    try:
        # 1. Collect Vibration Data
        ax, ay, az = mpu.get_accel()
        mag = math.sqrt(ax**2 + ay**2 + az**2) / 16384
        samples.append(mag)

        # 2. Every 10 samples, try to communicate with Laptop
        if len(samples) >= 10:
            avg_vib = sum(samples) / 10
            current_run_time = int(time.time() - start_time)
            
            payload = {
                "motor_id": MOTOR_ID,
                "run_time": current_run_time,
                "vibration": avg_vib
            }

            try:
                # Send data with a short timeout
                res = urequests.post(SERVER_URL, json=payload, timeout=0.8)
                
                if res.status_code == 200:
                    # ✅ SUCCESS: Laptop is listening, turn motor ON
                    motor_pwm.duty(1023)
                    print("📡 Connection OK | Motor: RUNNING | Vib: {:.3f}".format(avg_vib))
                else:
                    # ⚠️ SERVER BUSY: Turn motor OFF
                    motor_pwm.duty(0)
                    print("⚠️ Server Error | Motor: STOPPED")
                
                res.close()

            except:
                # 🛑 CONNECTION FAILED (Server is closed or WiFi dropped)
                motor_pwm.duty(0)
                print("🛑 SERVER OFFLINE | Motor: EMERGENCY STOP")

            samples = []

    except OSError:
        # If I2C crashes due to motor noise, reset it
        motor_pwm.duty(0)
        i2c, mpu = setup_sensor()

    time.sleep_ms(20)