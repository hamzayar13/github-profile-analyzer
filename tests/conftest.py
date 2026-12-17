import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analyzer.github_client import UserNotFoundError  # noqa: E402

USER_JSON = {
    "login": "alice",
    "name": "Alice Dev",
    "avatar_url": "https://example.com/a.png",
    "bio": "I write code",
    "html_url": "https://github.com/alice",
    "followers": 10,
    "following": 2,
    "public_repos": 3,
}

REPOS_JSON = [
    {"name": "beta", "html_url": "u1", "description": "B", "language": "Python",
     "stargazers_count": 5, "forks_count": 9, "updated_at": "2025-03-01T00:00:00Z"},
    {"name": "Alpha", "html_url": "u2", "description": None, "language": "Python",
     "stargazers_count": 50, "forks_count": 1, "updated_at": "2024-01-01T00:00:00Z"},
    {"name": "gamma", "html_url": "u3", "description": "G", "language": "JavaScript",
     "stargazers_count": 0, "forks_count": 0, "updated_at": "2025-06-01T00:00:00Z"},
    {"name": "notes", "html_url": "u4", "description": None, "language": None,
     "stargazers_count": 1, "forks_count": 0, "updated_at": "2023-01-01T00:00:00Z"},
]


class FakeClient:
    """Stands in for GitHubClient so tests never call the real API."""

    def get_user(self, username):
        if username != "alice":
            raise UserNotFoundError("That GitHub user does not exist.")
        return USER_JSON

    def get_repos(self, username):
        return REPOS_JSON


@pytest.fixture
def fake_client():
    return FakeClient()
