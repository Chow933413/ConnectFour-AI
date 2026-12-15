import connect_four as game

AI = 2
OPPONENT = 1

REWARD_WIN = 1
REWARD_LOSS = -1
REWARD_DRAW = 0
REWARD_NORMAL = 0
REWARD_ILLEGAL = -1


class ConnectFourEnv:

    def __init__(self, opponent):
    
        self.opponent = opponent
        self.board = game.create_board()
        self.done = False
        self.winner = None            # AI, OPPONENT, or None (draw)

    def reset(self, ai_first=False):

        self.board = game.create_board()
        self.done = False
        self.winner = None
        if not ai_first:
            self._opponent_move()
        return self.get_board()

    def get_board(self):
    # Empty list that will hold the copies 
        board_copy = []
        for row in self.board:
            row_copy = row[:]
            board_copy.append(row_copy)
        return board_copy

    def get_valid_actions(self):
    # Empty list for valid column numbers
        valid_actions = []
        for col in range(game.COLS):
            # Check if this column is NOT full
            is_full = game.column_full(self.board, col)
            if not is_full:
                valid_actions.append(col)

        return valid_actions

    def check_win(self, player):
        #Just to check if win
        return bool(game.check_win(self.board, player))

    def is_draw(self):
    # Check if every column on the board is full
        full= game.board_full(self.board)

    # Check if AI has four in a row
        ai_won =self.check_win(AI)

    # Check if OPPONENT (player 1) has four in a row
        opponent_won = self.check_win(OPPONENT)

    # It is draw when no one won and the board is full
        if full and (not ai_won) and (not opponent_won):
            return True
        else:
            return False

# play
    def step(self, action):
        """Play the AI move `action` (a column), then the opponent's reply
        of course if the game is not over.
	Then it displays a board
            reward - +1 AI won, -1 AI lost, 0 otherwise
            done - The game has ended
            result - "ok", "ai_win", "ai_loss", "draw", "illegal"
        """
	# when the game is finished
        if self.done:
            raise RuntimeError("Game is over: call reset() first.")

        # Illegal move, the column doesn't exist or is full.
        if action not in self.get_valid_actions():
            self.done = True
            return self.get_board(), REWARD_ILLEGAL, True, "illegal"

        # AI moves.
        game.drop_piece(self.board, action, AI)
        if self.check_win(AI):
            return self._finish(AI, REWARD_WIN, "ai_win")
        if self.is_draw():
            return self._finish(None, REWARD_DRAW, "draw")

        # Opponent moves
        self._opponent_move()
        if self.winner == OPPONENT:
            return self.get_board(), REWARD_LOSS, True, "ai_loss"
        if self.done:                                   # the reply made a draw
            return self.get_board(), REWARD_DRAW, True, "draw"

        return self.get_board(), REWARD_NORMAL, False, "ok"

    def _opponent_move(self):
        """Let the opponent bot play one move and give the winner."""
        col =self.opponent(self.get_board(), OPPONENT)
        game.drop_piece(self.board, col, OPPONENT)
        if self.check_win(OPPONENT):
            self.done = True
            self.winner = OPPONENT
        elif self.is_draw():
            self.done = True

    def _finish(self, winner, reward, info):
        """Game is ended and build the step() result."""
        self.done = True
        self.winner = winner
        return self.get_board(), reward, True, info