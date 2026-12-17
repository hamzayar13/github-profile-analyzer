"""Data classes that represent GitHub objects inside our app."""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Repo:
    name: str
    url: str
    description: Optional[str]
    language: Optional[str]
    stars: int
    forks: int
    updated_at: str  # ISO date string, e.g. "2025-01-31T10:00:00Z"


@dataclass
class User:
    username: str
    name: Optional[str]
    avatar_url: str
    bio: Optional[str]
    profile_url: str
    followers: int
    following: int
    public_repos: int
    repos: list = field(default_factory=list)  # list of Repo
