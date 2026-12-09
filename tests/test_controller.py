from src.ev_twin.controller import PowerController

def test_low_soc_derating():
    power, mode = PowerController().apply(70, .20, 25)
    assert power == 55
    assert mode == "low_soc_derating"

def test_critical_soc_protection():
    power, mode = PowerController().apply(70, .10, 25)
    assert power == 30
    assert mode == "critical_soc_protection"

def test_temperature_derating():
    power, mode = PowerController().apply(70, .8, 50)
    assert power == 55
    assert mode == "thermal_derating"

def test_regen_limit():
    power, mode = PowerController().apply(-50, .8, 25)
    assert power == -25
    assert mode == "regenerative_braking"
