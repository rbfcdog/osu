import torch.nn as nn
import torch 

class Actor(nn.Module):
    def __init__(self, state_dim, action_dim, max_action):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim, 256),
            nn.ReLU(),
            nn.Linear(256, 256),
            nn.ReLU(),
            nn.Linear(256, action_dim)
        )
        self.max_action = max_action

    def forward(self, state):
        out = self.net(state)
        dx_dy = torch.tanh(out[:, :2]) * self.max_action  
        click = torch.sigmoid(out[:, 2:])                 
        return torch.cat([dx_dy, click], dim=-1)
