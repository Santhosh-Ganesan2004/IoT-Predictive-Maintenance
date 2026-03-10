from datetime import datetime, timedelta
import csv
import json
from MachineDataSource import MachineDataSource
class MachineLogger:
    def __init__(self,machine,machine_id ="MOTOR_01"):
        self.start_time = datetime(2026, 2, 10, 0, 0, 0)
        self.machine = machine
        self.machine_id = machine_id
    def collect(self):
        self.machine.step()
        sim_time = self.start_time + timedelta(hours=self.machine.run_time)
        
        payload={"timestamp" : sim_time.isoformat(),
                "machine_id": self.machine_id,
                "run_time": self.machine.run_time,
                "degradation": self.machine.degradation,
                "vibration" : self.machine.get_vibration()
                }
        return payload
    
machine = MachineDataSource()
logger= MachineLogger(machine)
records =[]

with open('machine_data.csv','w', newline ='') as csvfile:
    writer=csv.writer(csvfile)
    writer.writerow([
        "timestamp", "machine_id", "run_time", "degradation", "vibration"
    ])



    for i in range(1000):
        record=logger.collect()
        writer.writerow([
            record["timestamp"],
            record["machine_id"],
            record["run_time"],
            record["degradation"],
            record["vibration"]
        ])
        records.append(record)

with open('machine_data.json', 'w') as f:
    json.dump(records,f,indent=2)

print("Written in csv")



