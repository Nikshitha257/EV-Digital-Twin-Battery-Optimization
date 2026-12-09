import pytest
from src.ev_twin.telemetry import LowPass, parse_packet, driving_pattern
from src.ev_twin.experiment import run_experiment, summarize
from src.ev_twin.battery import BatteryConfig

def test_filter_causal():
    f=LowPass(); assert f.update(0)==0; assert 0<f.update(10)<10

def test_invalid_packet():
    with pytest.raises(ValueError): parse_packet('{"current_a":NaN}')

def test_packet_and_classification():
    row=parse_packet('{"current_a":1,"accel_x":2,"accel_y":0,"accel_z":9.8,"uptime_ms":1000}')
    assert driving_pattern(row['accel_x'])=='aggressive'

def test_derating_and_energy_accounting():
    cfg=BatteryConfig(initial_soc=.30)
    a=run_experiment(600,battery_config=cfg); b=run_experiment(600,battery_config=cfg,controlled=False)
    assert summarize(a)['control_interventions']>0
    assert summarize(b)['control_interventions']==0
    assert summarize(a)['unmet_requested_energy_kwh']>=0
