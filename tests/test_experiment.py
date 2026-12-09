from src.ev_twin.experiment import run_experiment, summarize
from src.ev_twin.estimator import make_windows

def test_experiment_generates_aligned_rows():
    df = run_experiment(duration_s=120, seed=7)
    assert len(df) == 120
    assert {"soc", "voltage_v", "current_a", "temperature_c", "control_mode"} <= set(df.columns)

def test_metrics_are_finite():
    df = run_experiment(duration_s=120)
    metrics = summarize(df)
    assert metrics["samples"] == 120
    assert metrics["discharge_energy_kwh"] >= 0

def test_window_shape():
    df = run_experiment(duration_s=100)
    x, y = make_windows(df, 50)
    assert x.shape == (50, 50, 3)
    assert y.shape == (50,)
