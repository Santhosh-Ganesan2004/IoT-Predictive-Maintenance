from fastapi import FastAPI
import threading
from pydantic import BaseModel
from predictor import Predictor 
import uvicorn

class SensorPayload(BaseModel):
    motor_id: str
    run_time: int
    vibration: float

app = FastAPI()
predictor = Predictor()

# State initialized to True for total automation
machine_state = {
    "motor_id": "WAITING",
    "run_time": 0,
    "vibration": 0,
    "remaining_life_hours": 0,
    "predicted_failure_hour": 0,
    "health": "STARTING",
    "anomaly": 1
}
lock = threading.Lock()

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/sensor")
def receive_sensor(data: SensorPayload):
    global machine_state
    
    # Process ML immediately
    prediction = predictor.predict(data.run_time, data.vibration)

    with lock:
        machine_state.update({
            "motor_id": data.motor_id,
            "run_time": data.run_time,
            "vibration": data.vibration,
            "anomaly": prediction["anomaly"],
            "remaining_life_hours": prediction["remaining_life_hours"],
            "predicted_failure_hour": prediction["predicted_failure_hour"],
            "health": "NORMAL" if prediction["anomaly"] == 1 else "WARNING"
        })
    return {"status": "ok"}

@app.get("/status")
def get_status():
    with lock:
        return machine_state

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)