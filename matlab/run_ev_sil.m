% Reference MATLAB SIL simulation for the simplified Thevenin battery model.
clear; clc;
root = fileparts(fileparts(mfilename('fullpath')));
cfg = jsondecode(fileread(fullfile(root,'config','battery.json')));
duration = 1800; dt = 1; t = (0:dt:duration-dt)';
% Deterministic synthetic demand; same general profile as Python drive cycle.
rng(42);
demand = max(0, 12 + 8*sin(t/95) + 4.5*sin(t/23) + 1.0*randn(size(t)));
for c = 100:230:duration
    demand = demand + 16*exp(-0.5*((t-c)/17).^2);
end
demand = min(demand,68);
soc = zeros(size(t)); voltage = zeros(size(t)); current = zeros(size(t));
temp = zeros(size(t)); power = zeros(size(t));
soc(1) = cfg.initial_soc; temp(1) = cfg.initial_temperature_c;
for k = 1:numel(t)
    ocv = cfg.nominal_voltage_v*(0.90 + 0.10*soc(k) + 0.012*sin(pi*soc(k)));
    p = min(max(demand(k),-cfg.max_charge_power_kw),cfg.max_discharge_power_kw)*1000;
    disc = max(ocv^2 - 4*cfg.internal_resistance_ohm*p,0);
    I = (ocv - sqrt(disc))/(2*cfg.internal_resistance_ohm);
    V = max(1,ocv - I*cfg.internal_resistance_ohm);
    if k < numel(t)
        soc(k+1) = min(1,max(0,soc(k)-I*dt/(cfg.capacity_ah*3600)));
        q = I^2*cfg.internal_resistance_ohm - cfg.cooling_w_per_c*(temp(k)-cfg.ambient_temperature_c);
        temp(k+1) = temp(k) + q*dt/cfg.thermal_capacity_j_per_c;
    end
    current(k)=I; voltage(k)=V; power(k)=V*I/1000;
end
out = table(t,demand,power,soc,voltage,current,temp, ...
    'VariableNames',{'time_s','requested_power_kw','battery_power_kw','soc','voltage_v','current_a','temperature_c'});
outdir = fullfile(root,'outputs'); if ~exist(outdir,'dir'), mkdir(outdir); end
writetable(out,fullfile(outdir,'matlab_reference.csv'));
fprintf('MATLAB reference simulation saved to outputs/matlab_reference.csv\n');
