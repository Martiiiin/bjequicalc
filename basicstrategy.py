from typing import List, Dict

from deck import Action, Rank, Card
from hand import Hand


class TemplateForScenario:
    def __init__(self, actions: List[Action]):
        self._template = {k: actions for k in Rank}

    def with_exception(self, house_card_rank: Rank, actions: List[Action]):
        if house_card_rank.value[0] == 10:
            self._template[Rank.T] = actions
            self._template[Rank.J] = actions
            self._template[Rank.Q] = actions
            self._template[Rank.K] = actions
        else:
            self._template[house_card_rank] = actions
        return self

    def get(self) -> Dict[Rank, List[Action]]:
        return self._template


HIT = [Action.HIT]
STAND = [Action.STAND]
DOUBLE_HIT = [Action.DOUBLE, Action.HIT]
DOUBLE_STAND = [Action.DOUBLE, Action.STAND]
SPLIT = [Action.SPLIT]
SURRENDER_HIT = [Action.SURRENDER, Action.HIT]


class BasicStrategy:
    VALUES_ALLOWED_FOR_DOUBLE = {9, 10, 11}

    def __init__(self):
        self._hard_totals = {
            8: TemplateForScenario(HIT).get(),
            9: (TemplateForScenario(HIT)
                .with_exception(Rank.THREE, DOUBLE_HIT)
                .with_exception(Rank.FOUR, DOUBLE_HIT)
                .with_exception(Rank.FIVE, DOUBLE_HIT)
                .with_exception(Rank.SIX, DOUBLE_HIT).get()),
            10: (TemplateForScenario(DOUBLE_HIT)
                 .with_exception(Rank.T, HIT)
                 .with_exception(Rank.A, HIT).get()),
            11: (TemplateForScenario(DOUBLE_HIT)
                 .with_exception(Rank.A, HIT).get()),
            12: (TemplateForScenario(HIT)
                 .with_exception(Rank.FOUR, STAND)
                 .with_exception(Rank.FIVE, STAND)
                 .with_exception(Rank.SIX, STAND).get()),
            13: (TemplateForScenario(HIT)
                 .with_exception(Rank.TWO, STAND)
                 .with_exception(Rank.THREE, STAND)
                 .with_exception(Rank.FOUR, STAND)
                 .with_exception(Rank.FIVE, STAND)
                 .with_exception(Rank.SIX, STAND).get()),
            14: (TemplateForScenario(HIT)
                 .with_exception(Rank.TWO, STAND)
                 .with_exception(Rank.THREE, STAND)
                 .with_exception(Rank.FOUR, STAND)
                 .with_exception(Rank.FIVE, STAND)
                 .with_exception(Rank.SIX, STAND).get()),
            15: (TemplateForScenario(HIT)
                 .with_exception(Rank.TWO, STAND)
                 .with_exception(Rank.THREE, STAND)
                 .with_exception(Rank.FOUR, STAND)
                 .with_exception(Rank.FIVE, STAND)
                 .with_exception(Rank.SIX, STAND)
                 .with_exception(Rank.T, SURRENDER_HIT).get()),
            16: (TemplateForScenario(HIT)
                 .with_exception(Rank.TWO, STAND)
                 .with_exception(Rank.THREE, STAND)
                 .with_exception(Rank.FOUR, STAND)
                 .with_exception(Rank.FIVE, STAND)
                 .with_exception(Rank.SIX, STAND)
                 .with_exception(Rank.NINE, SURRENDER_HIT)
                 .with_exception(Rank.T, SURRENDER_HIT)
                 .with_exception(Rank.A, HIT).get()),
            17: TemplateForScenario(STAND).get()
        }

        self._soft_totals = {
            2: (TemplateForScenario(HIT)
                .with_exception(Rank.FIVE, DOUBLE_HIT)
                .with_exception(Rank.SIX, DOUBLE_HIT).get()),
            3: (TemplateForScenario(HIT)
                .with_exception(Rank.FIVE, DOUBLE_HIT)
                .with_exception(Rank.SIX, DOUBLE_HIT).get()),
            4: (TemplateForScenario(HIT)
                .with_exception(Rank.FOUR, DOUBLE_HIT)
                .with_exception(Rank.FIVE, DOUBLE_HIT)
                .with_exception(Rank.SIX, DOUBLE_HIT).get()),
            5: (TemplateForScenario(HIT)
                .with_exception(Rank.FOUR, DOUBLE_HIT)
                .with_exception(Rank.FIVE, DOUBLE_HIT)
                .with_exception(Rank.SIX, DOUBLE_HIT).get()),
            6: (TemplateForScenario(HIT)
                .with_exception(Rank.THREE, DOUBLE_HIT)
                .with_exception(Rank.FOUR, DOUBLE_HIT)
                .with_exception(Rank.FIVE, DOUBLE_HIT)
                .with_exception(Rank.SIX, DOUBLE_HIT).get()),
            7: (TemplateForScenario(DOUBLE_STAND)
                .with_exception(Rank.SEVEN, STAND)
                .with_exception(Rank.EIGHT, STAND)
                .with_exception(Rank.NINE, HIT)
                .with_exception(Rank.T, HIT)
                .with_exception(Rank.A, HIT).get()),
            8: (TemplateForScenario(STAND)
                .with_exception(Rank.SIX, DOUBLE_STAND).get()),
            9: TemplateForScenario(STAND).get()
        }

        self._splits = {
            Rank.TWO: (TemplateForScenario(SPLIT)
                       .with_exception(Rank.EIGHT, self.lookup_hard_totals(4, Rank.EIGHT))
                       .with_exception(Rank.NINE, self.lookup_hard_totals(4, Rank.NINE))
                       .with_exception(Rank.T, self.lookup_hard_totals(4, Rank.T))
                       .with_exception(Rank.A, self.lookup_hard_totals(4, Rank.A)).get()),
            Rank.THREE: (TemplateForScenario(SPLIT)
                         .with_exception(Rank.EIGHT, self.lookup_hard_totals(6, Rank.EIGHT))
                         .with_exception(Rank.NINE, self.lookup_hard_totals(6, Rank.NINE))
                         .with_exception(Rank.T, self.lookup_hard_totals(6, Rank.T))
                         .with_exception(Rank.A, self.lookup_hard_totals(6, Rank.A)).get()),
            Rank.FOUR: (TemplateForScenario(HIT)
                        .with_exception(Rank.FIVE, SPLIT)
                        .with_exception(Rank.SIX, SPLIT).get()),
            Rank.FIVE: TemplateForScenario(HIT).get(),
            Rank.SIX: (TemplateForScenario(SPLIT)
                       .with_exception(Rank.SEVEN, self.lookup_hard_totals(12, Rank.SEVEN))
                       .with_exception(Rank.EIGHT, self.lookup_hard_totals(12, Rank.EIGHT))
                       .with_exception(Rank.NINE, self.lookup_hard_totals(12, Rank.NINE))
                       .with_exception(Rank.T, self.lookup_hard_totals(12, Rank.T))
                       .with_exception(Rank.A, self.lookup_hard_totals(12, Rank.A)).get()),
            Rank.SEVEN: (TemplateForScenario(SPLIT)
                         .with_exception(Rank.EIGHT, self.lookup_hard_totals(14, Rank.EIGHT))
                         .with_exception(Rank.NINE, self.lookup_hard_totals(14, Rank.NINE))
                         .with_exception(Rank.T, self.lookup_hard_totals(14, Rank.T))
                         .with_exception(Rank.A, self.lookup_hard_totals(14, Rank.A)).get()),
            Rank.EIGHT: (TemplateForScenario(SPLIT)
                         .with_exception(Rank.T, self.lookup_hard_totals(16, Rank.T))
                         .with_exception(Rank.A, self.lookup_hard_totals(16, Rank.A)).get()),
            Rank.NINE: (TemplateForScenario(SPLIT)
                        .with_exception(Rank.SEVEN, self.lookup_hard_totals(18, Rank.SEVEN))
                        .with_exception(Rank.T, self.lookup_hard_totals(18, Rank.T))
                        .with_exception(Rank.A, self.lookup_hard_totals(18, Rank.A)).get()),
            Rank.T: TemplateForScenario(STAND).get(),
            Rank.A: TemplateForScenario(SPLIT).get()
        }

    def lookup_hard_totals(self, hand_value: int, house_card_rank: Rank) -> List[Action]:
        if hand_value > 17:
            return self._hard_totals[17][house_card_rank]
        if hand_value < 8:
            return self._hard_totals[8][house_card_rank]

        return self._hard_totals[hand_value][house_card_rank]

    def lookup_soft_totals(self, hand_hard_value: int, house_card_rank: Rank):
        if hand_hard_value > 9:
            return self._soft_totals[9][house_card_rank]

        return self._soft_totals[hand_hard_value][house_card_rank]

    def lookup_splits(self, player_card_rank: Rank, house_card_rank: Rank):
        if player_card_rank.blackjack_value[0] == 10:
            return self._splits[Rank.T][house_card_rank]
        return self._splits[player_card_rank][house_card_rank]

    def get_actions(self, player_hand: Hand, house_card: Card):
        if player_hand.is_pair():
            unfiltered_actions = self.lookup_splits(player_hand.get_pair_rank(), house_card.rank)
        else:
            if len(player_hand.values) == 1:
                unfiltered_actions = self.lookup_hard_totals(list(player_hand.values)[0], house_card.rank)
            else:
                unfiltered_actions = self.lookup_soft_totals(player_hand.value_hard_part, house_card.rank)

        filtered_actions = list(
            filter(lambda action: self._filter_action(action, player_hand), unfiltered_actions))

        return filtered_actions

    def _filter_action(self, action: Action, player_hand: Hand) -> bool:
        if action is Action.DOUBLE and self.VALUES_ALLOWED_FOR_DOUBLE.isdisjoint(player_hand.values):
            return False
        return True


