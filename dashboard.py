import streamlit as st
import json
from pathlib import Path
import pandas as pd
from src.ev_twin.battery import BatteryConfig
from src.ev_twin.controller import ControllerConfig
from src.ev_twin.experiment import run_experiment, summarize

st.set_page_config(page_title="EV Digital Twin", layout="wide")
st.title("EV Digital Twin & Battery Optimization")
st.caption("Software-in-the-Loop prototype · synthetic drive-cycle data")
duration = st.sidebar.slider("Duration (seconds)", 300, 7200, 1800, 300)
seed = st.sidebar.number_input("Random seed", min_value=0, value=42)
initial_soc = st.sidebar.slider("Initial SOC (%)", 20, 100, 92) / 100
base = json.loads(Path("config/battery.json").read_text())
base["initial_soc"] = initial_soc
battery_cfg = BatteryConfig.from_dict(base)
controller_cfg = ControllerConfig.from_dict(json.loads(Path("config/controller.json").read_text()))
predictor = None
if st.sidebar.checkbox("Use trained LSTM", value=False):
    try:
        from src.ev_twin.ml import Predictor
        predictor = Predictor(Path(__file__).parent / "artifacts/soc_lstm.pt")
    except (ImportError, FileNotFoundError):
        st.warning("Install ML requirements and train the model first.")
controlled = run_experiment(duration, 1, int(seed), battery_cfg, controller_cfg, True, predictor)
baseline = run_experiment(duration, 1, int(seed), battery_cfg, controller_cfg, False)
m = summarize(controlled)
a, b, c, d = st.columns(4)
a.metric("Final SOC", f"{m['final_soc_pct']:.1f}%")
b.metric("Peak temperature", f"{m['peak_temperature_c']:.1f} °C")
c.metric("Discharge energy", f"{m['discharge_energy_kwh']:.2f} kWh")
d.metric("Controller interventions", f"{m['control_interventions']}")
st.subheader("SOC and temperature")
st.line_chart(controlled.set_index("time_s")[["soc", "soc_estimate"]])
st.line_chart(controlled.set_index("time_s")[["temperature_c"]])
st.dataframe(controlled.driving_pattern.value_counts())
st.subheader("Power demand and controller response")
st.line_chart(controlled.set_index("time_s")[["requested_power_kw", "applied_power_kw"]])
st.subheader("Controlled vs unmanaged baseline")
comparison = pd.DataFrame({
    "Controlled": [m["net_energy_kwh"], m["unmet_requested_energy_kwh"], m["final_soc_pct"]],
    "Baseline": [summarize(baseline)["net_energy_kwh"], summarize(baseline)["unmet_requested_energy_kwh"], summarize(baseline)["final_soc_pct"]]
}, index=["Net energy (kWh)", "Unmet demand (kWh)", "Final SOC (%)"])
st.dataframe(comparison)
st.caption("Lower energy consumption may reflect derating. Review unmet demand before interpreting energy reduction.")
st.download_button("Download controlled telemetry CSV", controlled.to_csv(index=False), "ev_twin_telemetry.csv", "text/csv")
