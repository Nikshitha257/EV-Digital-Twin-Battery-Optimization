"""Supervisory power controller. This is not a safety-certified BMS."""
from dataclasses import dataclass

@dataclass
class ControllerConfig:
    low_soc_threshold: float = 0.25
    critical_soc_threshold: float = 0.12
    high_temp_threshold_c: float = 48.0
    moderate_power_limit_kw: float = 55.0
    critical_power_limit_kw: float = 30.0
    regen_limit_kw: float = 25.0

    @classmethod
    def from_dict(cls, values):
        return cls(**{k: v for k, v in values.items() if k in cls.__dataclass_fields__})

class PowerController:
    def __init__(self, config=None):
        self.config = config or ControllerConfig()

    def apply(self, requested_kw, soc, temperature_c):
        c = self.config
        power = float(requested_kw)
        state = "normal"
        if power < 0:
            return max(power, -c.regen_limit_kw), "regenerative_braking"
        if temperature_c >= c.high_temp_threshold_c:
            power = min(power, c.moderate_power_limit_kw)
            state = "thermal_derating"
        if soc <= c.low_soc_threshold:
            power = min(power, c.moderate_power_limit_kw)
            state = "low_soc_derating"
        if soc <= c.critical_soc_threshold:
            power = min(power, c.critical_power_limit_kw)
            state = "critical_soc_protection"
        return power, state
