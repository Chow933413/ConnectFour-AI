import tkinter as tk
import time
import random

from connect_four import (
    ROWS, COLS, WIN_LENGTH, create_board, board_full,
    drop_piece, find_winning_cells, landing_row,
)

# =====================================================================
# 1. SHARED CONSTANTS
# =====================================================================
CELL = 78               # Pixel size of each grid square
PADDING = 9             # Space between the disc and cell edge
MARGIN = 28             # Board margin (holds the A-G / 1-6 coordinates)

FONT = "Segoe UI"

# COLOR SCHEME DARK MODE (for GUI)
BG_DARK = "#070D1F"
BG_MID = "#0F1A3A"
CARD_BG = "#16224A"
CARD_BORDER = "#26366B"

BOARD_TOP = "#24367A"
BOARD_BOTTOM = "#131F4D"
BOARD_RIM = "#3A4F9A"
SLOT_SHADOW = "#050A1A"
SLOT_EMPTY = "#0B1330"
SLOT_RING = "#33478A"

GOLD = "#FBBF24"

# (main, dark edge, light shine)
P1_COLORS = ("#EF4444", "#991B1B", "#FECACA")   # Red
P2_COLORS = ("#F59E0B", "#92400E", "#FEF3C7")   # Amber
PLAYER_COLORS = {1: P1_COLORS, 2: P2_COLORS}
P1_COLOR = P1_COLORS[0]
P2_COLOR = P2_COLORS[0]

TEXT_LIGHT = "#F8FAFC"
TEXT_MUTED = "#8B9BC7"
ACCENT_WIN = "#10B981"
MARKER_COLOR = "#F8FAFC"

CONFETTI_COLORS = [P1_COLOR, P2_COLOR, ACCENT_WIN, "#60A5FA", "#F472B6", "#FFFFFF"]


def _rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def blend(c1, c2, t):
    """Linear mix of two #RRGGBB colours (t=0 -> c1, t=1 -> c2)."""
    a, b = _rgb(c1), _rgb(c2)
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# =====================================================================
# 2. AI SLOTS (game rules are imported from connect_four.py)
# =====================================================================
from random_bot import get_random_bot_move
from ml_bot import get_ml_bot_move


# =====================================================================
# 3. GUI IMPLEMENTATION
# =====================================================================
class ConnectFourGUI:
    MODES = ["Human vs Human", "Human vs Random Bot", "Human vs ML Bot"]

    def __init__(self, root):
        self.root = root
        self.root.title("Connect 4 — AI Edition")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(False, False)

        # Game & session state
        self.board = create_board()
        self.current_player = 1
        self.game_over = False
        self.game_mode = tk.StringVar(value="Human vs ML Bot")
        self.scores = {1: 0, 2: 0, "draw": 0}
        self.hovered_cell = None
        self.last_move_dot = None
        self.history = []            # list of (row, col, player)
        self.fx_items = []           # win line / confetti canvas ids
        self.gen = 0                 # bumped on restart to cancel stale animations
        self.bot_after_id = None
        self.timer_id = None
        self.start_time = time.time()

        # Canvas item ids per cell
        self.oval_ids = [[None] * COLS for _ in range(ROWS)]
        self.ring_ids = [[None] * COLS for _ in range(ROWS)]
        self.shine_ids = [[None] * COLS for _ in range(ROWS)]

        self._setup_header()
        body = tk.Frame(self.root, bg=BG_DARK)
        body.pack(padx=16)
        left = tk.Frame(body, bg=BG_DARK)
        left.pack(side=tk.LEFT)
        side = tk.Frame(body, bg=BG_DARK)
        side.pack(side=tk.LEFT, fill=tk.Y, padx=(14, 0))

        self._setup_scoreboard(left)
        self._setup_board_canvas(left)
        self._setup_status(left)
        self._setup_sidebar(side)
        self._setup_footer()

        self.root.bind("<r>", self.restart_game)
        self.root.bind("<R>", self.restart_game)
        self.root.bind("<u>", self.undo_move)
        self.root.bind("<U>", self.undo_move)
        self.root.bind("<Control-z>", self.undo_move)

        self.restart_game()

    # HELPERS FOR GUI ELEMENTS
    def _make_button(self, parent, text, command, bg, hover):
        btn = tk.Button(
            parent, text=text, command=command,
            font=(FONT, 10, "bold"), bg=bg, fg=TEXT_LIGHT,
            activebackground=hover, activeforeground=TEXT_LIGHT,
            bd=0, relief="flat", padx=16, pady=8, cursor="hand2",
        )
        btn.bind("<Enter>", lambda _e: btn.config(bg=hover))
        btn.bind("<Leave>", lambda _e: btn.config(bg=bg))
        return btn

    def _setup_header(self):
        """Top bar: title, mode selector, live turn badge, gold accent line."""
        header = tk.Frame(self.root, bg=BG_DARK, padx=16, pady=12)
        header.pack(fill=tk.X)

        title_row = tk.Frame(header, bg=BG_DARK)
        title_row.pack(fill=tk.X)

        tk.Label(title_row, text="CONNECT 4", font=(FONT, 22, "bold"),
                 fg=TEXT_LIGHT, bg=BG_DARK).pack(side=tk.LEFT)
        tk.Label(title_row, text=" 4", font=(FONT, 22, "bold"),
                 fg=GOLD, bg=BG_DARK).pack(side=tk.LEFT)
        tk.Label(title_row, text="   4-in-a-Row  •  AI Edition", font=(FONT, 10),
                 fg=TEXT_MUTED, bg=BG_DARK).pack(side=tk.LEFT, pady=(10, 0))

        self.turn_badge = tk.Label(
            title_row, text="", font=(FONT, 11, "bold"),
            fg=P1_COLOR, bg=CARD_BG, padx=14, pady=6,
            highlightthickness=1, highlightbackground=CARD_BORDER,
        )
        self.turn_badge.pack(side=tk.RIGHT)

        controls_row = tk.Frame(header, bg=BG_DARK)
        controls_row.pack(fill=tk.X, pady=(10, 0))

        tk.Label(controls_row, text="GAME MODE", font=(FONT, 8, "bold"),
                 fg=TEXT_MUTED, bg=BG_DARK).pack(side=tk.LEFT)

        mode_menu = tk.OptionMenu(controls_row, self.game_mode, *self.MODES,
                                  command=self._on_mode_change)
        mode_menu.config(
            font=(FONT, 10, "bold"), bg=CARD_BG, fg=TEXT_LIGHT,
            activebackground=CARD_BORDER, activeforeground=TEXT_LIGHT,
            highlightthickness=1, highlightbackground=CARD_BORDER,
            bd=0, padx=10, cursor="hand2",
        )
        mode_menu["menu"].config(
            font=(FONT, 10), bg=CARD_BG, fg=TEXT_LIGHT,
            activebackground=BOARD_RIM, activeforeground=TEXT_LIGHT,
        )
        mode_menu.pack(side=tk.LEFT, padx=(10, 0))

        tk.Frame(self.root, bg=GOLD, height=2).pack(fill=tk.X, padx=16, pady=(0, 12))

    def _setup_scoreboard(self, parent):
        """Three score cards; the active player's card glows."""
        bar = tk.Frame(parent, bg=BG_DARK)
        bar.pack(fill=tk.X, pady=(0, 10))
        for i in range(3):
            bar.columnconfigure(i, weight=1, uniform="cards")

        def card(col):
            frame = tk.Frame(bar, bg=CARD_BG, highlightthickness=2,
                             highlightbackground=CARD_BORDER, padx=10, pady=6)
            frame.grid(row=0, column=col, sticky="nsew", padx=4)
            name = tk.Label(frame, font=(FONT, 9, "bold"), bg=CARD_BG)
            name.pack()
            score = tk.Label(frame, text="0", font=(FONT, 20, "bold"), bg=CARD_BG)
            score.pack()
            return frame, name, score

        self.p1_card, self.p1_name_lbl, self.p1_score_lbl = card(0)
        self.draw_card, self.draw_name_lbl, self.draw_score_lbl = card(1)
        self.p2_card, self.p2_name_lbl, self.p2_score_lbl = card(2)

        self.p1_name_lbl.config(text="PLAYER 1 (RED)", fg=P1_COLOR)
        self.p1_score_lbl.config(fg=TEXT_LIGHT)
        self.draw_name_lbl.config(text="DRAWS", fg=TEXT_MUTED)
        self.draw_score_lbl.config(fg=TEXT_LIGHT)
        self.p2_score_lbl.config(fg=TEXT_LIGHT)

    def _setup_board_canvas(self, parent):
        """Gradient board, recessed slots, coordinate labels."""
        frame = tk.Frame(parent, bg=BOARD_RIM, padx=3, pady=3)
        frame.pack()

        self.width = COLS * CELL + 2 * MARGIN
        self.height = ROWS * CELL + 2 * MARGIN

        self.canvas = tk.Canvas(frame, width=self.width, height=self.height,
                                bg=BOARD_TOP, highlightthickness=0)
        self.canvas.pack()

        # Vertical gradient background
        for y in range(0, self.height, 2):
            self.canvas.create_rectangle(
                0, y, self.width, y + 2,
                fill=blend(BOARD_TOP, BOARD_BOTTOM, y / self.height), outline="")

        # Rounded inner panel behind the slots
        self._rounded_rect(MARGIN - 6, MARGIN - 6,
                           MARGIN + COLS * CELL + 6, MARGIN + ROWS * CELL + 6,
                           radius=18, outline=BOARD_RIM, width=2)

        # Coordinates: columns A to G on top, rows 6 to 1 on the left
        for c in range(COLS):
            self.canvas.create_text(MARGIN + c * CELL + CELL // 2, MARGIN // 2 - 1,
                                    text=chr(65 + c), fill=TEXT_MUTED,
                                    font=(FONT, 9, "bold"))
        for r in range(ROWS):
            self.canvas.create_text(MARGIN // 2 - 1, MARGIN + r * CELL + CELL // 2,
                                    text=str(ROWS - r), fill=TEXT_MUTED,
                                    font=(FONT, 9, "bold"))

        R = self._radius()
        for r in range(ROWS):
            for c in range(COLS):
                cx, cy = self._cell_center(r, c)
                # recessed socket
                self.canvas.create_oval(cx - R - 3, cy - R - 3, cx + R + 3, cy + R + 3,
                                        fill=SLOT_SHADOW, outline="")
                self.oval_ids[r][c] = self.canvas.create_oval(
                    cx - R, cy - R, cx + R, cy + R,
                    fill=SLOT_EMPTY, outline=SLOT_RING, width=2)
                # inner disc ring (visible on pieces only)
                rr = R * 0.66
                self.ring_ids[r][c] = self.canvas.create_oval(
                    cx - rr, cy - rr, cx + rr, cy + rr,
                    outline="", fill="", width=2, state="hidden")
                # glossy highlight (visible on pieces only)
                self.shine_ids[r][c] = self.canvas.create_oval(
                    cx - R * 0.62, cy - R * 0.68, cx - R * 0.10, cy - R * 0.32,
                    fill="", outline="", state="hidden")

        self.canvas.bind("<Motion>", self.handle_hover)
        self.canvas.bind("<Leave>", self.clear_hover)
        self.canvas.bind("<Button-1>", self.handle_click)

    def _setup_status(self, parent):
        self.status_lbl = tk.Label(parent, text="", font=(FONT, 12, "bold"),
                                   fg=TEXT_LIGHT, bg=BG_DARK, pady=10)
        self.status_lbl.pack()

    def _setup_sidebar(self, parent):
        """Move counter, timer, cursor read-out and scrolling move log."""
        panel = tk.Frame(parent, bg=CARD_BG, highlightthickness=1,
                         highlightbackground=CARD_BORDER, padx=14, pady=12)
        panel.pack(fill=tk.Y, expand=True)

        def stat(title):
            tk.Label(panel, text=title, font=(FONT, 8, "bold"),
                     fg=TEXT_MUTED, bg=CARD_BG).pack(anchor="w")
            lbl = tk.Label(panel, text="", font=(FONT, 16, "bold"),
                           fg=TEXT_LIGHT, bg=CARD_BG)
            lbl.pack(anchor="w", pady=(0, 8))
            return lbl

        self.move_lbl = stat("MOVE")
        self.time_lbl = stat("ELAPSED")
        self.cursor_lbl = stat("CURSOR")

        tk.Frame(panel, bg=CARD_BORDER, height=1).pack(fill=tk.X, pady=(0, 8))
        tk.Label(panel, text="MOVE LOG", font=(FONT, 8, "bold"),
                 fg=TEXT_MUTED, bg=CARD_BG).pack(anchor="w")

        log_frame = tk.Frame(panel, bg=CARD_BG)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(4, 0))
        self.log = tk.Text(log_frame, width=20, height=10, bg=BG_MID, fg=TEXT_LIGHT,
                           font=("Consolas", 10), bd=0, highlightthickness=0,
                           state="disabled", cursor="arrow", padx=8, pady=6)
        scroll = tk.Scrollbar(log_frame, command=self.log.yview)
        self.log.config(yscrollcommand=scroll.set)
        self.log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.log.tag_config("p1", foreground=P1_COLOR)
        self.log.tag_config("p2", foreground=P2_COLOR)
        self.log.tag_config("dim", foreground=TEXT_MUTED)

    def _setup_footer(self):
        footer = tk.Frame(self.root, bg=BG_DARK, padx=16, pady=14)
        footer.pack()
        self.undo_btn = self._make_button(footer, "↶  Undo  (U)", self.undo_move,
                                          "#475569", "#64748B")
        self.undo_btn.pack(side=tk.LEFT, padx=5)
        self._make_button(footer, "⟳  Restart Round  (R)", self.restart_game,
                          "#2563EB", "#1D4ED8").pack(side=tk.LEFT, padx=5)
        self._make_button(footer, "Reset Scores", self.reset_scores,
                          "#9F1239", "#BE123C").pack(side=tk.LEFT, padx=5)

    # HELPERS - COORDINATES, PIXELS, CELL SIZES
    def _radius(self):
        return CELL // 2 - PADDING

    def _cell_center(self, row, col):
        """Returns (cx, cy) pixel center of a grid cell."""
        return MARGIN + col * CELL + CELL // 2, MARGIN + row * CELL + CELL // 2

    def _event_to_cell(self, event):
        return (event.y - MARGIN) // CELL, (event.x - MARGIN) // CELL

    def _landing_row(self, col):
        return landing_row(self.board, col)

    @staticmethod
    def _coord(row, col):
        return f"{chr(65 + col)}{ROWS - row}"

    def _rounded_rect(self, x1, y1, x2, y2, radius=16, **kw):
        pts = [x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius,
               x2, y2 - radius, x2, y2, x2 - radius, y2, x1 + radius, y2,
               x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1]
        return self.canvas.create_polygon(pts, smooth=True, fill="", **kw)

    def _is_human_turn(self):
        if self.game_over:
            return False
        if self.game_mode.get() == "Human vs Human":
            return True
        return self.current_player == 1

    def _vs_bot(self):
        return self.game_mode.get() != "Human vs Human"

    def _set_cell_visual(self, row, col, player):
        """Draws a cell as empty (0) or as a glossy disc for player 1/2."""
        oval, ring, shine = self.oval_ids[row][col], self.ring_ids[row][col], self.shine_ids[row][col]
        if player == 0:
            self.canvas.itemconfig(oval, fill=SLOT_EMPTY, outline=SLOT_RING, width=2)
            self.canvas.itemconfig(ring, state="hidden")
            self.canvas.itemconfig(shine, state="hidden")
        else:
            main, dark, light = PLAYER_COLORS[player]
            self.canvas.itemconfig(oval, fill=main, outline=dark, width=3)
            self.canvas.itemconfig(ring, outline=dark, state="normal")
            self.canvas.itemconfig(shine, fill=light, state="normal")

    # INPUT - HOVER / CLICK
    def handle_hover(self, event):
        """Ghost preview on the landing cell of the hovered column."""
        row, col = self._event_to_cell(event)
        inside = 0 <= row < ROWS and 0 <= col < COLS
        self.cursor_lbl.config(text=self._coord(row, col) if inside else "—")

        if not self._is_human_turn() or not inside:
            self.clear_hover()
            return

        target_row = self._landing_row(col)
        target = (target_row, col) if target_row is not None else None
        if target == self.hovered_cell:
            return

        self.clear_hover()
        if target is not None:
            tr, tc = target
            main = PLAYER_COLORS[self.current_player][0]
            self.canvas.itemconfig(self.oval_ids[tr][tc],
                                   fill=blend(SLOT_EMPTY, main, 0.40),
                                   outline=main, width=3)
            self.hovered_cell = target

    def clear_hover(self, _=None):
        if self.hovered_cell is not None:
            r, c = self.hovered_cell
            if self.board[r][c] == 0:
                self._set_cell_visual(r, c, 0)
            self.hovered_cell = None

    def handle_click(self, event):
        if not self._is_human_turn():
            return
        _, col = self._event_to_cell(event)
        if not (0 <= col < COLS):
            return

        self.clear_hover()
        moved = self.execute_move(col)

        if moved and not self.game_over and self._vs_bot():
            self._set_status(f"{self._get_p2_name()} is thinking…", P2_COLOR)
            delay = random.randint(900, 1500)
            self.bot_after_id = self.root.after(delay, self.trigger_bot_move)

    def trigger_bot_move(self):
        self.bot_after_id = None
        if self.game_over:
            return
        mode = self.game_mode.get()
        col = get_random_bot_move(self.board) if mode == "Human vs Random Bot" else get_ml_bot_move(self.board)
        if col is not None:
            self.execute_move(col)

    def _cancel_bot(self):
        if self.bot_after_id is not None:
            self.root.after_cancel(self.bot_after_id)
            self.bot_after_id = None

    # GAMEPLAY AND STATE MANAGEMENT
    def execute_move(self, col):
        """Drops a piece in `col`, animates it, checks win/draw and switches turns."""
        row = self._landing_row(col)
        if row is None:
            return False

        player = self.current_player
        if drop_piece(self.board, col, player) is False:
            return False

        self.history.append((row, col, player))
        self._log_move(len(self.history), player, row, col)
        self.move_lbl.config(text=str(len(self.history)))

        winning_cells = find_winning_cells(self.board, player)
        gen = self.gen
        on_land = (lambda: self._celebrate(winning_cells, gen)) if winning_cells else None
        self._animate_place(row, col, player, on_done=on_land)

        if winning_cells is not None:
            self.game_over = True
            self.scores[player] += 1
            self._update_scoreboard()
            winner = self._get_player_name(player)
            self.turn_badge.config(text=f"★  {winner} Wins!", fg=ACCENT_WIN)
            self._set_status(f"★ {winner} connected {WIN_LENGTH}!  Press R for a new round.",
                             ACCENT_WIN)

            self._update_cards(winner=player)
            return True

        if board_full(self.board):
            self.game_over = True
            self.scores["draw"] += 1
            self._update_scoreboard()
            self.turn_badge.config(text="●  Draw Game", fg=TEXT_LIGHT)
            self._set_status("The board is full — it's a draw!  Press R to play again.",
                             TEXT_MUTED)
            self._update_cards()
            return True

        self.current_player = 2 if player == 1 else 1
        self._update_turn_badge()
        self._update_cards()
        return True

    def undo_move(self, _=None):
        """Takes back the last move (or the last human + bot pair)."""
        if self.game_over or not self.history:
            return
        self._cancel_bot()
        self.clear_hover()

        popped_player = None
        while self.history:
            r, c, p = self.history.pop()
            self.board[r][c] = 0
            self._set_cell_visual(r, c, 0)
            popped_player = p
            if not self._vs_bot() or p == 1:
                break

        self.current_player = popped_player
        if self.history:
            self._update_last_move_marker(*self.history[-1][:2])
        elif self.last_move_dot is not None:
            self.canvas.delete(self.last_move_dot)
            self.last_move_dot = None

        self._rebuild_log()
        self.move_lbl.config(text=str(len(self.history)))
        self._update_turn_badge()
        self._update_cards()
        self._set_status(self._turn_hint(), TEXT_LIGHT)

    # ANIMATIONS
    def _animate_place(self, row, col, player, on_done=None):
        """Disc falls from above the board with gravity and a small bounce."""
        gen = self.gen
        cx, target_y = self._cell_center(row, col)
        R = self._radius()
        main, dark, _ = PLAYER_COLORS[player]

        GRAVITY = 2.2      # pixels/frame^2, higher = faster fall
        BOUNCE = 0.35      # fraction of speed kept after hitting the bottom
        MAX_BOUNCES = 2

        state = {"y": -R, "vy": 0.0, "bounces": 0}
        disc = self.canvas.create_oval(cx - R, state["y"] - R, cx + R, state["y"] + R,
                                    fill=main, outline=dark, width=3)

        def finish():
            self.canvas.delete(disc)
            if gen == self.gen and self.board[row][col] == player:
                self._set_cell_visual(row, col, player)
                if self.history and self.history[-1][:2] == (row, col):
                    self._update_last_move_marker(row, col)
                if on_done:
                    on_done()

        def step():
            if gen != self.gen:                 # restarted mid-fall
                self.canvas.delete(disc)
                return
            state["vy"] += GRAVITY
            state["y"] += state["vy"]

            if state["y"] >= target_y:
                state["y"] = target_y
                if abs(state["vy"]) > 6 and state["bounces"] < MAX_BOUNCES:
                    state["vy"] = -state["vy"] * BOUNCE
                    state["bounces"] += 1
                else:
                    finish()
                    return

            y = state["y"]
            self.canvas.coords(disc, cx - R, y - R, cx + R, y + R)
            self.root.after(16, step)

        step()

    def _update_last_move_marker(self, row, col):
        """Small white dot on the most recent piece."""
        if self.last_move_dot is not None:
            self.canvas.delete(self.last_move_dot)
        cx, cy = self._cell_center(row, col)
        r = 5
        self.last_move_dot = self.canvas.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            fill=MARKER_COLOR, outline=SLOT_SHADOW, width=1)

    def _celebrate(self, cells, gen):
        if gen != self.gen:
            return
        self._pulse_cells(cells, gen, 0)
        self._draw_win_line(cells, gen)
        self._spawn_confetti(cells, gen)

    def _pulse_cells(self, cells, gen, frame):
        if gen != self.gen:
            return
        if frame >= 30:
            for r, c in cells:
                self.canvas.itemconfig(self.oval_ids[r][c], outline=ACCENT_WIN, width=5)
            return
        for idx, (r, c) in enumerate(cells):
            on = ((frame // 3) + idx) % 2 == 0
            self.canvas.itemconfig(self.oval_ids[r][c],
                                   outline="#FFFFFF" if on else ACCENT_WIN, width=5)
        self.root.after(60, lambda: self._pulse_cells(cells, gen, frame + 1))

    def _draw_win_line(self, cells, gen):
        """Animated glowing line that sweeps across the winning discs."""
        x1, y1 = self._cell_center(*cells[0])
        x2, y2 = self._cell_center(*cells[-1])
        glow = self.canvas.create_line(x1, y1, x1, y1, fill=blend(ACCENT_WIN, BOARD_TOP, 0.55),
                                       width=16, capstyle=tk.ROUND)
        core = self.canvas.create_line(x1, y1, x1, y1, fill=ACCENT_WIN,
                                       width=7, capstyle=tk.ROUND)
        self.fx_items += [glow, core]
        steps = 14

        def step(i):
            if gen != self.gen:
                return
            t = i / steps
            x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            self.canvas.coords(glow, x1, y1, x, y)
            self.canvas.coords(core, x1, y1, x, y)
            if i < steps:
                self.root.after(20, lambda: step(i + 1))

        step(1)

    def _spawn_confetti(self, cells, gen):
        mid_r = sum(r for r, _ in cells) / len(cells)
        mid_c = sum(c for _, c in cells) / len(cells)
        ox, oy = self._cell_center(mid_r, mid_c)
        particles = []
        for _ in range(90):
            size = random.randint(4, 8)
            color = random.choice(CONFETTI_COLORS)
            if random.random() < 0.5:
                pid = self.canvas.create_rectangle(ox, oy, ox + size, oy + size, fill=color, outline="")
            else:
                pid = self.canvas.create_oval(ox, oy, ox + size, oy + size, fill=color, outline="")
            self.fx_items.append(pid)
            particles.append([pid, random.uniform(-6, 6), random.uniform(-11, -2)])

        def step(frame):
            if gen != self.gen:
                return
            if frame >= 110:
                for p in particles:
                    self.canvas.delete(p[0])
                return
            for p in particles:
                p[2] += 0.42
                p[1] *= 0.99
                self.canvas.move(p[0], p[1], p[2])
            self.root.after(28, lambda: step(frame + 1))

        step(0)

    # DISPLAY / STATUS UPDATES
    def _set_status(self, text, color=TEXT_LIGHT):
        self.status_lbl.config(text=text, fg=color)

    def _turn_hint(self):
        if self.current_player == 1 or not self._vs_bot():
            return f"{self._get_player_name(self.current_player)} — click any column"
        return f"{self._get_p2_name()} is thinking…"

    def _get_p2_name(self):
        mode = self.game_mode.get()
        if mode == "Human vs Random Bot":
            return "Random Bot (Yellow)"
        if mode == "Human vs ML Bot":
            return "ML Bot (Yellow)"
        return "Player 2 (Yellow)"

    def _get_player_name(self, player):
        return "Player 1 (Red)" if player == 1 else self._get_p2_name()

    def _update_turn_badge(self):
        name = self._get_player_name(self.current_player)
        color = P1_COLOR if self.current_player == 1 else P2_COLOR
        self.turn_badge.config(text=f"●  {name}'s Turn", fg=color)
        if not self.game_over:
            self._set_status(self._turn_hint(), TEXT_LIGHT)

    def _update_cards(self, winner=None):
        """Highlights whichever card is active (or the winner's)."""
        for player, card in ((1, self.p1_card), (2, self.p2_card)):
            if winner == player:
                card.config(highlightbackground=ACCENT_WIN)
            elif winner is None and not self.game_over and self.current_player == player:
                card.config(highlightbackground=PLAYER_COLORS[player][0])
            else:
                card.config(highlightbackground=CARD_BORDER)

    def _update_scoreboard(self):
        self.p1_score_lbl.config(text=str(self.scores[1]))
        self.draw_score_lbl.config(text=str(self.scores["draw"]))
        self.p2_name_lbl.config(text=self._get_p2_name().upper(), fg=P2_COLOR)
        self.p2_score_lbl.config(text=str(self.scores[2]))

    def _log_move(self, n, player, row, col):
        tag = "p1" if player == 1 else "p2"
        self.log.config(state="normal")
        self.log.insert(tk.END, f"{n:>2}. ", "dim")
        self.log.insert(tk.END, "●", tag)
        self.log.insert(tk.END, f" P{player}  →  {self._coord(row, col)}\n")
        self.log.see(tk.END)
        self.log.config(state="disabled")

    def _rebuild_log(self):
        self.log.config(state="normal")
        self.log.delete("1.0", tk.END)
        self.log.config(state="disabled")
        for i, (r, c, p) in enumerate(self.history, 1):
            self._log_move(i, p, r, c)

    def _tick(self):
        if self.game_over:
            self.timer_id = None
            return
        elapsed = int(time.time() - self.start_time)
        self.time_lbl.config(text=f"{elapsed // 60:02d}:{elapsed % 60:02d}")
        self.timer_id = self.root.after(500, self._tick)

    # RESET / RESTART / MODE CHANGE
    def _on_mode_change(self, _=None):
        """Scores are per-mode, so switching modes starts a fresh session."""
        self.scores = {1: 0, 2: 0, "draw": 0}
        self.restart_game()

    def reset_scores(self, _=None):
        self.scores = {1: 0, 2: 0, "draw": 0}
        self._update_scoreboard()

    def restart_game(self, _=None):
        """Resets board state and clears every piece, marker and effect."""
        self._cancel_bot()
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.gen += 1

        self.board = create_board()
        self.current_player = 1
        self.game_over = False
        self.hovered_cell = None
        self.history = []

        if self.last_move_dot is not None:
            self.canvas.delete(self.last_move_dot)
            self.last_move_dot = None
        for item in self.fx_items:
            self.canvas.delete(item)
        self.fx_items = []

        for r in range(ROWS):
            for c in range(COLS):
                self._set_cell_visual(r, c, 0)

        self._rebuild_log()
        self.move_lbl.config(text="0")
        self.cursor_lbl.config(text="—")
        self.start_time = time.time()
        self.time_lbl.config(text="00:00")
        self._update_scoreboard()
        self._update_turn_badge()
        self._update_cards()
        self._tick()


# =====================================================================
# 4. ENTRY 
# =====================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = ConnectFourGUI(root)
    root.mainloop()