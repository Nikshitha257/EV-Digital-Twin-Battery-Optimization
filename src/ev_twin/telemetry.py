"""Validated sensor packets and causal low-pass filtering."""
import json
import math

class LowPass:
    def __init__(self, tau_s=3.0):
        if not math.isfinite(tau_s) or tau_s <= 0:
            raise ValueError('tau must be positive')
        self.tau = tau_s
        self.value = None

    def update(self, value, dt=1.0):
        if not math.isfinite(value) or not math.isfinite(dt) or dt <= 0:
            raise ValueError('invalid filter input')
        self.value = value if self.value is None else self.value + (1-math.exp(-dt/self.tau))*(value-self.value)
        return self.value

def parse_packet(payload):
    obj = json.loads(payload)
    if not isinstance(obj, dict):
        raise ValueError('expected object')
    keys = ('current_a','accel_x','accel_y','accel_z','uptime_ms')
    result = {}
    for key in keys:
        value = obj.get(key)
        if isinstance(value, bool) or not isinstance(value, (int,float)) or not math.isfinite(value):
            raise ValueError(f'invalid {key}')
        result[key] = float(value)
    if result['uptime_ms'] < 0:
        raise ValueError('negative uptime')
    return result

def driving_pattern(accel_x):
    if accel_x > 1.5:
        return 'aggressive'
    if accel_x < -0.8:
        return 'braking'
    return 'steady'
