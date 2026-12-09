"""Time-series feature construction and simple voltage baseline."""
import numpy as np
FEATURES = ["voltage_v", "current_a", "temperature_c"]

def make_windows(frame, window=50):
    if window < 1 or len(frame) <= window:
        raise ValueError("Need more rows than the positive window length")
    x = frame[FEATURES].to_numpy(dtype=np.float32)
    y = frame["soc"].to_numpy(dtype=np.float32)
    xs = np.stack([x[i-window:i] for i in range(window, len(frame))])
    ys = y[window:]
    return xs, ys

def voltage_baseline(voltage, nominal_voltage_v=360.0):
    """Approximate inverse OCV baseline; not a calibrated estimator."""
    normalized = np.asarray(voltage, dtype=float) / nominal_voltage_v
    return np.clip((normalized - 0.90) / 0.10, 0.0, 1.0)
