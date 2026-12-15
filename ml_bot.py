import numpy as np

from pathlib import Path
from tensorflow import keras


MODEL_PATH = (
    Path(__file__).resolve().parent
    / "models"
    / "model.keras"
)

model = None


# Load trained neural network
def load_ml_model():

    global model

    if model is None:

        if not MODEL_PATH.exists():

            raise FileNotFoundError(
                "Trained ML model not found: "
                + str(MODEL_PATH)
            )

        model = keras.models.load_model(
            str(MODEL_PATH),
            compile=False
        )

        print("ML model loaded successfully.")

    return model


# Convert board into neural network input
def encode_board(board, player=2):

    board = np.array(
        board,
        dtype=np.float32
    )

    encoded = np.zeros(
        (6, 7),
        dtype=np.float32
    )

    opponent = 1 if player == 2 else 2

    encoded[board == player] = 1
    encoded[board == opponent] = -1

    return encoded


# Find available columns
def get_valid_actions(board):

    valid_actions = []

    for col in range(7):

        if board[0][col] == 0:

            valid_actions.append(col)

    return valid_actions


# Select a move using trained neural network
def get_ml_bot_move(board, player=2):

    valid_actions = get_valid_actions(board)

    if not valid_actions:

        return None

    neural_network = load_ml_model()

    state = encode_board(board, player)

    state = np.expand_dims(
        state,
        axis=0
    )

    q_values = neural_network(
        state,
        training=False
    ).numpy()[0]

    best_action = max(
        valid_actions,
        key=lambda col: q_values[col]
    )

    return int(best_action)