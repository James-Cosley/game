from __future__ import annotations

import datetime as dt
import hashlib

import streamlit as st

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
ALLOWED_WORDS: set[str] = set(PUZZLE_WORDS) | {
    "ABOUT", "ABOVE", "ACTOR", "ACUTE", "ADMIT", "ADOPT", "ADULT", "AFTER",
    "AGAIN", "AGENT", "AGREE", "AHEAD", "ALARM", "ALBUM", "ALERT", "ALIKE",
    "ALIVE", "ALLOW", "ALONE", "ALONG", "ALTER", "AMONG", "ANGER", "ANGLE",
    "ANGRY", "APART", "ARENA", "ARGUE", "ARISE", "ARRAY", "ASIDE", "ASSET",
    "AUDIO", "AVOID", "AWARD", "AWARE", "BADLY", "BAKER", "BASES", "BASIC",
    "BASIS", "BEGAN", "BEGIN", "BEGUN", "BEING", "BELOW", "BENCH", "BIRTH",
    "BLACK", "BLAME", "BLIND", "BLOCK", "BLOOD", "BOARD", "BOOST", "BOOTH",
    "BOUND", "BRAIN", "BRAND", "BRASS", "BREAK", "BREED", "BRIEF", "BRING",
    "BROAD", "BROKE", "BROWN", "BUILD", "BUILT", "BUYER", "CABLE", "CARRY",
    "CATCH", "CAUSE", "CHAIN", "CHART", "CHASE", "CHEAP", "CHECK", "CHIEF",
    "CHILD", "CHINA", "CHOSE", "CIVIL", "CLAIM", "CLASS", "CLEAN", "CLEAR",
    "CLICK", "CLOCK", "CLOSE", "COACH", "COAST", "COULD", "COUNT", "COURT",
    "COVER", "CRAFT", "CRASH", "CREAM", "CRIME", "CROSS", "CROWD", "CROWN",
    "CURVE", "CYCLE", "DAILY", "DATED", "DEALT", "DEATH", "DEBUT", "DELAY",
    "DEPTH", "DOING", "DOUBT", "DOZEN", "DRAFT", "DRAMA", "DRAWN", "DRESS",
    "DRILL", "DRINK", "DRIVE", "DROVE", "DYING", "EAGER", "EARLY", "EARTH",
    "EIGHT", "ELITE", "EMPTY", "ENEMY", "ENJOY", "ENTER", "ENTRY", "EQUAL",
    "ERROR", "EVENT", "EVERY", "EXACT", "EXIST", "EXTRA", "FAITH", "FALSE",
    "FAULT", "FIBER", "FIELD", "FIFTH", "FIFTY", "FIGHT", "FINAL", "FIRST",
    "FIXED", "FLASH", "FLEET", "FLOOR", "FLUID", "FOCUS", "FORCE", "FORTH",
    "FORTY", "FORUM", "FOUND", "FRAME", "FRANK", "FRAUD", "FRESH", "FRONT",
    "FRUIT", "FULLY", "FUNNY", "GIANT", "GIVEN", "GLASS", "GLOBE", "GOING",
    "GRACE", "GRADE", "GRAND", "GRANT", "GRASS", "GREAT", "GREEN", "GROSS",
    "GROUP", "GROWN", "GUARD", "GUESS", "GUEST", "GUIDE", "HAPPY", "HEART",
    "HEAVY", "HENCE", "HORSE", "HOTEL", "HOUSE", "HUMAN", "IDEAL", "IMAGE",
    "INDEX", "INNER", "INPUT", "ISSUE", "JOINT", "JUDGE", "KNOWN", "LABEL",
    "LARGE", "LASER", "LATER", "LAUGH", "LAYER", "LEARN", "LEASE", "LEAST",
    "LEAVE", "LEGAL", "LEVEL", "LIMIT", "LINKS", "LIVES", "LOCAL", "LOGIC",
    "LOOSE", "LOWER", "LUCKY", "LUNCH", "LYING", "MAGIC", "MAJOR", "MAKER",
    "MARCH", "MATCH", "MAYBE", "MAYOR", "MEANT", "MEDIA", "METAL", "MIGHT",
    "MINOR", "MINUS", "MIXED", "MODEL", "MONEY", "MONTH", "MORAL", "MOTOR",
    "MOUNT", "MOUSE", "MOUTH", "MOVIE", "NEEDS", "NEVER", "NEWLY", "NOISE",
    "NORTH", "NOTED", "NOVEL", "NURSE", "OCCUR", "OFFER", "OFTEN", "ORDER",
    "OTHER", "OUGHT", "PAINT", "PANEL", "PAPER", "PARTY", "PEACE", "PHASE",
    "PHONE", "PHOTO", "PIECE", "PITCH", "PLACE", "PLAIN", "PLANE", "PLATE",
    "POINT", "POUND", "POWER", "PRESS", "PRICE", "PRIDE", "PRIME", "PRINT",
    "PRIOR", "PRIZE", "PROOF", "PROUD", "PROVE", "QUICK", "QUITE", "RADIO",
    "RAISE", "RANGE", "RAPID", "RATIO", "REACH", "READY", "REFER", "RIGHT",
    "RIVAL", "ROUGH", "ROUND", "ROUTE", "ROYAL", "RURAL", "SCENE", "SCOPE",
    "SCORE", "SENSE", "SERVE", "SEVEN", "SHALL", "SHAPE", "SHARE", "SHARP",
    "SHEET", "SHELF", "SHIFT", "SHIRT", "SHOCK", "SHOOT", "SHORT", "SHOWN",
    "SIGHT", "SINCE", "SIXTH", "SIXTY", "SIZED", "SKILL", "SLEEP", "SLIDE",
    "SMALL", "SMART", "SMILE", "SMOKE", "SOLID", "SOLVE", "SORRY", "SOUND",
    "SOUTH", "SPACE", "SPARE", "SPEAK", "SPEED", "SPEND", "SPENT", "SPLIT",
    "SPOKE", "SPORT", "STAFF", "STAGE", "STAKE", "STAND", "START", "STATE",
    "STEAM", "STEEL", "STICK", "STILL", "STOCK", "STOOD", "STORE", "STORY",
    "STRIP", "STUCK", "STUDY", "STUFF", "STYLE", "SUITE", "SUPER", "SWEET",
    "TABLE", "TAKEN", "TASTE", "TAXES", "TEACH", "TEETH", "THANK", "THEFT",
    "THEIR", "THEME", "THERE", "THESE", "THICK", "THING", "THINK", "THIRD",
    "THOSE", "THREE", "THREW", "THROW", "TIGHT", "TIMES", "TIRED", "TITLE",
    "TODAY", "TOPIC", "TOTAL", "TOUCH", "TOUGH", "TOWER", "TRACK", "TRADE",
    "TREAT", "TRIAL", "TRIED", "TRIES", "TRUCK", "TRULY", "TRUTH", "TWICE",
    "UNDER", "UNDUE", "UNION", "UNTIL", "UPPER", "UPSET", "URBAN", "USAGE",
    "USUAL", "VALID", "VALUE", "VIDEO", "VIRUS", "VISIT", "VITAL", "VOICE",
    "WASTE", "WATCH", "WATER", "WHEEL", "WHERE", "WHICH", "WHILE", "WHITE",
    "WHOLE", "WHOSE", "WOMAN", "WOMEN", "WORRY", "WORSE", "WORST", "WORTH",
    "WOULD", "WOUND", "WRITE", "WRONG", "WROTE", "YIELD", "YOUNG", "YOUTH",
}
ALLOWED_WORDS = {w for w in ALLOWED_WORDS if len(w) == WORD_LENGTH and w.isalpha()}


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
