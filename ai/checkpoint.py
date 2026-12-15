import os
import json

from tensorflow import keras


MODEL_PATH = "models/model.keras"
TARGET_PATH = "models/target_model.keras"
MEMORY_PATH = "models/memory.npz"
STATE_PATH = "models/training_state.json"


def save_checkpoint(agent, episodes):

    os.makedirs("models", exist_ok=True)

    # Save neural networks
    agent.model.save(MODEL_PATH)
    agent.target_model.save(TARGET_PATH)

    # Save replay memory
    agent.memory.save(MEMORY_PATH)

    # Save training parameters
    training_state = {
        "episodes": episodes,
        "training_steps": agent.training_steps,
        "epsilon": agent.epsilon,
        "gamma": agent.gamma,
        "memory_size": agent.memory.size()
    }

    with open(STATE_PATH, "w") as file:

        json.dump(
            training_state,
            file,
            indent=4
        )

    print("\nCHECKPOINT SAVED")
    print("Episodes:", episodes)
    print("Training steps:", agent.training_steps)
    print("Memory size:", agent.memory.size())
    print("Epsilon:", round(agent.epsilon, 4))


def load_checkpoint(agent):

    episodes = 0

    if not os.path.exists(MODEL_PATH):

        print("No saved model found.")
        print("Starting new training.")

        return episodes

    # Load main neural network
    agent.model = keras.models.load_model(MODEL_PATH)

    print("Main model loaded.")

    # Load target network
    if os.path.exists(TARGET_PATH):

        agent.target_model = keras.models.load_model(
            TARGET_PATH,
            compile=False
        )

        print("Target model loaded.")

    else:

        agent.update_target()

        print("Target network synchronized.")

    # Load replay memory
    if os.path.exists(MEMORY_PATH):

        agent.memory.load(MEMORY_PATH)

    else:

        print("No saved replay memory found.")

    # Load training parameters
    if os.path.exists(STATE_PATH):

        with open(STATE_PATH, "r") as file:

            training_state = json.load(file)

        episodes = training_state["episodes"]

        agent.training_steps = training_state[
            "training_steps"
        ]

        agent.epsilon = training_state["epsilon"]
        agent.gamma = training_state["gamma"]

    else:

        # Migration from our first trained model
        episodes = 2000
        agent.training_steps = 21177
        agent.epsilon = 0.3

        print("V1 model detected.")

    print("\nCHECKPOINT LOADED")
    print("Previous episodes:", episodes)
    print("Training steps:", agent.training_steps)
    print("Memory size:", agent.memory.size())
    print("Epsilon:", agent.epsilon)

    return episodes