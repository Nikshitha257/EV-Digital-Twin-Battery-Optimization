"""Digital-twin facade and timestamped telemetry updates."""
from .battery import Battery, BatteryConfig

class EVDigitalTwin:
    def __init__(self, battery_config=None):
        self.battery = Battery(battery_config or BatteryConfig())
        self.elapsed_s = 0.0

    def update(self, applied_power_kw, dt_s=1.0):
        state = self.battery.step(applied_power_kw, dt_s)
        self.elapsed_s += dt_s
        return {"time_s": self.elapsed_s, **state}

    def snapshot(self):
        b = self.battery
        return {
            "time_s": self.elapsed_s, "soc": b.soc,
            "voltage_v": b.voltage_v, "current_a": b.current_a,
            "temperature_c": b.temperature_c
        }
