"""CPU-friendly LSTM estimator; model inputs contain only noisy sensor readings."""
import numpy as np
import torch
from torch import nn

class SOCModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.lstm = nn.LSTM(3, 24, batch_first=True)
        self.head = nn.Sequential(nn.Linear(24,16), nn.ReLU(), nn.Linear(16,1), nn.Sigmoid())

    def forward(self, x):
        z, _ = self.lstm(x)
        return self.head(z[:, -1]).squeeze(-1)

class Predictor:
    def __init__(self, path):
        torch.set_num_threads(2)
        bundle = torch.load(path, map_location='cpu', weights_only=True)
        self.model = SOCModel()
        self.model.load_state_dict(bundle['state'])
        self.model.eval()
        self.mean = bundle['mean']
        self.std = bundle['std']

    def predict(self, windows):
        with torch.inference_mode():
            x = torch.as_tensor(np.asarray(windows), dtype=torch.float32)
            return self.model((x-self.mean)/self.std).numpy()
