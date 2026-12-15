"""
   Unit test : to check everything works by rules
   Tournament : bots will play against each other

"""

import random

import connect_four as game
from environment import AI, OPPONENT, ConnectFourEnv
from random_bot import get_random_bot_move, get_valid_columns
from rule_bot import get_rule_bot_move


def board_from_moves(moves):
    """Build a board from a list of (column, player) moves."""
    board = game.create_board()
    for col, player in moves:
        game.drop_piece(board, col, player)
    return board


# Part 1: unit tests
#Cannot choose full column
def test_random_bot_skips_full_columns():
    board = game.create_board()
    for i in range(6):                       # fill column 3 completely
        game.drop_piece(board, 3, 1 + i % 2)
    assert 3 not in get_valid_columns(board)
    for _ in range(200): #random_bot tries 200 times 
        assert get_random_bot_move(board) != 3

# To expect NONE when the whole board is full
def test_random_bot_on_full_board_returns_none():
    board = [[1, 2, 1, 2, 1, 2, 1] for _ in range(6)]
    assert get_random_bot_move(board) is None

# To check if the rule_bot chooses winning collumn
def test_rule_bot_takes_the_win():
    board = board_from_moves([(0, 2), (1, 2), (2, 2)])    # We gave 3 in a row to rule_bot
    assert get_rule_bot_move(board, player=2) == 3

# if the rule_bot blocks the opponent
def test_rule_bot_blocks_opponent():
    board = board_from_moves([(0, 1), (1, 1), (2, 1)])    # opponent has 3 in a row
    assert get_rule_bot_move(board, player=2) == 3

#It's obvious by the name of the function
def test_rule_bot_prefers_winning_over_blocking():
    board = board_from_moves([
        (0, 2), (1, 2), (2, 2),   # player 2 wins by playing col 3 (bottom row)
        (6, 1), (6, 1), (6, 1),   # player 1 has 3 vertical in col 6 (block is col 6)
    ])
    assert get_rule_bot_move(board, player=2) == 3

#What move does the rule bot prefere when it's safe
def test_rule_bot_opens_in_the_centre():
    assert get_rule_bot_move(game.create_board(), player=2) == 3


def test_rule_bot_does_not_change_the_board():
    board = board_from_moves([(3, 1), (3, 2)])
    before = [row[:] for row in board]
    get_rule_bot_move(board, player=2)
    assert board == before

#First tests the board after opponent's movee then the number of valid actions after reset and finally the board when AI moves first
def test_env_reset_and_valid_actions():
    env = ConnectFourEnv(get_random_bot_move)
    board = env.reset()
    assert sum(cell != 0 for row in board for cell in row) == 1   # opp. moved
    assert env.get_valid_actions() == list(range(7))
    env.reset(ai_first=True)
    assert sum(cell != 0 for row in env.get_board() for cell in row) == 0

#every time we call the function get_board we just get the copy of the original board
def test_env_get_board_is_a_copy():
    env = ConnectFourEnv(get_random_bot_move)
    env.reset()
    env.get_board()[5][0] = 9
    assert env.get_board()[5][0] != 9

#Test when AI wins
def test_env_reward_win():
    #opponent function that always chooses column 6
    def always_col_6(board, player):
        return 6

    env = ConnectFourEnv(always_col_6)
    env.reset(ai_first=True)

    rewards = []
    last_done = False
    last_info = ""

    # AI chooses column 0 four times
    for _ in range(4):
        _, reward, done, info = env.step(0)
        rewards.append(reward)
        last_done = done
        last_info = info

    assert rewards == [0, 0, 0, 1]
    assert last_done is True
    assert last_info == "ai_win"

#Tests when AI loses
def test_env_reward_loss():
    #Opponent stacks column 0; the AI keeps column 6.
    env = ConnectFourEnv(lambda board, player: 0)
    env.reset()                                   # opponent plays column 0
    for _ in range(3):
        _, reward, done, info = env.step(6)
    assert reward == -1 and done and info == "ai_loss"

#Test when it's draw
def test_env_reward_draw():
    # A board with exactly one free cell 
    # After the AI fills it the board is full
    env = ConnectFourEnv(random_bot_never_used)
    env.board = [[1, 2, 1, 2, 1, 2, 0],
                 [1, 2, 1, 2, 1, 2, 1],
                 [2, 1, 2, 1, 2, 1, 2],
                 [2, 1, 2, 1, 2, 1, 2],
                 [1, 2, 1, 2, 1, 2, 1],
                 [1, 2, 1, 2, 1, 2, 1]]
    _, reward, done, info = env.step(6)
    assert reward == 0 and done and info == "draw"

#Helps to check a draw
def random_bot_never_used(board, player):
    raise AssertionError("the opponent should not be asked to move")

#When AI chooses illegal move
def test_env_illegal_move_is_punished():
    env = ConnectFourEnv(get_random_bot_move)
    env.reset(ai_first=True)
    env.board = board_from_moves([(0, 1), (0, 2), (0, 1),
                                  (0, 2), (0, 1), (0, 2)])    # column 0 full
    _, reward, done, info = env.step(0)
    assert reward == -1 and done and info == "illegal"


def run_unit_tests():
    #Functions whose names begin with "test_"
    tests = []
    for name, fn in globals().items():
        if name.startswith("test_") and callable(fn):
            tests.append((name, fn))

    # Execute all test and report when it passes
    for name, fn in tests:
        fn()
        print(f"  passed: {name}")

    # Print the final pass count
    total_tests = len(tests)
    print(f"All {total_tests} unit tests passed.\n")



# Part 2: tournament

def play_match(bot_a, bot_b, a_starts):
    """Play one game. Returns 'a', 'b' or 'draw'. First player moves first."""
    board = game.create_board()
    bots = {1: bot_a, 2: bot_b} if a_starts else {1: bot_b, 2: bot_a} # dictionary for 2 players
    a_number = 1 if a_starts else 2
    player = 1
    while True:
        col = bots[player](board, player) #continuously gives the choice of the player (1 or 2) according to name in the argument
        game.drop_piece(board, col, player)
        if game.check_win(board, player):
            return "a" if player == a_number else "b" #Gives the result if someone wins
        if game.board_full(board):
            return "draw"
        player = 2 if player == 1 else 1    # switches the turn every loop


def tournament(name_a, bot_a, name_b, bot_b, games=200):

    tally = {"a": 0, "b": 0, "draw": 0} # to track how many wins for a and b and draw
    for i in range(games):
        tally[play_match(bot_a, bot_b, a_starts=(i % 2 == 0))] += 1 # adds 1 based on the dictionary result (a or b or draw)
    print(f"{name_a:<7}(A) vs {name_b:<7}(B)   A wins: {tally['a']:>3}   "
          f"B wins: {tally['b']:>3}   draws: {tally['draw']:>3}")  # printing the result
    return tally


def run_tournament():
    print("Tournament (200 games each, starting player different):")
    tournament("random", get_random_bot_move, "random", get_random_bot_move)
    tournament("rule", get_rule_bot_move, "random", get_random_bot_move)
    tournament("rule", get_rule_bot_move, "rule", get_rule_bot_move)


if __name__ == "__main__":
    random.seed()
    print("Unit tests:")
    run_unit_tests()
    run_tournament()