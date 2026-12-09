"""Run paired baseline and controlled experiments on the same drive cycle."""
import numpy as np
import pandas as pd
from .battery import BatteryConfig
from .twin import EVDigitalTwin
from .telemetry import LowPass, driving_pattern
from .controller import PowerController, ControllerConfig
from .drive_cycle import make_drive_cycle

def run_experiment(duration_s=1800, dt_s=1.0, seed=42,
                   battery_config=None, controller_config=None, controlled=True, predictor=None):
    twin = EVDigitalTwin(battery_config or BatteryConfig())
    battery = twin.battery
    filt = LowPass()
    history = []
    previous = 0.0
    controller = PowerController(controller_config or ControllerConfig())
    times, requests = make_drive_cycle(duration_s, dt_s, seed)
    records = []
    for t, requested in zip(times, requests):
        accel = filt.update((requested-previous)/max(dt_s, 0.001), dt_s)
        previous = requested
        pattern = driving_pattern(accel)
        estimate = float(predictor.predict([history[-50:]])[0]) if predictor is not None and len(history)>=50 else battery.soc
        if controlled:
            applied, mode = controller.apply(requested, min(estimate, battery.soc), battery.temperature_c)
            if pattern == "aggressive" and battery.soc < .35 and applied > 20:
                applied, mode = 20.0, "adaptive_derating"
        else:
            applied, mode = requested, "baseline_unmanaged"
        state = twin.update(applied, dt_s)
        history.append([state[k] for k in ("voltage_v", "current_a", "temperature_c")])
        records.append({
            "requested_power_kw": requested, "soc_estimate": estimate, "driving_pattern": pattern, "filtered_demand_slope": accel,
            "applied_power_kw": applied, "control_mode": mode, **state
        })
    return pd.DataFrame(records)

def summarize(df, dt_s=1.0):
    discharge = float(df.battery_power_kw.clip(lower=0).sum() * dt_s / 3600)
    recovered = float((-df.battery_power_kw.clip(upper=0)).sum() * dt_s / 3600)
    requested_energy = float(df.requested_power_kw.clip(lower=0).sum() * dt_s / 3600)
    delivered_energy = float(df.battery_power_kw.clip(lower=0).sum() * dt_s / 3600)
    unmet = max(0.0, requested_energy - delivered_energy)
    return {
        "samples": int(len(df)),
        "initial_soc_pct": float(df.soc.iloc[0] * 100) if len(df) else None,
        "final_soc_pct": float(df.soc.iloc[-1] * 100) if len(df) else None,
        "peak_temperature_c": float(df.temperature_c.max()),
        "discharge_energy_kwh": discharge,
        "recovered_energy_kwh": recovered,
        "net_energy_kwh": discharge - recovered,
        "requested_traction_energy_kwh": requested_energy,
        "delivered_discharge_energy_kwh": delivered_energy,
        "unmet_requested_energy_kwh": unmet,
        "control_interventions": int((abs(df.applied_power_kw-df.requested_power_kw)>1e-8).sum()),
        "resistive_loss_kwh": float(df.resistive_loss_kw.sum()*dt_s/3600)
    }
