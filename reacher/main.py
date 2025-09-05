import gymnasium as gym 
from reacher.td3 import TD3
import torch 
import os

# Switch to a simpler environment
env = gym.make("Pendulum-v1")

agent = TD3(state_dim=env.observation_space.shape[0], action_dim=env.action_space.shape[0])

timestep = 0
save_points = {
    int(0.25 * agent.max_timesteps): "checkpoints/model_25.pt",
    int(0.50 * agent.max_timesteps): "checkpoints/model_50.pt",
    int(0.75 * agent.max_timesteps): "checkpoints/model_75.pt"
}

os.makedirs("checkpoints", exist_ok=True)

while timestep < agent.max_timesteps:

    state, info = env.reset()
    done = False
    episode_reward = 0

    while not done:
        timestep += 1

        if timestep in save_points:
            path = save_points[timestep]
            agent.save_model_state(agent.actor, agent.critic, path)
            print(f"Checkpoint saved at timestep {timestep} → {path}")

        if timestep < agent.start_timestep:
            action = env.action_space.sample()
        else:
            action = agent.select_action(state)

        next_state, reward, terminated, truncated, info = env.step(action)
        episode_reward += reward
        done = terminated or truncated

        agent.replay_buffer.add(state, action, next_state, reward, done)
        agent.train()
        state = next_state 

        # env.render()

    print(f"{timestep}: Reward = {episode_reward}")
