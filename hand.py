from typing import Set

from deck import Card, Rank
from error import NonPairSplit, HandNotAPair


class Hand:
    def __init__(self, *cards: Card):
        self._cards = [*cards]
        self._original_cards = [*cards]

        self._values = self._get_values()
        self._value = self._get_value()
        self._value_hard_part = self._get_value_hard_part()
        self._blackjack = self._is_blackjack()
        self._pair = self._is_pair()
        self._ncards = self._get_ncards()

    @property
    def values(self):
        return self._values

    @property
    def value(self):
        return self._value

    @property
    def value_hard_part(self):
        return self._value_hard_part

    @property
    def ncards(self):
        return self._ncards

    def is_pair(self):
        return self._pair

    def is_blackjack(self):
        return self._blackjack

    def split(self):
        if not self._is_pair():
            raise NonPairSplit(str(self))

        other = Hand(self._cards.pop())
        self._set_properties()

        return other

    def get_pair_rank(self) -> Rank:
        if not self._is_pair:
            raise HandNotAPair(str(self))
        return self._cards[0].rank

    def _get_values(self) -> Set[int]:
        non_ace_cards = list(filter(lambda c: c.rank is not Rank.A, self._cards))
        ace_cards = list(filter(lambda c: c.rank is Rank.A, self._cards))
        non_ace_cards_value = sum(map(lambda c: c.rank.hard_value, non_ace_cards))

        num_ace_cards = len(ace_cards)

        if num_ace_cards == 0:
            return {non_ace_cards_value}

        if num_ace_cards == 1:
            max_value = 11 + non_ace_cards_value
            min_value = 1 + non_ace_cards_value
        else:
            min_value = num_ace_cards + non_ace_cards_value
            max_value = min_value + 10

        values = {min_value}
        if max_value <= 21:
            values.add(max_value)
        return values

    def _get_value(self):
        values = self._values
        if len(values) > 1:
            min_value, max_value = values
            return max_value if max_value <= 21 else min_value
        return list(values)[0]

    def _get_value_hard_part(self):
        ranks_hard_values = list(map(lambda c: c.rank.hard_value, self._cards))
        if 1 in ranks_hard_values:
            ranks_hard_values.remove(1)
        return sum(ranks_hard_values)

    def _is_pair(self):
        if len(self._cards) != 2:
            return False

        if self._cards[0].rank is self._cards[1].rank:
            return True

        return self._cards[0].rank.blackjack_value == self._cards[1].rank.blackjack_value

    def _is_blackjack(self):
        if len(self._cards) != 2:
            return False
        card_0 = self._cards[0]
        card_1 = self._cards[1]

        return (card_0.rank is Rank.A and card_1.rank.blackjack_value[0] == 10
                or card_0.rank.blackjack_value[0] == 10 and card_1.rank is Rank.A)

    def _get_ncards(self):
        return len(self._cards)

    def _set_properties(self):
        self._values = self._get_values()
        self._value = self._get_value()
        self._value_hard_part = self._get_value_hard_part()
        self._pair = self._is_pair()
        self._blackjack = self._is_blackjack()
        self._ncards = self._get_ncards()

    def add_card(self, card: Card):
        self._cards.append(card)
        self._set_properties()

    def reset(self):
        self._cards = [*self._original_cards]
        self._set_properties()

    def __str__(self):
        return ''.join(list(map(lambda card: str(card), self._cards)))
