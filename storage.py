import json

from constants import DEFAULT_SUIT, SAVE_FILE


class Storage:

    @staticmethod
    def default_data():
        return {
            "cards": [],
            "history": [],
            "current_suit": DEFAULT_SUIT
        }

    @staticmethod
    def load():
        if not SAVE_FILE.exists():
            return Storage.default_data()

        try:
            with SAVE_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)

            return {
                "cards": data.get("cards", []),
                "history": data.get("history", []),
                "current_suit": data.get("current_suit", DEFAULT_SUIT)
            }
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return Storage.default_data()

    @staticmethod
    def save(cards, history, current_suit):
        data = {
            "cards": list(cards),
            "history": history,
            "current_suit": current_suit
        }

        SAVE_FILE.parent.mkdir(parents=True, exist_ok=True)

        with SAVE_FILE.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )