"""Train on independent synthetic trips; evaluate on unseen trip seeds."""
import argparse
import json
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import DataLoader, TensorDataset
from src.ev_twin.battery import BatteryConfig
from src.ev_twin.experiment import run_experiment
from src.ev_twin.estimator import make_windows, FEATURES
from src.ev_twin.ml import SOCModel

ROOT = Path(__file__).resolve().parent

def dataset(seeds, duration):
    xs, ys = [], []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        cfg = BatteryConfig(initial_soc=float(rng.uniform(.25,.99)), initial_temperature_c=float(rng.uniform(20,40)), internal_resistance_ohm=float(rng.uniform(.065,.085)))
        frame = run_experiment(duration, seed=seed, battery_config=cfg, controlled=False)
        frame[FEATURES] += rng.normal(0, [.35,.5,.15], (len(frame),3))
        x,y = make_windows(frame,50)
        xs.append(x[::3]); ys.append(y[::3])
    return torch.tensor(np.concatenate(xs)), torch.tensor(np.concatenate(ys))

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--duration',type=int,default=600)
    p.add_argument('--epochs',type=int,default=25)
    p.add_argument('--seed',type=int,default=42)
    args = p.parse_args()
    if args.duration <= 50 or args.epochs < 1:
        p.error('duration must exceed 50 and epochs must be positive')
    torch.manual_seed(args.seed); torch.set_num_threads(2)
    groups = [list(range(args.seed+i,args.seed+j)) for i,j in [(0,40),(40,50),(50,60)]]
    (x,y),(v,w),(t,u) = [dataset(g,args.duration) for g in groups]
    mean=x.mean((0,1)); std=x.std((0,1)).clamp_min(1e-6)
    x,v,t = [(a-mean)/std for a in (x,v,t)]
    model=SOCModel(); opt=torch.optim.Adam(model.parameters(),lr=.003)
    loader=DataLoader(TensorDataset(x,y),batch_size=128,shuffle=True)
    best=float('inf'); state=None
    for epoch in range(args.epochs):
        model.train()
        for a,b in loader:
            opt.zero_grad(); loss=(model(a)-b).square().mean(); loss.backward(); opt.step()
        model.eval()
        with torch.no_grad(): score=(model(v)-w).square().mean().item()
        if score < best:
            best=score; state={k:z.detach().clone() for k,z in model.state_dict().items()}
    model.load_state_dict(state); model.eval()
    with torch.no_grad(): pred=model(t)
    err=(pred-u).numpy(); metrics={'mae_percentage_points':float(abs(err).mean()*100),'rmse_percentage_points':float(np.sqrt((err**2).mean())*100),'within_5_percentage_points_pct':float((abs(err)<=.05).mean()*100),'test_samples':len(u),'window_timesteps':50,'trip_seeds':groups,'source':'synthetic independent trips'}
    out=ROOT/'artifacts'; out.mkdir(exist_ok=True)
    torch.save({'state':state,'mean':mean,'std':std},out/'soc_lstm.pt')
    (out/'lstm_metrics.json').write_text(json.dumps(metrics,indent=2))
    print(json.dumps(metrics,indent=2))

if __name__=='__main__': main()
