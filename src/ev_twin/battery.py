"""Ohmic equivalent battery model for SIL experiments."""
from dataclasses import dataclass
import numpy as np

@dataclass
class BatteryConfig:
    capacity_ah: float = 60.0
    nominal_voltage_v: float = 360.0
    internal_resistance_ohm: float = 0.075
    initial_soc: float = 0.92
    initial_temperature_c: float = 25.0
    ambient_temperature_c: float = 25.0
    thermal_capacity_j_per_c: float = 18000.0
    cooling_w_per_c: float = 18.0
    max_discharge_power_kw: float = 90.0
    max_charge_power_kw: float = 35.0
    max_temperature_c: float = 55.0
    min_soc: float = 0.08

    def __post_init__(self):
        if self.capacity_ah <= 0 or self.nominal_voltage_v <= 0:
            raise ValueError("Capacity and nominal voltage must be positive")
        if self.internal_resistance_ohm <= 0 or self.thermal_capacity_j_per_c <= 0:
            raise ValueError("Resistance and thermal capacity must be positive")
        if not 0 <= self.initial_soc <= 1:
            raise ValueError("initial_soc must be in [0, 1]")

    @classmethod
    def from_dict(cls, values):
        return cls(**{k: v for k, v in values.items() if k in cls.__dataclass_fields__})

class Battery:
    """Battery state model. Positive current/power means discharge."""
    def __init__(self, config=None):
        self.config = config or BatteryConfig()
        self.soc = float(self.config.initial_soc)
        self.temperature_c = float(self.config.initial_temperature_c)
        self.current_a = 0.0
        self.voltage_v = self.ocv()
        self.cumulative_discharge_wh = 0.0
        self.cumulative_charge_wh = 0.0

    def ocv(self, soc=None):
        """Illustrative monotonic OCV curve; replace with cell-specific data."""
        s = float(np.clip(self.soc if soc is None else soc, 0.0, 1.0))
        # Smooth, mildly nonlinear curve normalized around nominal voltage.
        normalized = 0.90 + 0.10 * s + 0.012 * np.sin(np.pi * s)
        return self.config.nominal_voltage_v * normalized

    def _current_from_power(self, power_kw):
        """Solve P = (OCV - I*R)*I using the physically low-current root."""
        p_w = float(power_kw) * 1000.0
        if abs(p_w) < 1e-12:
            return 0.0
        ocv = self.ocv()
        r = self.config.internal_resistance_ohm
        discriminant = ocv * ocv - 4.0 * r * p_w
        if discriminant < 0:
            # Requested power exceeds this model's maximum deliverable power.
            p_w = (ocv * ocv) / (4.0 * r) * (1.0 - 1e-9)
            discriminant = ocv * ocv - 4.0 * r * p_w
        return (ocv - np.sqrt(discriminant)) / (2.0 * r)

    def step(self, requested_power_kw, dt_s):
        if not np.isfinite(dt_s) or not np.isfinite(requested_power_kw) or dt_s <= 0:
            raise ValueError("dt_s must be > 0")
        c = self.config
        power_kw = float(np.clip(requested_power_kw,
                                 -c.max_charge_power_kw,
                                 c.max_discharge_power_kw))
        # Prevent further discharge at configured lower SOC and charging at full SOC.
        if self.soc <= c.min_soc and power_kw > 0:
            power_kw = 0.0
        if self.soc >= 1.0 and power_kw < 0:
            power_kw = 0.0

        current = self._current_from_power(power_kw)
        # Respect remaining SOC and capacity boundaries without integrating past them.
        if current > 0:
            max_current = max(0.0, (self.soc - c.min_soc) * c.capacity_ah * 3600 / dt_s)
            current = min(current, max_current)
        elif current < 0:
            max_charge_current = max(0.0, (1.0 - self.soc) * c.capacity_ah * 3600 / dt_s)
            current = max(current, -max_charge_current)

        terminal_v = max(1.0, self.ocv() - current * c.internal_resistance_ohm)
        actual_power_w = terminal_v * current

        self.soc = float(np.clip(
            self.soc - current * dt_s / (c.capacity_ah * 3600.0), 0.0, 1.0
        ))
        heat_w = current * current * c.internal_resistance_ohm
        cooling_w = c.cooling_w_per_c * (self.temperature_c - c.ambient_temperature_c)
        self.temperature_c += (heat_w - cooling_w) * dt_s / c.thermal_capacity_j_per_c
        self.current_a = float(current)
        self.voltage_v = float(terminal_v)

        energy_wh = actual_power_w * dt_s / 3600.0
        if energy_wh >= 0:
            self.cumulative_discharge_wh += energy_wh
        else:
            self.cumulative_charge_wh += -energy_wh

        return {
            "soc": self.soc,
            "voltage_v": self.voltage_v,
            "current_a": self.current_a,
            "temperature_c": self.temperature_c,
            "battery_power_kw": actual_power_w / 1000.0,
            "resistive_loss_kw": heat_w / 1000.0
        }
