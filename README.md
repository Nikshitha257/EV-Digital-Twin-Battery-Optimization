# EV Digital Twin and Battery Optimization System

Reproducible Python software-in-the-loop prototype for battery state estimation and supervisory power control. Synthetic data only; not a vehicle-certified BMS. This implementation was created in December 2026, not evidence of prior hackathon participation.

## Quick start (Python 3.11)

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python run_experiment.py
python -m pytest -q
```

For trained LSTM inference and dashboard:

```bash
pip install -r requirements-ml.txt -r requirements-dashboard.txt
python train_lstm.py --epochs 25
python run_experiment.py --duration 600 --initial-soc .30 --model --output outputs/stress
streamlit run dashboard.py
```

The model is bundled in `artifacts/soc_lstm.pt`. Training uses PyTorch instead of the earlier TensorFlow implementation; old Keras artifacts are not compatible. The 50-sample window predicts the next SOC from voltage, current and temperature. Forty independent synthetic trips are used for training, ten for validation, and ten for testing. Only training features determine normalization. Test samples overlap within trips, so they are not independent observations. Noise and battery parameters are illustrative, not measured. See `artifacts/lstm_metrics.json` for actual results.

## Architecture

Drive demand → causal filter and demand-slope classification → supervisory controller → battery digital twin → telemetry → LSTM estimate → next control step. The controller conservatively uses the smaller of estimated and simulated SOC; simulated SOC is available for protection. Before the first 50 samples it uses simulated SOC. The plant is an ohmic equivalent circuit with nonlinear OCV and lumped thermal dynamics, not a calibrated RC model. Positive power/current denotes discharge. Demand-slope classification is a synthetic proxy, not measured acceleration. Low-pass filtering is causal; it does not prove a Simscape algebraic loop was resolved.

## Results

`outputs/experiment_metrics.json` contains the normal scenario; `outputs/stress/` contains the low-SOC LSTM-controlled scenario. Both compare identical requested drive demand. The normal scenario has no energy saving; the stress scenario reduces energy slightly by curtailing requested power. Neither demonstrates a 15% efficiency gain. Resistive loss and unmet demand are reported separately. The initial SOC in reports is the first post-step sample.

## Dashboard deployment

Push the repository to GitHub, then select `dashboard.py` as the entry point on Streamlit Community Cloud. Use Python 3.11 and the dependencies in `requirements.txt` plus Streamlit and PyTorch (see `requirements-dashboard.txt` and `requirements-ml.txt`). For cloud deployment replace the root requirements file with the combined dependency list, without recursive references. No secrets required for simulation. Dashboard execution and deployment were not verified in the build environment.

## Optional integrations

`matlab/` contains a MATLAB reference simulation, a base Simulink model-generation script, and an experimental Simscape component. These are separate from the Python runtime, not a verified Python/Simscape closed-loop bridge. MATLAB and Simscape are not available in the build environment. See `matlab/README.md`.

`firmware/` contains ESP32 C++ firmware for ACS712 and MPU6050. Configure credentials locally, calibrate sensors and use only safe low-voltage bench circuits. Never connect an ESP32 or ACS712 directly to an EV traction battery. Firmware is uncompiled and unflashed here. On a trusted local MQTT broker, install `pip install -r requirements-mqtt.txt` and run `python mqtt_receiver.py --host localhost`. The receiver validates packets and logs filtered acceleration classification to JSONL. It does not send actuator commands or connect physical telemetry to the simulated plant. MQTT is plaintext and intended only for an isolated local network.

## Evidence and limitations

See `RESUME_CLAIM_MATRIX.md` and `BUILD_VALIDATION.json`. Do not claim real hardware integration, 92% measured SOC accuracy, 15% efficiency improvement, or prior event participation based on this repository. Synthetic test accuracy is defined explicitly as the fraction of predictions within five SOC percentage points.
