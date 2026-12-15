import numpy as np

from ai.dqn_agent import DQNAgent
from ai.checkpoint import load_checkpoint
from ai.checkpoint import save_checkpoint


agent = DQNAgent()

episodes = load_checkpoint(agent)

board = np.zeros((1, 6, 7), dtype=np.float32)

before = agent.model(
    board,
    training=False
).numpy()

save_checkpoint(agent, episodes)

new_agent = DQNAgent()

loaded_episodes = load_checkpoint(new_agent)

after = new_agent.model(
    board,
    training=False
).numpy()

assert np.allclose(before, after)
assert episodes == loaded_episodes

assert agent.training_steps == new_agent.training_steps
assert agent.memory.size() == new_agent.memory.size()

assert agent.epsilon == new_agent.epsilon

print("\nCHECKPOINT TEST PASSED")