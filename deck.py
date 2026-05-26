from enum import Enum
from typing import List

import numpy as np

from error import EmptyDeck, Error


class Color(Enum):
    SPADES = 's'
    HEARTS = 'h'
    CLUBS = 'c'
    DIAMONDS = 'd'

    def __str__(self):
        return self.value

    @staticmethod
    def from_string(s: str):
        for c in Color:
            if c.value == s:
                return c
        raise ValueError('"{}" cannot be parsed to a color'.format(s))


class Rank(Enum):
    TWO = (2,)
    THREE = (3,)
    FOUR = (4,)
    FIVE = (5,)
    SIX = (6,)
    SEVEN = (7,)
    EIGHT = (8,)
    NINE = (9,)
    T = (10,)
    J = (11,)
    Q = (12,)
    K = (13,)
    A = (1, 14)

    def __str__(self):
        if self.value[0] >= 10:
            return self.name
        elif self is Rank.A:
            return 'A'
        return str(self.value[0])

    @property
    def blackjack_value(self):
        if self is Rank.A:
            return 1, 11
        if self.value[0] >= 10:
            return 10,
        return self.value

    @property
    def hard_value(self):
        return self.blackjack_value[0]

    @staticmethod
    def from_integer(rank: int):
        for r in Rank:
            if rank in r.value:
                return r
        raise ValueError('"{}" is not a valid rank'.format(rank))


class Action(Enum):
    STAND = 'S'
    HIT = 'H'
    DOUBLE = 'D'
    SPLIT = 'Spl'
    SURRENDER = 'Surr'

    def __str__(self):
        return self.value


class Card:
    def __init__(self, rank: Rank, color: Color):
        self._rank = rank
        self._color = color

    @property
    def rank(self):
        return self._rank

    @property
    def color(self):
        return self._color

    @property
    def is_high(self):
        return self._rank.blackjack_value[0] == 10 or self._rank is Rank.A

    def __str__(self):
        return str(self._rank) + str(self._color)

    def __eq__(self, other):
        if not isinstance(self, Card):
            return False
        return self._rank is other.rank and self._color is other.color


class CardNotPresent(Error):
    def __init__(self, card: Card):
        super().__init__('Card {} is not in the deck'.format(card))


class MultiDeck:
    def __init__(self, ndecks: int, initial_true_count: float = 0):
        self._cards: np.ndarray = np.array([])
        self._cards_dealt = []
        self._ndecks = ndecks
        self._initial_ndecks_remaining = ndecks
        self._ndecks_remaining = self._initial_ndecks_remaining
        self._initial_running_count = 0
        self._running_count = self._initial_running_count
        self._build()
        if initial_true_count != 0:
            self._force_true_count(initial_true_count)

    @property
    def true_count(self):
        return self._true_count

    @property
    def ndecks_remaining(self):
        return self._ndecks_remaining

    def shuffle(self):
        np.random.shuffle(self._cards)

    def add_cards(self, cards: List[Card]):
        self._cards = np.concatenate((self._cards, cards))

    def pop_next_card(self) -> Card:
        if len(self._cards) == 0:
            raise EmptyDeck()
        picked, self._cards = self._cards[0], self._cards[1:]
        self._cards_dealt.append(picked)
        self._update_count(picked)
        return picked

    def peak_next_card(self) -> Card:
        if len(self._cards) == 0:
            raise EmptyDeck()
        return self._cards[0]

    def pop_one_of_kind(self, card: Card) -> Card:
        for i in range(len(self._cards)):
            if self._cards[i] == card:
                picked_card = self._cards[i]

                self._remove_card_at_index(i)

                self._cards_dealt.append(picked_card)
                self._update_count(picked_card)
                return picked_card
        raise CardNotPresent(card)

    def _remove_card_at_index(self, i: int):
        not_last_index = i < len(self._cards) - 1
        if not_last_index:
            self._cards = np.concatenate((self._cards[:i], self._cards[i + 1:]))
        else:
            self._cards = self._cards[:i]

    def _force_true_count(self, target_count: float):
        if target_count > self._true_count:
            i = 0
            while self._true_count < target_count:
                if not self._cards[i].is_high:
                    self._update_count(self._cards[i])
                    self._remove_card_at_index(i)
                i += 1
            self._initial_running_count = self._running_count
            self._initial_ndecks_remaining = self._ndecks_remaining
            return
        if target_count < self._true_count:
            i = 0
            while self._true_count > target_count:
                if self._cards[i].is_high:
                    self._update_count(self._cards[i])
                    self._remove_card_at_index(i)
                i += 1
            self._initial_running_count = self._running_count
            self._initial_ndecks_remaining = self._ndecks_remaining

    def clean_and_shuffle(self):
        self.add_cards(self._cards_dealt)
        self._cards_dealt = []
        self.shuffle()
        self.reset_count()

    def reset_count(self):
        self._running_count = self._initial_running_count
        self._update_true_count()

    def _update_count(self, card: Card):
        if card.rank is Rank.A or card.rank.blackjack_value[0] == 10:
            self._running_count -= 1
        elif card.rank.blackjack_value[0] <= 6:
            self._running_count += 1
        self._update_true_count()

    def _update_true_count(self):
        self._ndecks_remaining = len(self._cards) / 52
        self._true_count = self._running_count / self._ndecks_remaining

    def _build(self):
        cards = []
        for i in range(self._ndecks):
            for color in Color:
                for rank in Rank:
                    cards.append(Card(rank, color))
        self._cards = np.array(cards)
        self._update_true_count()

    def __str__(self):
        return ', '.join(map(lambda c: str(c), self._cards))
