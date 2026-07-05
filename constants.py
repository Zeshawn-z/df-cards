# constants.py

from pathlib import Path
import sys

SUITS = [
    "♠",
    "♥",
    "♣",
    "♦"
]

RANKS = [
    "A",
    "2",
    "3",
    "4",
    "5",
    "6",
    "7",
    "8",
    "9",
    "10",
    "J",
    "Q",
    "K"
]

JOKERS = [
    "小王",
    "大王"
]

TOTAL_CARDS = 54
DEFAULT_SUIT = "♠"
APP_NAME = "三角洲行动卡牌收集速查"


if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent

SAVE_FILE = APP_DIR / "cards.json"

SUIT_ORDER = {
    "♠": 0,
    "♥": 1,
    "♣": 2,
    "♦": 3
}

RANK_ORDER = {
    "A": 1,
    "2": 2,
    "3": 3,
    "4": 4,
    "5": 5,
    "6": 6,
    "7": 7,
    "8": 8,
    "9": 9,
    "10": 10,
    "J": 11,
    "Q": 12,
    "K": 13
}