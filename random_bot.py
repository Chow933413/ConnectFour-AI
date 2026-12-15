import random


def get_valid_columns(board):
    """Return the numbers (0-6) of the columns that are not full.

    A column is full when its top cell (row 0) is already taken.
    """
    valid = []
    for col in range(len(board[0])):
        if board[0][col] == 0:
            valid.append(col)
    return valid


def get_random_bot_move(board, player=None):
    """Choose a random available column and return its number (0-6).

    `player` is accepted but ignored, so every bot in the project can be called
    the same way: bot(board, player). Returns None if the board is full.
    """
    valid = get_valid_columns(board)
    if not valid:
        return None
    return random.choice(valid)