from __future__ import annotations

import datetime as dt
import hashlib

import streamlit as st
from english_words import get_english_words_set

st.set_page_config(page_title="WordGrid — Daily Logic Puzzle", page_icon="🟩", layout="centered")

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


def evaluate_guess(guess: str, target: str) -> list[str]:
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


def build_share_text(puzzle_number: int, guesses: list[tuple[str, list[str]]], won: bool) -> str:
    emoji_map = {"correct": "🟩", "present": "🟨", "absent": "⬛"}
    score = f"{len(guesses)}/{MAX_GUESSES}" if won else f"X/{MAX_GUESSES}"
    lines = [f"WordGrid #{puzzle_number} {score}", ""]
    for _, statuses in guesses:
        lines.append("".join(emoji_map.get(s, "⬛") for s in statuses))
    return "\n".join(lines)


today = dt.datetime.now(dt.timezone.utc).date()
puzzle_number, target_word = get_daily_puzzle(today)

if "puzzle_date" not in st.session_state or st.session_state.puzzle_date != today.isoformat():
    st.session_state.puzzle_date = today.isoformat()
    st.session_state.guesses = []
    st.session_state.won = False
    st.session_state.game_over = False

st.title("WORDGRID")
st.caption(f"Puzzle #{puzzle_number} · {today.isoformat()} · Guess the {WORD_LENGTH}-letter word in {MAX_GUESSES} tries")

color_map = {"correct": "#538d4e", "present": "#b59f3b", "absent": "#3a3a3c"}

for r in range(MAX_GUESSES):
    cols = st.columns(WORD_LENGTH, gap="small")
    guess_entry = st.session_state.guesses[r] if r < len(st.session_state.guesses) else None
    for c in range(WORD_LENGTH):
        letter = guess_entry[0][c] if guess_entry else ""
        status = guess_entry[1][c] if guess_entry else None
        bg = color_map.get(status, "#1a1a1c")
        border = color_map.get(status, "#3a3a3c")
        cols[c].markdown(
            f"""
            <div style="
                height: 52px;
                display: flex;
                align-items: center;
                justify-content: center;
                background: {bg};
                border: 2px solid {border};
                border-radius: 6px;
                font-size: 1.5rem;
                font-weight: 700;
                color: #ffffff;
                margin-bottom: 4px;
            ">{letter}</div>
            """,
            unsafe_allow_html=True,
        )

if not st.session_state.game_over:
    with st.form("guess_form", clear_on_submit=True):
        raw_guess = st.text_input(
            "Enter your guess",
            max_chars=WORD_LENGTH,
            placeholder="Type a 5-letter word",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("Submit Guess")

    if submitted:
        guess = raw_guess.strip().upper()
        if len(guess) != WORD_LENGTH or not guess.isalpha():
            st.warning(f"Please enter a {WORD_LENGTH}-letter word.")
        elif guess not in ALLOWED_WORDS:
            st.warning("Not in word list.")
        else:
            statuses = evaluate_guess(guess, target_word)
            st.session_state.guesses.append((guess, statuses))
            if guess == target_word:
                st.session_state.won = True
                st.session_state.game_over = True
            elif len(st.session_state.guesses) >= MAX_GUESSES:
                st.session_state.game_over = True
            st.rerun()

if st.session_state.game_over:
    if st.session_state.won:
        st.success(f"Solved in {len(st.session_state.guesses)}/{MAX_GUESSES}!")
    else:
        st.error(f"Out of guesses — the word was {target_word}.")

    share_text = build_share_text(puzzle_number, st.session_state.guesses, st.session_state.won)
    st.code(share_text, language="text")
