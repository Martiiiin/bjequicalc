import numpy as np
import matplotlib.pyplot as plt

from basicstrategy import BasicStrategy
from deck import MultiDeck, Card, Color, Rank
from hand import Hand
from play import Branch, ResultTracker


def get_ev(min_bet: int = 1, spread: int = 10, deckpen: float = 1):
    basicStrategy = BasicStrategy()
    deck = MultiDeck(6)
    result_tracker = ResultTracker(deck)
    deck.shuffle()
    for i in range(500000):
        if deck.ndecks_remaining < 6 - deckpen:
            deck.clean_and_shuffle()

        risk = min_bet
        if deck.true_count > 1.5:
            risk = min_bet * spread

        player_hand = Hand(deck.pop_next_card(), deck.pop_next_card())

        deck.pop_next_card()
        deck.pop_next_card()
        deck.pop_next_card()
        deck.pop_next_card()
        deck.pop_next_card()
        deck.pop_next_card()

        house_card = deck.pop_next_card()
        house_hand = Hand(house_card)

        branch = Branch(basicStrategy, deck, risk, house_card, player_hand, result_tracker)

        branch.play()

        while house_hand.value < 17:
            house_next_card = deck.pop_next_card()
            house_hand.add_card(house_next_card)

        result_tracker.evaluate_play(house_hand)

        if i % 1000 == 0:
            print(result_tracker)

    print(result_tracker)

    return result_tracker.ev


# spreads = np.arange(0, 20, 0.5)
# zeros = np.zeros(len(spreads))
# evs = []

ev = get_ev(min_bet=5, spread=6, deckpen=4)
#
# for spr in spreads:
#     ev = get_ev(min_bet=5, spread=spr, deckpen=1.5)
#     evs.append(ev)
#     print('spread: {}, ev: {}'.format(spr, ev))

# plt.plot(spreads, np.array(evs), spreads, zeros)
# plt.show()


def test_blackjack_density_with_count():
    deck_high_count = MultiDeck(6, initial_true_count=1)
    deck_low_count = MultiDeck(6, initial_true_count=0)
    deck_high_count.shuffle()
    deck_low_count.shuffle()
    nblackjacks_per_count_range = [0, 0]
    epochs = 100000
    for i in range(epochs):
        deck_high_count.clean_and_shuffle()
        deck_low_count.clean_and_shuffle()

        hand_high = Hand(deck_high_count.pop_next_card(), deck_high_count.pop_next_card())
        hand_low = Hand(deck_low_count.pop_next_card(), deck_low_count.pop_next_card())

        if hand_high.is_blackjack():
            nblackjacks_per_count_range[0] += 1

        if hand_low.is_blackjack():
            nblackjacks_per_count_range[1] += 1

    print('nblackjacks with positive count: {} ({}%)'
          .format(nblackjacks_per_count_range[0], nblackjacks_per_count_range[0] / epochs * 100))

    print('nblackjacks with negative count: {} ({}%)'
          .format(nblackjacks_per_count_range[1], nblackjacks_per_count_range[1] / epochs * 100))


# test_blackjack_density_with_count()


def test_ev_TT_stand_vs_split():
    # Change basic strategy to split tens
    deck = MultiDeck(6)
    basic_strategy = BasicStrategy()
    result_tracker = ResultTracker(deck)

    for i in range(10000):
        deck.clean_and_shuffle()

        player_card_0 = deck.pop_one_of_kind(Card(Rank.SEVEN, Color.CLUBS))
        player_card_1 = deck.pop_one_of_kind(Card(Rank.FOUR, Color.CLUBS))
        player_hand = Hand(player_card_0, player_card_1)

        house_card = deck.pop_one_of_kind(Card(Rank.A, Color.CLUBS))
        house_hand = Hand(house_card)

        branch = Branch(basic_strategy, deck, 1, house_card, player_hand, result_tracker)
        branch.play()

        while house_hand.value < 17:
            house_hand.add_card(deck.pop_next_card())

        result_tracker.evaluate_play(house_hand)

        if i % 100 == 0:
            print(result_tracker)

    print(result_tracker)


# test_ev_TT_stand_vs_split()
