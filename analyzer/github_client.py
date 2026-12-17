"""Singleton pattern: one shared client that talks to the GitHub REST API.

Only one instance ever exists, so the HTTP session and the cache are shared
by the whole app.
"""
import os

import requests


class GitHubError(Exception):
    """Base error for anything that goes wrong talking to GitHub."""


class UserNotFoundError(GitHubError):
    pass


class RateLimitError(GitHubError):
    pass


class GitHubClient:
    BASE_URL = "https://api.github.com"
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._setup()
        return cls._instance

    def _setup(self):
        self.session = requests.Session()
        self.session.headers["Accept"] = "application/vnd.github+json"
        # Optional: a token raises the limit from 60 to 5000 requests/hour.
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        self._cache = {}

    def _get(self, path: str):
        if path in self._cache:
            return self._cache[path]
        try:
            response = self.session.get(self.BASE_URL + path, timeout=10)
        except requests.RequestException as exc:
            raise GitHubError("Could not reach GitHub. Check your internet connection.") from exc

        if response.status_code == 404:
            raise UserNotFoundError("That GitHub user does not exist.")
        if response.status_code in (403, 429):
            raise RateLimitError("GitHub rate limit reached. Try again later or set GITHUB_TOKEN.")
        if not response.ok:
            raise GitHubError(f"GitHub returned an error ({response.status_code}).")

        try:
            data = response.json()
        except ValueError as exc:
            raise GitHubError("GitHub returned an invalid response.") from exc
        self._cache[path] = data
        return data

    def get_user(self, username: str) -> dict:
        return self._get(f"/users/{username}")

    def get_repos(self, username: str) -> list:
        return self._get(f"/users/{username}/repos?per_page=100&type=owner")
