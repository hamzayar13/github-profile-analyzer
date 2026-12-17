import pytest

from analyzer.factory import ModelFactory
from analyzer.github_client import GitHubClient, GitHubError, UserNotFoundError
from analyzer.service import AnalyzerService, InvalidUsernameError
from analyzer.sorting import SortByForks, SortByName, SortByStars, SortByUpdated, get_strategy
from tests.conftest import REPOS_JSON, USER_JSON


# ---------- Factory ----------
def test_factory_creates_user_with_repos():
    user = ModelFactory.create_user(USER_JSON, REPOS_JSON)
    assert user.username == "alice"
    assert user.followers == 10
    assert len(user.repos) == 4
    assert user.repos[1].stars == 50


# ---------- Strategy ----------
@pytest.fixture
def repos():
    return [ModelFactory.create_repo(r) for r in REPOS_JSON]


def names(repos):
    return [r.name for r in repos]


def test_sort_by_stars(repos):
    assert names(SortByStars().sort(repos)) == ["Alpha", "beta", "notes", "gamma"]


def test_sort_by_forks(repos):
    assert names(SortByForks().sort(repos))[0] == "beta"


def test_sort_by_updated(repos):
    assert names(SortByUpdated().sort(repos)) == ["gamma", "beta", "Alpha", "notes"]


def test_sort_by_name_ignores_case(repos):
    assert names(SortByName().sort(repos)) == ["Alpha", "beta", "gamma", "notes"]


def test_unknown_strategy_falls_back_to_stars():
    assert isinstance(get_strategy("nonsense"), SortByStars)


# ---------- Singleton ----------
def test_client_is_singleton():
    assert GitHubClient() is GitHubClient()


# ---------- Service ----------
def test_service_get_user(fake_client):
    user = AnalyzerService(fake_client).get_user("  alice ")
    assert user.name == "Alice Dev"


def test_service_unknown_user(fake_client):
    with pytest.raises(UserNotFoundError):
        AnalyzerService(fake_client).get_user("bob")


@pytest.mark.parametrize("bad", ["", "   ", "-abc", "abc-", "a--b", "has space", "x" * 40, "../etc"])
def test_invalid_usernames_rejected(bad):
    with pytest.raises(InvalidUsernameError):
        AnalyzerService.validate_username(bad)


def test_language_stats(repos):
    stats = AnalyzerService.language_stats(repos)
    assert stats[0] == ("Python", 2, 66.7)
    assert stats[1] == ("JavaScript", 1, 33.3)


def test_language_stats_empty():
    assert AnalyzerService.language_stats([]) == []


def test_total_stars(repos):
    assert AnalyzerService.total_stars(repos) == 56


def test_client_handles_invalid_json():
    client = GitHubClient()

    class InvalidJsonResponse:
        status_code = 200
        ok = True

        def json(self):
            raise ValueError("not json")

    class InvalidJsonSession:
        def get(self, url, timeout):
            return InvalidJsonResponse()

    client._cache = {}
    client.session = InvalidJsonSession()

    with pytest.raises(GitHubError, match="invalid response"):
        client.get_user("alice")
