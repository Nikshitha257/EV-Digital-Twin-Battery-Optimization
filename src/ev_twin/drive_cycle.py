"""Repeatable synthetic traction and regenerative-braking demand."""
import numpy as np

def make_drive_cycle(duration_s=1800, dt_s=1.0, seed=42):
    if duration_s <= 0 or dt_s <= 0:
        raise ValueError("duration_s and dt_s must be positive")
    rng = np.random.default_rng(seed)
    t = np.arange(0.0, duration_s, dt_s)
    base = 12.0 + 8.0*np.sin(t/95.0) + 4.5*np.sin(t/23.0)
    bursts = np.zeros_like(t)
    for center in np.arange(100, duration_s, 230):
        bursts += 16.0*np.exp(-0.5*((t-center)/17.0)**2)
    traction = np.clip(base + bursts + rng.normal(0, 1.0, len(t)), 0, 68)
    regen = np.zeros_like(t)
    for center in np.arange(170, duration_s, 270):
        mask = np.abs(t-center) < 10
        regen[mask] = -np.clip(10 + rng.uniform(0, 7, mask.sum()), 0, 20)
    return t, traction + regen
