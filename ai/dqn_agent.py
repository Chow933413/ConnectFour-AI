import random
import numpy as np
import tensorflow as tf

from tensorflow import keras
from tensorflow.keras import layers
from ai.replay_memory import ReplayMemory


class DQNAgent:

    def __init__(self):

        self.rows = 6
        self.cols = 7

        self.learning_rate = 0.001
        self.gamma = 0.95

        self.epsilon = 1.0
        self.epsilon_min = 0.05
        self.epsilon_decay = 0.995

        self.batch_size = 64
        self.memory = ReplayMemory(50000)

        self.training_steps = 0
        self.target_update_interval = 200

        self.model = self.build_model()
        self.target_model = self.build_model()

        self.update_target()

    # Create neural network
    def build_model(self):

        model = keras.Sequential([
            keras.Input(shape=(6, 7)),
            layers.Flatten(),
            layers.Dense(128, activation="relu"),
            layers.Dense(7, activation="linear")
        ])

        model.compile(
            optimizer=keras.optimizers.Adam(
                learning_rate=self.learning_rate
            ),
            loss="mse"
        )

        return model

    # Convert board values for neural network
    def encode_board(self, board):

        state = np.array(board, dtype=np.float32)

        encoded = np.zeros((6, 7), dtype=np.float32)

        encoded[state == 2] = 1
        encoded[state == 1] = -1

        return encoded

    # Select a valid action
    def choose_action(
        self, board, valid_actions, training=True
    ):

        if len(valid_actions) == 0:
            return None

        if training and random.random() < self.epsilon:
            return random.choice(valid_actions)

        state = self.encode_board(board)

        state = np.expand_dims(state, axis=0)

        q_values = self.model(
            state, training=False
        ).numpy()[0]

        valid_scores = []

        for action in valid_actions:
            valid_scores.append(q_values[action])

        best_index = np.argmax(valid_scores)

        return int(valid_actions[best_index])

    # Store experience
    def remember(
        self, state, action, reward, next_state, done
    ):

        state = self.encode_board(state)
        next_state = self.encode_board(next_state)

        self.memory.add(
            state,
            action,
            reward,
            next_state,
            done
        )

    # Train neural network
    def train_step(self):

        if self.memory.size() < self.batch_size:
            return None

        batch = self.memory.sample(self.batch_size)

        states = np.array(
            [item[0] for item in batch],
            dtype=np.float32
        )

        next_states = np.array(
            [item[3] for item in batch],
            dtype=np.float32
        )

        targets = self.model(
            states, training=False
        ).numpy()

        future_values = self.target_model(
            next_states, training=False
        ).numpy()

        for i in range(self.batch_size):

            state, action, reward, next_state, done = batch[i]

            if done:

                targets[i][action] = reward

            else:

                valid_actions = []

                for col in range(self.cols):

                    if next_state[0][col] == 0:
                        valid_actions.append(col)

                if len(valid_actions) > 0:

                    best_future = max(
                        future_values[i][col]
                        for col in valid_actions
                    )

                    targets[i][action] = (
                        reward + self.gamma * best_future
                    )

                else:

                    targets[i][action] = reward

        loss = self.model.train_on_batch(
            states,
            targets
        )

        self.training_steps += 1

        if (
            self.training_steps %
            self.target_update_interval == 0
        ):
            self.update_target()

        return float(loss)

    # Update target network
    def update_target(self):

        self.target_model.set_weights(
            self.model.get_weights()
        )

    # Reduce exploration rate
    def decay_epsilon(self):

        self.epsilon = max(
            self.epsilon_min,
            self.epsilon * self.epsilon_decay
        )