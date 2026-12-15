import connect_four as game

from ml_bot import get_ml_bot_move


def test_empty_board():

    board = game.create_board()

    action = get_ml_bot_move(board)

    assert action in range(7)

    print("PASS: Empty board")
    print("Selected column:", action)


def test_full_column():

    board = game.create_board()

    for row in range(6):

        board[row][3] = 1 + row % 2

    action = get_ml_bot_move(board)

    assert action in range(7)
    assert action != 3

    print("PASS: Full column")


def test_full_board():

    board = [
        [1, 2, 1, 2, 1, 2, 1]
        for _ in range(6)
    ]

    action = get_ml_bot_move(board)

    assert action is None

    print("PASS: Full board")


def test_board_unchanged():

    board = game.create_board()

    game.drop_piece(board, 3, 1)

    original = [
        row[:] for row in board
    ]

    get_ml_bot_move(board)

    assert board == original

    print("PASS: Board unchanged")


if __name__ == "__main__":

    test_empty_board()
    test_full_column()
    test_full_board()
    test_board_unchanged()

    print("\nALL ML BOT TESTS PASSED")