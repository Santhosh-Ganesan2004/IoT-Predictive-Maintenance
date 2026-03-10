import random as r

class MachineDataSource:
    def __init__(self):
        self.run_time = 0
        self.degradation =0
        self.base_vibration=1.0
        self.factor =1.5
        self.spike_prob =0.01
    
    def step(self):
        self.run_time+=1
        self._update_degradation()


    def _update_degradation(self):
        if(self.run_time>25 and self.run_time %5==0):
            self.degradation += 0.12

    def get_vibration(self):
        vibration= (self.base_vibration + (self.degradation * self.factor))
        vibration += r.uniform(-0.02, +0.02)
        if(r.random()< self.spike_prob):
            vibration += r.uniform(2.0,5.0)
        return vibration
    

    


