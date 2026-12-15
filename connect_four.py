ROWS = 6
COLS = 7
WIN_LENGTH = 4

def create_board():
    board = []
    for r in range(ROWS):
        row = []
        for c in range(COLS):
            row.append(0)
        board.append(row)
    return board

def display_board(board):
    print()
    for row in board:
        for cell in row:
            print(cell, end=" ")
        print()

def column_full(board, col):
    if board[0][col] != 0:
        return True
    else:
        return False

def board_full(board):
    for c in range(COLS):
        if column_full(board, c) == False:
            return False
    return True

def find_winning_cells(board, player):
    """Return the four winning coordinates, or None."""
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == player for i in range(4)):
                return [(r, c + i) for i in range(4)]

    for r in range(ROWS - 3):
        for c in range(COLS):
            if all(board[r + i][c] == player for i in range(4)):
                return [(r + i, c) for i in range(4)]

    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == player for i in range(4)):
                return [(r + i, c + i) for i in range(4)]

    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r - i][c + i] == player for i in range(4)):
                return [(r - i, c + i) for i in range(4)]

    return None

def check_win(board, player):
    return find_winning_cells(board, player) is not None

def landing_row(board, col):
    if not (0 <= col < COLS) or column_full(board, col):
        return None
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == 0:
            return r
    return None

def drop_piece(board, col, player):
    row = landing_row(board, col)
    if row is None:
        return False
    board[row][col] = player
    # Preserve the original successful return value (None).

def main():
    board = create_board()
    player = 1
    display_board(board)

    while True:
        choice = input("Player " + str(player) + ", choose a column (1-7): ")

        if choice not in ["1", "2", "3", "4", "5", "6", "7"]:
            print("Please type a number from 1 to 7.")
            continue

        col = int(choice) - 1

        if column_full(board, col):
            print("That column is full, pick another one.")
            continue

        drop_piece(board, col, player)
        display_board(board)

        if check_win(board, player):
            print("Player", player, "wins!")
            break

        if board_full(board):
            print("Draw!")
            break

        # switch player
        if player == 1:
            player = 2
        else:
            player = 1


if __name__ == "__main__":
    main()