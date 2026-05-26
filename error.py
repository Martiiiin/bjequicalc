class Error(Exception):
    def __init__(self, message: str):
        self._message = message

    def __str__(self):
        return self._message


class EmptyDeck(Error):
    def __init__(self):
        super().__init__('The deck is empty')


class NonPairSplit(Error):
    def __init__(self, message: str):
        super().__init__('Attempted to split a non pair hand: {}'.format(message))


class HandNotAPair(Error):
    def __init__(self, message: str):
        super().__init__('Hand is not a pair: {}'.format(message))
