EV DIGITAL TWIN — EXPERIMENT SUMMARY
Duration: 600 seconds | dt: 1.0 seconds | seed: 42

CONTROLLED:
{
  "samples": 600,
  "initial_soc_pct": 29.983022740133315,
  "final_soc_pct": 17.780708945325998,
  "peak_temperature_c": 29.69785634743699,
  "discharge_energy_kwh": 2.470647779450778,
  "recovered_energy_kwh": 0.043940985312519235,
  "net_energy_kwh": 2.426706794138259,
  "requested_traction_energy_kwh": 2.4757468324517586,
  "delivered_discharge_energy_kwh": 2.470647779450778,
  "unmet_requested_energy_kwh": 0.005099053000980458,
  "control_interventions": 4,
  "resistive_loss_kwh": 0.03329505570652651
}

UNMANAGED BASELINE:
{
  "samples": 600,
  "initial_soc_pct": 29.983022740133315,
  "final_soc_pct": 17.754364072516868,
  "peak_temperature_c": 29.718951707069976,
  "discharge_energy_kwh": 2.4757468324517586,
  "recovered_energy_kwh": 0.043940985312519144,
  "net_energy_kwh": 2.4318058471392394,
  "requested_traction_energy_kwh": 2.4757468324517586,
  "delivered_discharge_energy_kwh": 2.4757468324517586,
  "unmet_requested_energy_kwh": 0.0,
  "control_interventions": 0,
  "resistive_loss_kwh": 0.033454948553902096
}

Compare delivered and unmet demand as well as energy; reduced energy may result from derating.
Synthetic SIL data only; not measured vehicle or hardware performance.