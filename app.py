from __future__ import annotations

import datetime as dt
import hashlib
import random

import streamlit as st
from english_words import get_english_words_set

st.set_page_config(page_title="Arcade & Logic Grid", page_icon="🎮", layout="centered")

WORD_LENGTH = 5
MAX_GUESSES = 6

PUZZLE_WORDS: list[str] = [
    "APPLE", "BEACH", "BRAVE", "BREAD", "BRICK", "CANDY", "CHAIR", "CHEST",
    "CLOUD", "CRANE", "DANCE", "DREAM", "EAGLE", "EMBER", "FABLE", "FLAME",
    "FROST", "GHOST", "GRAPE", "HEART", "HONEY", "ISLAND", "JELLY", "JOKER",
    "KNIFE", "LEMON", "LIGHT", "MANGO", "MAPLE", "MELON", "MUSIC", "NIGHT",
    "NOBLE", "OCEAN", "OLIVE", "ORBIT", "PEARL", "PIANO", "PILOT", "PLANT",
    "PLAZA", "PRISM", "PULSE", "QUEEN", "QUEST", "QUIET", "RAVEN", "RIVER",
    "ROBIN", "SCALE", "SCOUT", "SHELL", "SHINE", "SOLAR", "SPARK", "STONE",
    "STORM", "SUGAR", "TIGER", "TOAST", "TRAIN", "TREND", "TRUST", "UNITY",
    "VALLEY", "VAPOR", "VIPER", "VORTEX", "WHALE", "WHEAT", "WINDY", "WITCH",
    "WORLD", "YACHT", "ZEBRA", "ZESTY",
]
PUZZLE_WORDS = [w.strip().upper() for w in PUZZLE_WORDS if len(w.strip()) == WORD_LENGTH and w.strip().isalpha()]

ANAGRAM_WORDS: list[str] = [
    "PLANET", "GARDEN", "CASTLE", "BRIDGE", "FALCON", "SILVER", "ROCKET", "ISLAND",
    "POCKET", "SUMMER", "WINTER", "CANDLE", "FOREST", "MARKET", "PIRATE", "BOTTLE",
]


@st.cache_resource
def load_allowed_words(word_length: int) -> frozenset[str]:
    raw_words = get_english_words_set(["web2", "gcide"], lower=True)
    filtered = {
        w.strip().upper()
        for w in raw_words
        if len(w.strip()) == word_length and w.strip().isalpha()
    }
    return frozenset(filtered | set(PUZZLE_WORDS))


ALLOWED_WORDS: frozenset[str] = load_allowed_words(WORD_LENGTH)


def get_daily_puzzle(target_date: dt.date) -> tuple[int, str]:
    epoch = dt.date(2026, 1, 1)
    puzzle_number = max(1, (target_date - epoch).days + 1)
    digest = hashlib.sha256(target_date.isoformat().encode("utf-8")).hexdigest()
    idx = int(digest, 16) % len(PUZZLE_WORDS)
    return puzzle_number, PUZZLE_WORDS[idx]


def evaluate_word_guess(guess: str, target: str) -> list[str]:
    statuses = ["absent"] * WORD_LENGTH
    remaining: dict[str, int] = {}
    for i in range(WORD_LENGTH):
        if guess[i] == target[i]:
            statuses[i] = "correct"
        else:
            ch = target[i]
            remaining[ch] = remaining.get(ch, 0) + 1
    for i in range(WORD_LENGTH):
        if statuses[i] == "absent":
            ch = guess[i]
            if remaining.get(ch, 0) > 0:
                statuses[i] = "present"
                remaining[ch] -= 1
    return statuses


def render_wordgrid() -> None:
    today = dt.datetime.now(dt.timezone.utc).date()
    puzzle_number, target_word = get_daily_puzzle(today)

    if "wg_date" not in st.session_state or st.session_state.wg_date != today.isoformat():
        st.session_state.wg_date = today.isoformat()
        st.session_state.wg_guesses = []
        st.session_state.wg_won = False
        st.session_state.wg_over = False

    st.subheader(f"WordGrid — Puzzle #{puzzle_number}")
    st.caption(f"{today.isoformat()} · Guess the {WORD_LENGTH}-letter word in {MAX_GUESSES} tries")

    color_map = {"correct": "#538d4e", "present": "#b59f3b", "absent": "#3a3a3c"}
    for r in range(MAX_GUESSES):
        cols = st.columns(WORD_LENGTH, gap="small")
        entry = st.session_state.wg_guesses[r] if r < len(st.session_state.wg_guesses) else None
        for c in range(WORD_LENGTH):
            letter = entry[0][c] if entry else ""
            status = entry[1][c] if entry else None
            bg = color_map.get(status, "#1a1a1c")
            border = color_map.get(status, "#3a3a3c")
            cols[c].markdown(
                f"<div style='height:50px;display:flex;align-items:center;justify-content:center;"
                f"background:{bg};border:2px solid {border};border-radius:6px;"
                f"font-size:1.45rem;font-weight:700;color:#fff;margin-bottom:4px;'>{letter}</div>",
                unsafe_allow_html=True,
            )

    if not st.session_state.wg_over:
        with st.form("wg_form", clear_on_submit=True):
            raw = st.text_input("Guess", max_chars=WORD_LENGTH, label_visibility="collapsed", placeholder="5-letter word")
            if st.form_submit_button("Submit Guess"):
                guess = raw.strip().upper()
                if len(guess) != WORD_LENGTH or not guess.isalpha():
                    st.warning("Enter 5 letters.")
                elif guess not in ALLOWED_WORDS:
                    st.warning("Not in dictionary.")
                else:
                    statuses = evaluate_word_guess(guess, target_word)
                    st.session_state.wg_guesses.append((guess, statuses))
                    if guess == target_word:
                        st.session_state.wg_won = True
                        st.session_state.wg_over = True
                    elif len(st.session_state.wg_guesses) >= MAX_GUESSES:
                        st.session_state.wg_over = True
                    st.rerun()
    else:
        if st.session_state.wg_won:
            st.success(f"Solved in {len(st.session_state.wg_guesses)}/{MAX_GUESSES}!")
        else:
            st.error(f"Word was {target_word}.")
        emoji_map = {"correct": "🟩", "present": "🟨", "absent": "⬛"}
        score = f"{len(st.session_state.wg_guesses)}/{MAX_GUESSES}" if st.session_state.wg_won else f"X/{MAX_GUESSES}"
        share = "\n".join([f"WordGrid #{puzzle_number} {score}", ""] + ["".join(emoji_map[s] for s in st_row) for _, st_row in st.session_state.wg_guesses])
        st.code(share, language="text")


def render_numbergrid() -> None:
    st.subheader("NumberGrid — 4-Digit Code Breaker")
    st.caption("Exact digit & spot = 🎯 Bull · Right digit, wrong spot = 🔄 Cow · 8 guesses max")

    if "ng_secret" not in st.session_state:
        digits = random.sample("0123456789", 4)
        st.session_state.ng_secret = "".join(digits)
        st.session_state.ng_history = []
        st.session_state.ng_done = False

    if st.button("New Secret Code", key="ng_reset"):
        st.session_state.ng_secret = "".join(random.sample("0123456789", 4))
        st.session_state.ng_history = []
        st.session_state.ng_done = False
        st.rerun()

    for guess, bulls, cows in st.session_state.ng_history:
        st.write(f"`{guess}` — **{bulls}** Bulls, **{cows}** Cows")

    if not st.session_state.ng_done:
        with st.form("ng_form", clear_on_submit=True):
            raw = st.text_input("4 unique digits", max_chars=4, label_visibility="collapsed", placeholder="e.g. 1234")
            if st.form_submit_button("Check Code"):
                g = raw.strip()
                if len(g) != 4 or not g.isdigit() or len(set(g)) != 4:
                    st.warning("Enter 4 unique digits (0–9).")
                else:
                    secret = st.session_state.ng_secret
                    bulls = sum(1 for a, b in zip(g, secret) if a == b)
                    cows = sum(1 for ch in g if ch in secret) - bulls
                    st.session_state.ng_history.append((g, bulls, cows))
                    if bulls == 4:
                        st.session_state.ng_done = True
                        st.success(f"Cracked code {secret} in {len(st.session_state.ng_history)} tries!")
                    elif len(st.session_state.ng_history) >= 8:
                        st.session_state.ng_done = True
                        st.error(f"Out of tries — secret code was {secret}.")
                    st.rerun()


def _slide_row_left(row: list[int]) -> tuple[list[int], int]:
    non_zero = [x for x in row if x != 0]
    merged: list[int] = []
    score_gain = 0
    i = 0
    while i < len(non_zero):
        if i + 1 < len(non_zero) and non_zero[i] == non_zero[i + 1]:
            val = non_zero[i] * 2
            merged.append(val)
            score_gain += val
            i += 2
        else:
            merged.append(non_zero[i])
            i += 1
    merged.extend([0] * (4 - len(merged)))
    return merged, score_gain


def _spawn_2048_tile(grid: list[list[int]]) -> None:
    empty = [(r, c) for r in range(4) for c in range(4) if grid[r][c] == 0]
    if empty:
        r, c = random.choice(empty)
        grid[r][c] = 4 if random.random() < 0.1 else 2


def render_gridshift() -> None:
    st.subheader("GridShift — 2048 Tile Merger")
    st.caption("Slide and merge matching numbers to build higher tiles.")

    if "gs_grid" not in st.session_state:
        g = [[0] * 4 for _ in range(4)]
        _spawn_2048_tile(g)
        _spawn_2048_tile(g)
        st.session_state.gs_grid = g
        st.session_state.gs_score = 0

    if st.button("Restart GridShift", key="gs_reset"):
        g = [[0] * 4 for _ in range(4)]
        _spawn_2048_tile(g)
        _spawn_2048_tile(g)
        st.session_state.gs_grid = g
        st.session_state.gs_score = 0
        st.rerun()

    st.metric("Score", st.session_state.gs_score)

    tile_colors = {
        0: ("#262629", "#777"),
        2: ("#eee4da", "#111"),
        4: ("#ede0c8", "#111"),
        8: ("#f2b179", "#fff"),
        16: ("#f59563", "#fff"),
        32: ("#f67c5f", "#fff"),
        64: ("#f65e3b", "#fff"),
        128: ("#edcf72", "#111"),
        256: ("#edcc61", "#111"),
        512: ("#edc850", "#111"),
        1024: ("#edc53f", "#111"),
        2048: ("#edc22e", "#111"),
    }

    for r in range(4):
        cols = st.columns(4, gap="small")
        for c in range(4):
            val = st.session_state.gs_grid[r][c]
            bg, fg = tile_colors.get(val, ("#3c3a32", "#fff"))
            label = str(val) if val else ""
            cols[c].markdown(
                f"<div style='height:56px;display:flex;align-items:center;justify-content:center;"
                f"background:{bg};color:{fg};border-radius:6px;font-size:1.3rem;font-weight:800;margin-bottom:4px;'>{label}</div>",
                unsafe_allow_html=True,
            )

    def apply_move(direction: str) -> None:
        grid = [row[:] for row in st.session_state.gs_grid]
        gained = 0
        if direction == "LEFT":
            new_grid = []
            for row in grid:
                nr, pts = _slide_row_left(row)
                new_grid.append(nr)
                gained += pts
        elif direction == "RIGHT":
            new_grid = []
            for row in grid:
                nr, pts = _slide_row_left(list(reversed(row)))
                new_grid.append(list(reversed(nr)))
                gained += pts
        elif direction == "UP":
            new_grid = [[0] * 4 for _ in range(4)]
            for c in range(4):
                col = [grid[r][c] for r in range(4)]
                ncol, pts = _slide_row_left(col)
                gained += pts
                for r in range(4):
                    new_grid[r][c] = ncol[r]
        else:  # DOWN
            new_grid = [[0] * 4 for _ in range(4)]
            for c in range(4):
                col = [grid[r][c] for r in range(3, -1, -1)]
                ncol, pts = _slide_row_left(col)
                gained += pts
                ncol_rev = list(reversed(ncol))
                for r in range(4):
                    new_grid[r][c] = ncol_rev[r]

        if new_grid != grid:
            _spawn_2048_tile(new_grid)
            st.session_state.gs_grid = new_grid
            st.session_state.gs_score += gained
            st.rerun()

    b1, b2, b3, b4 = st.columns(4)
    if b1.button("⬅️ Left", use_container_width=True):
        apply_move("LEFT")
    if b2.button("⬆️ Up", use_container_width=True):
        apply_move("UP")
    if b3.button("⬇️ Down", use_container_width=True):
        apply_move("DOWN")
    if b4.button("➡️ Right", use_container_width=True):
        apply_move("RIGHT")


def _init_minesweep(size: int = 6, mines_count: int = 6) -> None:
    all_coords = [(r, c) for r in range(size) for c in range(size)]
    mines = set(random.sample(all_coords, mines_count))
    st.session_state.ms_size = size
    st.session_state.ms_mines = mines
    st.session_state.ms_revealed = set()
    st.session_state.ms_over = False
    st.session_state.ms_won = False


def render_minesweep() -> None:
    st.subheader("MineSweep — 6x6 Minefield")
    st.caption("Reveal all safe squares without clicking any of the 6 mines.")

    if "ms_mines" not in st.session_state:
        _init_minesweep()

    if st.button("New Minefield", key="ms_reset"):
        _init_minesweep()
        st.rerun()

    size = st.session_state.ms_size
    mines: set[tuple[int, int]] = st.session_state.ms_mines
    revealed: set[tuple[int, int]] = st.session_state.ms_revealed

    for r in range(size):
        cols = st.columns(size, gap="small")
        for c in range(size):
            coord = (r, c)
            if coord in revealed:
                if coord in mines:
                    label = "💣"
                else:
                    adj = sum(
                        1
                        for dr in (-1, 0, 1)
                        for dc in (-1, 0, 1)
                        if (dr or dc) and (r + dr, c + dc) in mines
                    )
                    label = str(adj) if adj > 0 else "·"
                cols[c].button(label, key=f"ms_{r}_{c}", disabled=True, use_container_width=True)
            else:
                if cols[c].button("■", key=f"ms_{r}_{c}", disabled=st.session_state.ms_over, use_container_width=True):
                    if coord in mines:
                        st.session_state.ms_revealed |= mines
                        st.session_state.ms_over = True
                        st.session_state.ms_won = False
                    else:
                        # Flood-fill zero-adjacent cells
                        stack = [coord]
                        while stack:
                            cr, cc = stack.pop()
                            if (cr, cc) in revealed or (cr, cc) in mines:
                                continue
                            revealed.add((cr, cc))
                            adj = sum(
                                1
                                for dr in (-1, 0, 1)
                                for dc in (-1, 0, 1)
                                if (dr or dc) and (cr + dr, cc + dc) in mines
                            )
                            if adj == 0:
                                for dr in (-1, 0, 1):
                                    for dc in (-1, 0, 1):
                                        nr, nc = cr + dr, cc + dc
                                        if 0 <= nr < size and 0 <= nc < size and (nr, nc) not in revealed:
                                            stack.append((nr, nc))
                        total_safe = size * size - len(mines)
                        if len(revealed) >= total_safe:
                            st.session_state.ms_over = True
                            st.session_state.ms_won = True
                    st.rerun()

    if st.session_state.ms_over:
        if st.session_state.ms_won:
            st.success("Minefield cleared!")
        else:
            st.error("Boom! You hit a mine.")


def _init_lightsout(size: int = 5) -> None:
    board = [[False] * size for _ in range(size)]
    # Apply random moves from solved (all-off) state so every puzzle is solvable
    for _ in range(8):
        rr, cc = random.randrange(size), random.randrange(size)
        _toggle_lights(board, rr, cc, size)
    st.session_state.lo_size = size
    st.session_state.lo_board = board
    st.session_state.lo_moves = 0


def _toggle_lights(board: list[list[bool]], r: int, c: int, size: int) -> None:
    for dr, dc in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < size and 0 <= nc < size:
            board[nr][nc] = not board[nr][nc]


def render_lightsout() -> None:
    st.subheader("LightsOut — 5x5 Puzzle")
    st.caption("Turn off every light (💡 → ⬛). Pressing a tile flips it and its 4 neighbors.")

    if "lo_board" not in st.session_state:
        _init_lightsout()

    if st.button("New Lights Pattern", key="lo_reset"):
        _init_lightsout()
        st.rerun()

    size = st.session_state.lo_size
    board: list[list[bool]] = st.session_state.lo_board
    st.write(f"Moves: **{st.session_state.lo_moves}**")

    for r in range(size):
        cols = st.columns(size, gap="small")
        for c in range(size):
            icon = "💡" if board[r][c] else "⬛"
            if cols[c].button(icon, key=f"lo_{r}_{c}", use_container_width=True):
                _toggle_lights(board, r, c, size)
                st.session_state.lo_moves += 1
                st.rerun()

    if all(not cell for row in board for cell in row):
        st.success(f"All lights out in {st.session_state.lo_moves} moves!")


def render_wordlink() -> None:
    st.subheader("WordLink — 6-Letter Anagram")
    st.caption("Unscramble the shuffled letters into a 6-letter English word.")

    if "wl_target" not in st.session_state:
        target = random.choice(ANAGRAM_WORDS)
        shuffled = list(target)
        while "".join(shuffled) == target:
            random.shuffle(shuffled)
        st.session_state.wl_target = target
        st.session_state.wl_scrambled = " ".join(shuffled)
        st.session_state.wl_tries = 0
        st.session_state.wl_solved = False

    if st.button("New Word", key="wl_reset"):
        target = random.choice(ANAGRAM_WORDS)
        shuffled = list(target)
        while "".join(shuffled) == target:
            random.shuffle(shuffled)
        st.session_state.wl_target = target
        st.session_state.wl_scrambled = " ".join(shuffled)
        st.session_state.wl_tries = 0
        st.session_state.wl_solved = False
        st.rerun()

    st.markdown(f"### `{st.session_state.wl_scrambled}`")
    st.caption(f"Attempts used: {st.session_state.wl_tries}")

    if not st.session_state.wl_solved:
        with st.form("wl_form", clear_on_submit=True):
            ans = st.text_input("Your answer", max_chars=6, label_visibility="collapsed", placeholder="6-letter word")
            if st.form_submit_button("Check Word"):
                st.session_state.wl_tries += 1
                if ans.strip().upper() == st.session_state.wl_target:
                    st.session_state.wl_solved = True
                    st.success(f"Correct! The word is **{st.session_state.wl_target}**.")
                else:
                    st.warning("Not quite — try another arrangement.")
    else:
        st.success(f"Solved in {st.session_state.wl_tries} tries: **{st.session_state.wl_target}**")


st.title("🎮 Mini Arcade & Logic Hub")
selected_game = st.selectbox(
    "Choose a game",
    [
        "WordGrid (Daily Word)",
        "NumberGrid (Code Breaker)",
        "GridShift (2048)",
        "MineSweep (Minesweeper)",
        "LightsOut (5x5)",
        "WordLink (Anagram)",
    ],
)

st.divider()

if selected_game.startswith("WordGrid"):
    render_wordgrid()
elif selected_game.startswith("NumberGrid"):
    render_numbergrid()
elif selected_game.startswith("GridShift"):
    render_gridshift()
elif selected_game.startswith("MineSweep"):
    render_minesweep()
elif selected_game.startswith("LightsOut"):
    render_lightsout()
else:
    render_wordlink()
