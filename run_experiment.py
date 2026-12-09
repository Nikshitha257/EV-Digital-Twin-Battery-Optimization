import argparse, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.ev_twin.battery import BatteryConfig
from src.ev_twin.controller import ControllerConfig
from src.ev_twin.experiment import run_experiment, summarize

def main():
    p = argparse.ArgumentParser(description="Run paired EV battery SIL experiment")
    p.add_argument("--duration", type=int, default=1800)
    p.add_argument("--dt", type=float, default=1.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--output", default="outputs")
    p.add_argument("--initial-soc", type=float)
    p.add_argument("--model", action="store_true")
    args = p.parse_args()
    root = Path(__file__).parent
    battery_cfg = BatteryConfig.from_dict(json.loads((root/"config/battery.json").read_text()))
    if args.initial_soc is not None:
        from dataclasses import replace
        battery_cfg = replace(battery_cfg, initial_soc=args.initial_soc)
    predictor = None
    if args.model:
        from src.ev_twin.ml import Predictor
        predictor = Predictor(root / "artifacts/soc_lstm.pt")
    control_cfg = ControllerConfig.from_dict(json.loads((root/"config/controller.json").read_text()))
    out = root / args.output
    out.mkdir(parents=True, exist_ok=True)

    controlled = run_experiment(args.duration, args.dt, args.seed, battery_cfg, control_cfg, True, predictor)
    baseline = run_experiment(args.duration, args.dt, args.seed, battery_cfg, control_cfg, False)
    controlled.to_csv(out/"telemetry_controlled.csv", index=False)
    baseline.to_csv(out/"telemetry_baseline.csv", index=False)
    metrics = {
        "controlled": summarize(controlled, args.dt),
        "baseline": summarize(baseline, args.dt),
        "comparison_note": "Compare delivered and unmet demand as well as energy; reduced energy may result from derating."
    }
    (out/"experiment_metrics.json").write_text(json.dumps(metrics, indent=2))

    fig, ax = plt.subplots(2, 1, figsize=(11, 8), sharex=True)
    ax[0].plot(controlled.time_s/60, controlled.soc*100, label="Controlled")
    ax[0].plot(baseline.time_s/60, baseline.soc*100, label="Unmanaged", alpha=.8)
    ax[0].set_ylabel("SOC (%)"); ax[0].legend(); ax[0].grid(True, alpha=.3)
    ax[1].plot(controlled.time_s/60, controlled.temperature_c, label="Controlled")
    ax[1].plot(baseline.time_s/60, baseline.temperature_c, label="Unmanaged", alpha=.8)
    ax[1].set_ylabel("Temperature (°C)"); ax[1].set_xlabel("Time (minutes)")
    ax[1].legend(); ax[1].grid(True, alpha=.3)
    fig.suptitle("EV Battery Digital Twin — SOC and Thermal Response")
    fig.tight_layout(); fig.savefig(out/"soc_and_temperature.png", dpi=160); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(controlled.time_s/60, controlled.requested_power_kw, label="Requested")
    ax.plot(controlled.time_s/60, controlled.applied_power_kw, label="Controller output", alpha=.85)
    ax.set_xlabel("Time (minutes)"); ax.set_ylabel("Power (kW)")
    ax.legend(); ax.grid(True, alpha=.3); fig.tight_layout()
    fig.savefig(out/"power_comparison.png", dpi=160); plt.close(fig)

    lines = [
        "EV DIGITAL TWIN — EXPERIMENT SUMMARY",
        f"Duration: {args.duration} seconds | dt: {args.dt} seconds | seed: {args.seed}",
        "",
        "CONTROLLED:", json.dumps(metrics["controlled"], indent=2),
        "",
        "UNMANAGED BASELINE:", json.dumps(metrics["baseline"], indent=2),
        "",
        metrics["comparison_note"],
        "Synthetic SIL data only; not measured vehicle or hardware performance."
    ]
    (out/"README_RESULTS.txt").write_text("\n".join(lines))
    print("\n".join(lines))
    print(f"\nOutput directory: {out.resolve()}")

if __name__ == "__main__":
    main()
