from typing import List

from deck import Action


class PlayContext:
    _instance = None

    def __init__(self):
        self._splitted = False
        self._can_surrender = True

    @property
    def has_splitted(self):
        return self._splitted

    @property
    def can_surrender(self):
        return self._can_surrender

    def set_splitted(self):
        self._splitted = True

    def disable_surrender(self):
        self._can_surrender = False

    def filter_actions(self, actions: List[Action]) -> Action:
        return list(filter(self._action_filter, actions))[0]

    def _action_filter(self, action: Action):
        if action is Action.SURRENDER and not self._can_surrender:
            return False
        return True

