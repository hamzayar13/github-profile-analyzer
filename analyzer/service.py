"""Business logic. The web layer calls this; it never calls the API directly.

The client is passed in (dependency injection), so tests can give it a fake
client and never touch the network.
"""
import re
from collections import Counter

from .factory import ModelFactory
from .github_client import GitHubClient, GitHubError
from .sorting import SortStrategy, SortByStars

USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$")


class InvalidUsernameError(GitHubError):
    pass


class AnalyzerService:
    def __init__(self, client=None):
        self.client = client or GitHubClient()

    @staticmethod
    def validate_username(username: str) -> str:
        username = (username or "").strip()
        if not USERNAME_PATTERN.match(username):
            raise InvalidUsernameError("Please enter a valid GitHub username.")
        return username

    def get_user(self, username: str):
        username = self.validate_username(username)
        user_data = self.client.get_user(username)
        repos_data = self.client.get_repos(username)
        return ModelFactory.create_user(user_data, repos_data)

    @staticmethod
    def language_stats(repos: list) -> list:
        """Return [(language, count, percent), ...] most used first."""
        counts = Counter(r.language for r in repos if r.language)
        total = sum(counts.values())
        return [
            (lang, n, round(n * 100 / total, 1))
            for lang, n in counts.most_common()
        ]

    @staticmethod
    def total_stars(repos: list) -> int:
        return sum(r.stars for r in repos)

    @staticmethod
    def sorted_repos(repos: list, strategy: SortStrategy = None) -> list:
        return (strategy or SortByStars()).sort(repos)
