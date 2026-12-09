# MATLAB / Simulink integration

Run from the repository root in MATLAB:

```matlab
addpath('matlab');
run_ev_sil
create_ev_sil_model
```

`run_ev_sil.m` runs a MATLAB reference implementation of the same simplified
battery equations and writes `outputs/matlab_reference.csv`.

`create_ev_sil_model.m` builds a simple Simulink harness using a From Workspace
drive-cycle input, a MATLAB Function battery plant, and Scope/To Workspace
outputs. This provides a repeatable SIL architecture for the battery dynamics.

The supplied harness uses base Simulink. The Python code remains the primary
reference implementation. For a real Simscape Electrical/Simscape Battery
implementation, map the battery parameters to a cell/module equivalent-circuit
block available in the installed MATLAB release and validate its parameter
set against manufacturer data. Toolbox block libraries and APIs vary by
release; no prebuilt proprietary Simscape model is claimed here.

The optional `EquivalentBattery.ssc` is a Simscape Language component reference.
Compile it with `ssc_build` in a MATLAB release with Simscape installed, then
test it independently before using it in a system model.
