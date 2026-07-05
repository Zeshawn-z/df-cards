# models.py

from constants import DEFAULT_SUIT, RANK_ORDER, SUIT_ORDER, TOTAL_CARDS
from storage import Storage


class CardRecord:

    def __init__(self):
        data = Storage.load()
        self.cards = set(data["cards"])
        self.history = data["history"]
        self.current_suit = data.get("current_suit", DEFAULT_SUIT)

    def save(self):
        Storage.save(
            self.cards,
            self.history,
            self.current_suit
        )

    def add_card(self, suit, rank):
        card = f"{suit}{rank}"

        if card in self.cards:
            return False

        self.cards.add(card)
        self.history.append(card)
        self.save()
        return True

    def add_joker(self, joker):
        if joker in self.cards:
            return False

        self.cards.add(joker)
        self.history.append(joker)
        self.save()
        return True

    def remove_card(self, card):
        if card not in self.cards:
            return False

        self.cards.remove(card)

        if card in self.history:
            self.history.remove(card)

        self.save()
        return True

    def undo(self):
        if not self.history:
            return None

        card = self.history.pop()

        if card in self.cards:
            self.cards.remove(card)

        self.save()
        return card

    def clear(self):
        self.cards.clear()
        self.history.clear()
        self.save()

    def set_current_suit(self, suit):
        self.current_suit = suit
        self.save()

    def get_current_suit(self):
        return self.current_suit

    def exists(self, card):
        return card in self.cards

    def count(self):
        return len(self.cards)

    def last_card(self):
        if not self.history:
            return None

        return self.history[-1]

    def recorded_ranks(self, suit):
        result = []

        for card in self.cards:
            if card in {"小王", "大王"}:
                continue

            if card.startswith(suit):
                result.append(card[1:])

        return sorted(result, key=lambda rank: RANK_ORDER[rank])

    def card_sort_key(self, card):
        if card == "小王":
            return (99, 1)

        if card == "大王":
            return (99, 2)

        suit = card[0]
        rank = card[1:]

        return (
            SUIT_ORDER[suit],
            RANK_ORDER[rank]
        )

    def all_cards(self):
        return sorted(self.cards, key=self.card_sort_key)

    def remaining_count(self):
        return TOTAL_CARDS - len(self.cards)