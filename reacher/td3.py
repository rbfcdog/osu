import torch.nn as nn 
import torch.optim as optim 
import torch.nn.functional as F
import torch 

import numpy as np

class ReplayBuffer(): 
    def __init__(self):
        self.ptr = 0
        self.max_size = 10000
        self.buffer = []

    def __len__(self): 
        return len(self.buffer)        

    def add(self, state, action, next_state, reward, done):
        if len(self.buffer) < self.max_size:
            self.buffer.append(None)
        self.buffer[self.ptr] = (state, action, next_state, reward, done)
        self.ptr = (self.ptr + 1) % self.max_size

    def sample(self, batch_size):
        batch = np.random.choice(len(self.buffer), batch_size, replace=False)
        states, actions, next_states, rewards, dones = [], [], [], [], []
        
        for idx in batch:
            state, action, next_state, reward, done = self.buffer[idx]
            states.append(state)
            actions.append(action)
            next_states.append(next_state)
            rewards.append(reward)
            dones.append(done)
        
        return (
            np.array(states), 
            np.array(actions), 
            np.array(next_states), 
            np.array(rewards),
            np.array(dones)
        )


class Actor(nn.Module):

    def __init__(self, state_dim, action_dim,):
        super().__init__()

        self.net = nn.Sequential(
            nn.Linear(state_dim, 300),
            nn.ReLU(),
            nn.Linear(300, 300),
            nn.ReLU(), 
            nn.Linear(300, action_dim),
            nn.Tanh()
        )

    def forward(self, state):
        actions = self.net(state)

        return actions 

class Critic(nn.Module):
    
    def __init__(self, state_dim, action_dim,):
        super().__init__()

        self.q1_net = nn.Sequential(
            nn.Linear(state_dim + action_dim, 300),
            nn.ReLU(),
            nn.Linear(300, 300),
            nn.ReLU(),
            nn.Linear(300, 1)
        )

        self.q2_net = nn.Sequential(
            nn.Linear(state_dim + action_dim, 300),
            nn.ReLU(),
            nn.Linear(300, 300),
            nn.ReLU(),
            nn.Linear(300, 1)
        )
    
    def forward(self, state, action):
        sa = torch.cat([state, action], dim=1)
        q1 = self.q1_net(sa)
        q2 = self.q2_net(sa)
        return q1, q2

class TD3:
    
    def __init__(self, state_dim, action_dim):

        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        self.actor = Actor(state_dim, action_dim).to(self.device)
        self.actor_target = Actor(state_dim, action_dim).to(self.device)
        self.actor_target.load_state_dict(self.actor.state_dict())

        self.critic = Critic(state_dim, action_dim).to(self.device)
        self.critic_target = Critic(state_dim, action_dim).to(self.device)
        self.critic_target.load_state_dict(self.critic.state_dict())

        self.actor_optimizer = optim.Adam(self.actor.parameters(), lr=1e-3)
        self.critic_optimizer = optim.Adam(self.critic.parameters(), lr=1e-3)

        self.replay_buffer = ReplayBuffer()

        self.total_it = 0

        self.gamma = 0.99

        self.max_timesteps = 80000
        self.start_timestep = 20000
        self.batch_size = 64

        self.policy_noise = 0.3
        self.noise_clip = 0.5
        self.max_action = 1.0

        self.tau = 0.005


    def select_action(self, state, exploration_noise=True):
        state = torch.tensor(state).float().unsqueeze(0).to(self.device)
        action = self.actor(state).cpu().data.numpy().flatten()

        if exploration_noise:
            action += np.random.normal(0, self.policy_noise, size=action.shape)
            action = np.clip(action, -self.max_action, self.max_action)

        return action    

    def train(self):
        self.total_it += 1

        if len(self.replay_buffer) < self.batch_size:
            return
         
        state, action, next_state, reward, done = self.replay_buffer.sample(self.batch_size)

        state = torch.tensor(state, dtype=torch.float32).to(self.device)
        next_state = torch.tensor(next_state, dtype=torch.float32).to(self.device)
        action = torch.tensor(action, dtype=torch.float32).to(self.device)
        reward = torch.tensor(reward, dtype=torch.float32).unsqueeze(1).to(self.device)
        done = torch.tensor(done, dtype=torch.float32).unsqueeze(1).to(self.device)

        noise = (torch.randn_like(action) * self.policy_noise).clamp(-self.noise_clip, self.noise_clip)
        target_action = self.actor_target(next_state)
        target_action = (target_action + noise).clamp(-self.max_action, self.max_action)

        target_q1, target_q2 = self.critic_target(next_state, target_action)
        target_q = torch.min(target_q1, target_q2) # overestimate 
        target_q = reward + (1 - done) * self.gamma * target_q.detach() # nao atualiza gradientes na hora de backpropag na critic loss, eh atualizada com polyak

        current_q1, current_q2 = self.critic(state, action)
        critic_loss = F.mse_loss(current_q1, target_q) + F.mse_loss(current_q2, target_q) # internamente tira a media das batches (scalar)

        self.critic_optimizer.zero_grad()
        critic_loss.backward()
        self.critic_optimizer.step()

        if self.total_it % 2 == 0:
            actor_loss = -self.critic(state, self.actor(state))[0].mean() # media dos q1 das batches

            self.actor_optimizer.zero_grad()
            actor_loss.backward()
            self.actor_optimizer.step()

            for param, target_param in zip(self.actor.parameters(), self.actor_target.parameters()):
                target_param.data.copy_(self.tau * param.data + (1 - self.tau) * target_param.data)

            for param, target_param in zip(self.critic.parameters(), self.critic_target.parameters()):
                target_param.data.copy_(self.tau * param.data + (1 - self.tau) * target_param.data)


    def flatten_all_params(self, actor, critic):
        actor_params = [p.detach().clone().flatten() for p in actor.parameters()]
        critic_params = [p.detach().clone().flatten() for p in critic.parameters()]
        return torch.cat(actor_params + critic_params)
    
    def save_model_state(self, actor, critic, path):
        torch.save({
            'actor': actor.state_dict(),
            'critic': critic.state_dict(),
        }, path)

    
# pos treino, sem barulho e usando rede nao target



