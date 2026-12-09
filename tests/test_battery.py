import pytest
from src.ev_twin.battery import Battery, BatteryConfig

def test_discharge_reduces_soc():
    b = Battery()
    before = b.soc
    state = b.step(20, 10)
    assert b.soc < before
    assert state["current_a"] > 0

def test_regen_increases_soc():
    b = Battery()
    before = b.soc
    state = b.step(-10, 10)
    assert b.soc > before
    assert state["current_a"] < 0

def test_soc_respects_lower_bound():
    cfg = BatteryConfig(initial_soc=.081, min_soc=.08)
    b = Battery(cfg)
    for _ in range(100):
        b.step(90, 60)
    assert b.soc >= cfg.min_soc

def test_invalid_timestep_rejected():
    with pytest.raises(ValueError):
        Battery().step(10, 0)

def test_invalid_config_rejected():
    with pytest.raises(ValueError):
        BatteryConfig(capacity_ah=0)
