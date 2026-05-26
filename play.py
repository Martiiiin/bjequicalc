from typing import Optional, List

from basicstrategy import BasicStrategy
from context import PlayContext
from deck import Card, MultiDeck, Action, Rank
from hand import Hand


class BranchResult:
    def __init__(self, risk: int, surrendered: Optional[bool] = False,
                 splited: Optional[bool] = False,
                 final_value: Optional[bool] = None,
                 has_blackjack: Optional[bool] = False):
        self._risk = risk
        self._surrendered = surrendered
        self._splitted = splited
        self._final_value = final_value
        self._has_blackjack = has_blackjack

    @property
    def risk(self):
        return self._risk

    @property
    def has_surrendered(self):
        return self._surrendered

    @property
    def has_splitted(self):
        return self._splitted

    @property
    def final_value(self):
        return self._final_value

    @property
    def has_blackjack(self):
        return self._has_blackjack


class Play:
    def __init__(self):
        self._branch_results: List[BranchResult] = []

    def add_branch_result(self, result: BranchResult):
        self._branch_results.append(result)

    def evaluate(self, house_hand: Hand) -> float:
        profit = 0
        for result in self._branch_results:
            if result.has_surrendered:
                profit -= 0.5 * result.risk
                continue

            if house_hand.is_blackjack():
                if not result.has_blackjack:
                    profit -= result.risk
                continue

            if result.has_blackjack:
                profit += result.risk * 1.5
                continue

            if result.final_value > 21:
                profit -= result.risk
                continue

            if house_hand.value > 21:
                profit += result.risk
                continue

            if result.final_value > house_hand.value:
                profit += result.risk
                continue

            if result.final_value == house_hand.value:
                continue

            if result.final_value < house_hand.value:
                profit -= result.risk

        return profit


class ResultTracker:
    def __init__(self, deck: MultiDeck):
        self._total_profit = 0
        self._nplays_evaluated = 0
        self._deck = deck
        self._current_play: Play = Play()
        self._ev = 0

    def add_branch_result(self, branch_result: BranchResult):
        self._current_play.add_branch_result(branch_result)

    def evaluate_play(self, house_hand: Hand):
        self._total_profit += self._current_play.evaluate(house_hand)
        self._nplays_evaluated += 1
        self._ev = self._total_profit / self._nplays_evaluated
        self._current_play = Play()

    @property
    def ev(self):
        return self._ev

    def __str__(self):
        return 'cummulated_profit: {}, nplays: {}, ev: {}'\
            .format(self._total_profit, self._nplays_evaluated, self._total_profit / self._nplays_evaluated)


class Branch:
    def __init__(self, basic_strategy: BasicStrategy,
                 deck: MultiDeck,
                 risk: int,
                 house_card: Card,
                 initial_hand: Optional[Hand],
                 result_tracker: ResultTracker,
                 context: Optional[PlayContext] = None):
        self._basic_strategy = basic_strategy
        self._deck = deck
        self._risk = risk
        self._hand = initial_hand
        self._house_card = house_card
        self._result_tracker = result_tracker

        self._context = context if context is not None else PlayContext()

    def get_hand_value(self):
        return self._hand.value

    def hand_is_natural(self):
        return self._hand.is_blackjack() and not self._context.has_splitted

    def reset(self):
        self._hand.reset()
        self._context = PlayContext()

    def play(self):
        if self._hand is None:
            self._hand = Hand(self._deck.pop_next_card(), self._deck.pop_next_card())
        if self._hand.ncards == 1:
            if self._context.has_splitted and self._hand.value == 11:
                card = self._deck.pop_next_card()
                self._hand.add_card(card)
                if card.rank is not Rank.A:
                    result = BranchResult(self._risk, splited=True, final_value=self._hand.value,
                                          has_blackjack=self.hand_is_natural())
                    self._result_tracker.add_branch_result(result)
                    return
            else:
                self._hand.add_card(self._deck.pop_next_card())

        basic_strategy_actions = self._basic_strategy.get_actions(self._hand, self._house_card)
        action = self._context.filter_actions(basic_strategy_actions)

        if action is Action.SURRENDER:
            result = BranchResult(self._risk, surrendered=True)
            self._result_tracker.add_branch_result(result)
            return

        self._context.disable_surrender()
        if action is Action.STAND:
            result = BranchResult(self._risk, splited=self._context.has_splitted, final_value=self._hand.value,
                                  has_blackjack=self.hand_is_natural())
            self._result_tracker.add_branch_result(result)
            return

        if action is Action.DOUBLE:
            self._risk *= 2
            self._hand.add_card(self._deck.pop_next_card())
            result = BranchResult(self._risk, splited=self._context.has_splitted, final_value=self._hand.value)
            self._result_tracker.add_branch_result(result)
            return

        if action is Action.HIT:
            self._hand.add_card(self._deck.pop_next_card())
            if self._hand.value > 21:
                result = BranchResult(self._risk, splited=self._context.has_splitted, final_value=self._hand.value)
                self._result_tracker.add_branch_result(result)
                return
            self.play()

        if action is Action.SPLIT:
            self._context.set_splitted()
            branch = Branch(self._basic_strategy, self._deck, self._risk, self._house_card,
                            self._hand.split(), self._result_tracker, self._context)
            self.play()
            branch.play()
