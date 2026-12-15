import random
import numpy as np
from collections import deque


class ReplayMemory:

    def __init__(self, capacity=50000):
        self.capacity = capacity
        self.memory = deque(maxlen=capacity)

    def add(self, state, action, reward, next_state, done):

        transition = (
            np.array(state, dtype=np.float32).copy(),
            action,
            reward,
            np.array(next_state, dtype=np.float32).copy(),
            done
        )

        self.memory.append(transition)

    def sample(self, batch_size):

        return random.sample(
            list(self.memory),
            batch_size
        )

    def size(self):

        return len(self.memory)

    def clear(self):

        self.memory.clear()

    # Save replay memory
    def save(self, filename):

        states = []
        actions = []
        rewards = []
        next_states = []
        dones = []

        for transition in self.memory:

            state, action, reward, next_state, done = transition

            states.append(state)
            actions.append(action)
            rewards.append(reward)
            next_states.append(next_state)
            dones.append(done)

        np.savez_compressed(
            filename,
            states=np.array(states, dtype=np.float32),
            actions=np.array(actions, dtype=np.int32),
            rewards=np.array(rewards, dtype=np.float32),
            next_states=np.array(next_states, dtype=np.float32),
            dones=np.array(dones, dtype=np.bool_)
        )

        print("Replay memory saved:", self.size())

    # Load replay memory
    def load(self, filename):

        with np.load(filename, allow_pickle=False) as data:

            self.clear()

            states = data["states"]
            actions = data["actions"]
            rewards = data["rewards"]
            next_states = data["next_states"]
            dones = data["dones"]

            for i in range(len(actions)):

                self.add(
                    states[i],
                    int(actions[i]),
                    float(rewards[i]),
                    next_states[i],
                    bool(dones[i])
                )

        print("Replay memory loaded:", self.size())