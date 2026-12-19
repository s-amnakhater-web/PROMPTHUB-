from abc import ABC, abstractmethod


class SortStrategy(ABC):

    @abstractmethod
    def order_by(self):
        pass


class NewestStrategy(SortStrategy):

    def order_by(self):
        return "p.id DESC"


class OldestStrategy(SortStrategy):

    def order_by(self):
        return "p.id ASC"


class TitleStrategy(SortStrategy):

    def order_by(self):
        return "p.title COLLATE NOCASE ASC"


class HighestRatedStrategy(SortStrategy):

    def order_by(self):
        return "average_rating DESC, p.id DESC"


class SortContext:

    def __init__(self, strategy):
        self.strategy = strategy

    def order_by(self):
        return self.strategy.order_by()


def get_sort_strategy(name):

    strategies = {
        "newest": NewestStrategy,
        "oldest": OldestStrategy,
        "title": TitleStrategy,
        "highest": HighestRatedStrategy
    }

    return strategies.get(name, NewestStrategy)()
