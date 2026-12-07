from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
from dataclasses import dataclass
from typing import Any

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

WORD_LENGTH = 5
MAX_GUESSES = 6

# Curated word bank for daily puzzles and allowed guesses.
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

# Normalize words to strictly WORD_LENGTH uppercase alphabetic strings.
PUZZLE_WORDS = [w.strip().upper() for w in PUZZLE_WORDS if len(w.strip()) == WORD_LENGTH and w.strip().isalpha()]
ALLOWED_WORDS: set[str] = set(PUZZLE_WORDS) | {
    "ABOUT", "ABOVE", "ACTOR", "ACUTE", "ADMIT", "ADOPT", "ADULT", "AFTER",
    "AGAIN", "AGENT", "AGREE", "AHEAD", "ALARM", "ALBUM", "ALERT", "ALIKE",
    "ALIVE", "ALLOW", "ALONE", "ALONG", "ALTER", "AMONG", "ANGER", "ANGLE",
    "ANGRY", "APART", "ARENA", "ARGUE", "ARISE", "ARRAY", "ASIDE", "ASSET",
    "AUDIO", "AVOID", "AWARD", "AWARE", "BADLY", "BAKER", "BASES", "BASIC",
    "BASIS", "BEGAN", "BEGIN", "BEGUN", "BEING", "BELOW", "BENCH", "BILLY",
    "BIRTH", "BLACK", "BLAME", "BLIND", "BLOCK", "BLOOD", "BOARD", "BOOST",
    "BOOTH", "BOUND", "BRAIN", "BRAND", "BRASS", "BREAK", "BREED", "BRIEF",
    "BRING", "BROAD", "BROKE", "BROWN", "BUILD", "BUILT", "BUYER", "CABLE",
    "CALIF", "CARRY", "CATCH", "CAUSE", "CHAIN", "CHART", "CHASE", "CHEAP",
    "CHECK", "CHEST", "CHIEF", "CHILD", "CHINA", "CHOSE", "CIVIL", "CLAIM",
    "CLASS", "CLEAN", "CLEAR", "CLICK", "CLOCK", "CLOSE", "COACH", "COAST",
    "COULD", "COUNT", "COURT", "COVER", "CRAFT", "CRASH", "CREAM", "CRIME",
    "CROSS", "CROWD", "CROWN", "CURVE", "CYCLE", "DAILY", "DATED", "DEALT",
    "DEATH", "DEBUT", "DELAY", "DEPTH", "DOING", "DOUBT", "DOZEN", "DRAFT",
    "DRAMA", "DRAWN", "DREAM", "DRESS", "DRILL", "DRINK", "DRIVE", "DROVE",
    "DYING", "EAGER", "EARLY", "EARTH", "EIGHT", "ELITE", "EMPTY", "ENEMY",
    "ENJOY", "ENTER", "ENTRY", "EQUAL", "ERROR", "EVENT", "EVERY", "EXACT",
    "EXIST", "EXTRA", "FAITH", "FALSE", "FAULT", "FIBER", "FIELD", "FIFTH",
    "FIFTY", "FIGHT", "FINAL", "FIRST", "FIXED", "FLASH", "FLEET", "FLOOR",
    "FLUID", "FOCUS", "FORCE", "FORTH", "FORTY", "FORUM", "FOUND", "FRAME",
    "FRANK", "FRAUD", "FRESH", "FRONT", "FRUIT", "FULLY", "FUNNY", "GIANT",
    "GIVEN", "GLASS", "GLOBE", "GOING", "GRACE", "GRADE", "GRAND", "GRANT",
    "GRASS", "GREAT", "GREEN", "GROSS", "GROUP", "GROWN", "GUARD", "GUESS",
    "GUEST", "GUIDE", "HAPPY", "HARRY", "HEART", "HEAVY", "HENCE", "HENRY",
    "HORSE", "HOTEL", "HOUSE", "HUMAN", "IDEAL", "IMAGE", "INDEX", "INNER",
    "INPUT", "ISSUE", "JAPAN", "JIMMY", "JOINT", "JONES", "JUDGE", "KNOWN",
    "LABEL", "LARGE", "LASER", "LATER", "LAUGH", "LAYER", "LEARN", "LEASE",
    "LEAST", "LEAVE", "LEGAL", "LEVEL", "LEWIS", "LIGHT", "LIMIT", "LINKS",
    "LIVES", "LOCAL", "LOGIC", "LOOSE", "LOWER", "LUCKY", "LUNCH", "LYING",
    "MAGIC", "MAJOR", "MAKER", "MARCH", "MARIA", "MATCH", "MAYBE", "MAYOR",
    "MEANT", "MEDIA", "METAL", "MIGHT", "MINOR", "MINUS", "MIXED", "MODEL",
    "MONEY", "MONTH", "MORAL", "MOTOR", "MOUNT", "MOUSE", "MOUTH", "MOVIE",
    "NEEDS", "NEVER", "NEWLY", "NIGHT", "NOISE", "NORTH", "NOTED", "NOVEL",
    "NURSE", "OCCUR", "OCEAN", "OFFER", "OFTEN", "ORDER", "OTHER", "OUGHT",
    "PAINT", "PANEL", "PAPER", "PARTY", "PEACE", "PETER", "PHASE", "PHONE",
    "PHOTO", "PIECE", "PILOT", "PITCH", "PLACE", "PLAIN", "PLANE", "PLANT",
    "PLATE", "POINT", "POUND", "POWER", "PRESS", "PRICE", "PRIDE", "PRIME",
    "PRINT", "PRIOR", "PRIZE", "PROOF", "PROUD", "PROVE", "QUEEN", "QUICK",
    "QUIET", "QUITE", "RADIO", "RAISE", "RANGE", "RAPID", "RATIO", "REACH",
    "READY", "REFER", "RIGHT", "RIVAL", "RIVER", "ROBIN", "ROGER", "ROMAN",
    "ROUGH", "ROUND", "ROUTE", "ROYAL", "RURAL", "SCALE", "SCENE", "SCOPE",
    "SCORE", "SENSE", "SERVE", "SEVEN", "SHALL", "SHAPE", "SHARE", "SHARP",
    "SHEET", "SHELF", "SHELL", "SHIFT", "SHIRT", "SHOCK", "SHOOT", "SHORT",
    "SHOWN", "SIGHT", "SINCE", "SIXTH", "SIXTY", "SIZED", "SKILL", "SLEEP",
    "SLIDE", "SMALL", "SMART", "SMILE", "SMITH", "SMOKE", "SOLID", "SOLVE",
    "SORRY", "SOUND", "SOUTH", "SPACE", "SPARE", "SPEAK", "SPEED", "SPEND",
    "SPENT", "SPLIT", "SPOKE", "SPORT", "STAFF", "STAGE", "STAKE", "STAND",
    "START", "STATE", "STEAM", "STEEL", "STICK", "STILL", "STOCK", "STONE",
    "STOOD", "STORE", "STORM", "STORY", "STRIP", "STUCK", "STUDY", "STUFF",
    "STYLE", "SUGAR", "SUITE", "SUPER", "SWEET", "TABLE", "TAKEN", "TASTE",
    "TAXES", "TEACH", "TEETH", "TERRY", "TEXAS", "THANK", "THEFT", "THEIR",
    "THEME", "THERE", "THESE", "THICK", "THING", "THINK", "THIRD", "THOSE",
    "THREE", "THREW", "THROW", "TIGHT", "TIMES", "TIRED", "TITLE", "TODAY",
    "TOPIC", "TOTAL", "TOUCH", "TOUGH", "TOWER", "TRACK", "TRADE", "TRAIN",
    "TREAT", "TREND", "TRIAL", "TRIED", "TRIES", "TRUCK", "TRULY", "TRUST",
    "TRUTH", "TWICE", "UNDER", "UNDUE", "UNION", "UNITY", "UNTIL", "UPPER",
    "UPSET", "URBAN", "USAGE", "USUAL", "VALID", "VALUE", "VIDEO", "VIRUS",
    "VISIT", "VITAL", "VOICE", "WASTE", "WATCH", "WATER", "WHEEL", "WHERE",
    "WHICH", "WHILE", "WHITE", "WHOLE", "WHOSE", "WOMAN", "WOMEN", "WORLD",
    "WORRY", "WORSE", "WORST", "WORTH", "WOULD", "WOUND", "WRITE", "WRONG",
    "WROTE", "YIELD", "YOUNG", "YOUTH",
}
ALLOWED_WORDS = {w for w in ALLOWED_WORDS if len(w) == WORD_LENGTH and w.isalpha()}


@dataclass(frozen=True)
class EvaluationResult:
    guess: str
    statuses: list[str]  # "correct" | "present" | "absent"
    won: bool
    game_over: bool


def parse_date_param(raw_date: str | None) -> dt.date:
    """Parse YYYY-MM-DD or default to current UTC date."""
    if raw_date:
        try:
            return dt.date.fromisoformat(raw_date.strip())
        except ValueError:
            pass
    return dt.datetime.now(dt.timezone.utc).date()


def get_daily_puzzle(target_date: dt.date) -> tuple[int, str]:
    """Deterministically pick a puzzle number and target word for a given date."""
    epoch = dt.date(2026, 1, 1)
    puzzle_number = max(1, (target_date - epoch).days + 1)
    digest = hashlib.sha256(target_date.isoformat().encode("utf-8")).hexdigest()
    idx = int(digest, 16) % len(PUZZLE_WORDS)
    return puzzle_number, PUZZLE_WORDS[idx]


def evaluate_guess(guess: str, target: str) -> list[str]:
    """
    Evaluate a guess against target word using standard Wordle duplicate rules:
    1. Mark exact position matches ("correct").
    2. Count remaining target letters, then mark present letters ("present") or "absent".
    """
    guess = guess.upper()
    target = target.upper()
    statuses = ["absent"] * WORD_LENGTH
    remaining_counts: dict[str, int] = {}

    # Pass 1: exact matches
    for i in range(WORD_LENGTH):
        if guess[i] == target[i]:
            statuses[i] = "correct"
        else:
            ch = target[i]
            remaining_counts[ch] = remaining_counts.get(ch, 0) + 1

    # Pass 2: misplaced letters
    for i in range(WORD_LENGTH):
        if statuses[i] == "absent":
            ch = guess[i]
            if remaining_counts.get(ch, 0) > 0:
                statuses[i] = "present"
                remaining_counts[ch] -= 1

    return statuses


def build_share_grid(puzzle_number: int, rows: list[list[str]], won: bool) -> str:
    """Create a shareable emoji grid string."""
    emoji_map = {
        "correct": "🟩",
        "present": "🟨",
        "absent": "⬛",
    }
    score = f"{len(rows)}/{MAX_GUESSES}" if won else f"X/{MAX_GUESSES}"
    lines = [f"WordGrid #{puzzle_number} {score}", ""]
    for row in rows:
        lines.append("".join(emoji_map.get(cell, "⬛") for cell in row))
    return "\n".join(lines)


@app.route("/")
def index() -> str:
    return render_template(
        "index.html",
        word_length=WORD_LENGTH,
        max_guesses=MAX_GUESSES,
    )


@app.get("/api/puzzle")
def api_puzzle() -> Any:
    target_date = parse_date_param(request.args.get("date"))
    puzzle_number, _ = get_daily_puzzle(target_date)
    return jsonify({
        "date": target_date.isoformat(),
        "puzzleNumber": puzzle_number,
        "wordLength": WORD_LENGTH,
        "maxGuesses": MAX_GUESSES,
    })


@app.post("/api/evaluate")
def api_evaluate() -> Any:
    payload = request.get_json(silent=True) or {}
    raw_guess = str(payload.get("guess", "")).strip().upper()
    prior_guesses = payload.get("priorGuesses", [])
    target_date = parse_date_param(payload.get("date"))

    if not isinstance(prior_guesses, list):
        return jsonify({"error": "priorGuesses must be a list."}), 400

    if len(raw_guess) != WORD_LENGTH or not raw_guess.isalpha():
        return jsonify({"error": f"Guess must be a {WORD_LENGTH}-letter word."}), 400

    if raw_guess not in ALLOWED_WORDS:
        return jsonify({"error": "Not in word list."}), 400

    if len(prior_guesses) >= MAX_GUESSES:
        return jsonify({"error": "Maximum guesses already reached."}), 400

    puzzle_number, target_word = get_daily_puzzle(target_date)
    statuses = evaluate_guess(raw_guess, target_word)
    won = raw_guess == target_word
    updated_count = len(prior_guesses) + 1
    game_over = won or updated_count >= MAX_GUESSES

    response_data: dict[str, Any] = {
        "guess": raw_guess,
        "statuses": statuses,
        "won": won,
        "gameOver": game_over,
        "puzzleNumber": puzzle_number,
    }
    if game_over and not won:
        response_data["solution"] = target_word

    return jsonify(response_data)


@app.post("/api/share")
def api_share() -> Any:
    payload = request.get_json(silent=True) or {}
    rows = payload.get("rows", [])
    won = bool(payload.get("won", False))
    target_date = parse_date_param(payload.get("date"))

    if not isinstance(rows, list) or not rows:
        return jsonify({"error": "No rows to share."}), 400

    clean_rows: list[list[str]] = []
    for row in rows[:MAX_GUESSES]:
        if isinstance(row, list):
            clean_rows.append([str(c) for c in row[:WORD_LENGTH]])

    puzzle_number, _ = get_daily_puzzle(target_date)
    share_text = build_share_grid(puzzle_number, clean_rows, won)
    return jsonify({"shareText": share_text})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True)
