"""Factory pattern: turns raw JSON from the GitHub API into model objects.

Keeping this in one place means the rest of the app never touches raw JSON.
"""
from .models import Repo, User


class ModelFactory:
    @staticmethod
    def create_repo(data: dict) -> Repo:
        return Repo(
            name=data["name"],
            url=data["html_url"],
            description=data.get("description"),
            language=data.get("language"),
            stars=data.get("stargazers_count", 0),
            forks=data.get("forks_count", 0),
            updated_at=data.get("updated_at", ""),
        )

    @staticmethod
    def create_user(data: dict, repos_data: list) -> User:
        return User(
            username=data["login"],
            name=data.get("name"),
            avatar_url=data.get("avatar_url", ""),
            bio=data.get("bio"),
            profile_url=data["html_url"],
            followers=data.get("followers", 0),
            following=data.get("following", 0),
            public_repos=data.get("public_repos", 0),
            repos=[ModelFactory.create_repo(r) for r in repos_data],
        )
