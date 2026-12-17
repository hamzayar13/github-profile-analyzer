"""Strategy pattern: different, interchangeable ways to sort repositories.

To add a new sort order, write one new class. Nothing else needs to change
(Open/Closed Principle).
"""
from abc import ABC, abstractmethod


class SortStrategy(ABC):
    label = ""

    @abstractmethod
    def sort(self, repos: list) -> list:
        ...


class SortByStars(SortStrategy):
    label = "Most stars"

    def sort(self, repos):
        return sorted(repos, key=lambda r: r.stars, reverse=True)


class SortByForks(SortStrategy):
    label = "Most forks"

    def sort(self, repos):
        return sorted(repos, key=lambda r: r.forks, reverse=True)


class SortByUpdated(SortStrategy):
    label = "Recently updated"

    def sort(self, repos):
        return sorted(repos, key=lambda r: r.updated_at, reverse=True)


class SortByName(SortStrategy):
    label = "Name (A-Z)"

    def sort(self, repos):
        return sorted(repos, key=lambda r: r.name.lower())


# Registry used by the web layer: URL value -> strategy object
STRATEGIES = {
    "stars": SortByStars(),
    "forks": SortByForks(),
    "updated": SortByUpdated(),
    "name": SortByName(),
}


def get_strategy(key: str) -> SortStrategy:
    """Return the strategy for a key, falling back to 'stars'."""
    return STRATEGIES.get(key, STRATEGIES["stars"])
