import pytest

from analyzer.service import AnalyzerService
from app import create_app


@pytest.fixture
def client(fake_client):
    app = create_app(AnalyzerService(fake_client))
    app.config["TESTING"] = True
    return app.test_client()


def test_home_page(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Analyze any GitHub profile" in res.data


def test_search_redirects_to_profile(client):
    res = client.get("/search?username=alice")
    assert res.status_code == 302
    assert res.headers["Location"].endswith("/user/alice")


def test_empty_search_goes_home(client):
    res = client.get("/search?username=")
    assert res.headers["Location"].endswith("/")


def test_profile_page(client):
    res = client.get("/user/alice")
    assert res.status_code == 200
    assert b"Alice Dev" in res.data
    assert b"Python" in res.data
    assert b"56" in res.data  # total stars


def test_profile_sort_by_name(client):
    html = client.get("/user/alice?sort=name").data.decode()
    assert html.index(">Alpha<") < html.index(">beta<") < html.index(">gamma<")


def test_unknown_user_shows_error(client):
    res = client.get("/user/bob")
    assert res.status_code == 400
    assert b"does not exist" in res.data
