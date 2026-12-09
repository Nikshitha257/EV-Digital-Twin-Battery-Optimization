# Claim evidence

| Resume claim | Evidence | Status |
|---|---|---|
| EV SIL digital twin | src/ev_twin/experiment.py, twin.py, battery.py | Python executed |
| Python AI controller | ml.py, controller.py, stress experiment | LSTM-assisted supervisory rules executed; not learned control policy |
| 50-step LSTM | train_lstm.py, artifacts/ | Trained and evaluated on synthetic trips |
| 92% accuracy | artifacts/lstm_metrics.json | Original figure not established; actual synthetic metric reported |
| Low-pass filtering | telemetry.py | Tested in Python; Simscape loop resolution not established |
| ESP32, MPU6050, ACS712 | firmware/, mqtt_receiver.py | Source only; hardware and broker untested |
| Driving patterns | telemetry.py, experiment.py | Synthetic demand proxy and sensor classification code |
| Dynamic throttle derating | stress experiment | Power limiting demonstrated in simulation |
| 15% efficiency improvement | outputs/ | Not established; unmet demand reported |
| MATLAB/Simulink/Simscape | matlab/ | Integration assets unexecuted; no verified Python bridge |
