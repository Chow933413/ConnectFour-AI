"""
Rules by order

    1. WIN        - if the next move gives me 4 in a row
    2. BLOCK      - if opponent wins next turn, to stop them.
    3. SAFE       - to avoid a move that lets the opponent win right after it.
    4. CENTRE     - prefer columns closest to the middle (they are part of the
                    most possible 4-in-a-rows).
    5. RANDOM     - if several columns are good, pick a random.
`
"""

import random

import connect_four as game          # the team's shared board logic
from random_bot import get_valid_columns


def _opponent(player):
    if player == 1:
        return 2
    else:
        return 1

def _after_move(board, col, player):
  
    copy_board=[]

    for row in board:
        copy_row=row[:]
        copy_board.append(copy_row)
    game.drop_piece(copy_board, col, player)
    return copy_board


def _wins(board, col, player):
    simulation= _after_move(board, col, player)
    result = game.check_win(simulation, player)

    if result:
        return True
    else:
        return False


def _gives_opponent_a_win(board, col, player):
    simul = _after_move(board, col, player)
    opp = _opponent(player)
    possibles = get_valid_columns(simul)

    for reply_col in possibles:
        opponent_win = _wins(simul, reply_col, opp)
        if opponent_win:
            return True
    return False


def get_rule_bot_move(board, player=2):
    valid_colm = get_valid_columns(board)

    if len(valid_colm) == 0:
        return None

    for col in valid_colm:
        if _wins(board, col, player):
            return col

    opp= _opponent(player)
    for col in valid_colm:
        if _wins(board, col, opp):
            return col

    safe_coln = []
    for col in valid_colm:
        opp_win = _gives_opponent_a_win(board, col, player)
        if not opp_win:
            safe_coln.append(col)

    if len(safe_coln) == 0:
        safe_coln = valid_colm

    centre = len(board[0]) // 2
    distances = []
    for col in safe_coln:
        dist = abs(col - centre)
        distances.append(dist)

    best_distance = min(distances)
    best_columns = []
    for col in safe_coln:
        if abs(col - centre) == best_distance:
            best_columns.append(col)

    choose = random.choice(best_columns)
    return choose