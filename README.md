# GitHub Profile Analyzer

A small web app for the **Software Construction & Development (SCD)** course.
You enter a GitHub username, and it shows the user's profile, stats, most-used
languages and repositories, with different sort options.

Built with **Python + Flask**, using the public **GitHub REST API**.

## Features
- Search any GitHub username
- Profile card: avatar, name, bio, followers and following
- Stats: repositories, total stars, followers, following
- Language breakdown with percentage bars
- Repository list, sortable by stars, forks, last update or name
- Clear error messages for invalid usernames, unknown users, rate limits and network problems
- 26 unit tests that run without internet access

## How to run
```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Then open http://localhost:5001

Optional: GitHub allows 60 requests per hour without a login. To raise this to
5000, create a personal access token and set it before running:
```bash
export GITHUB_TOKEN=your_token_here
```

## How to run the tests
```bash
python -m pytest -v
```

## Project structure
```
app.py                    Web layer (Flask routes only)
analyzer/
  github_client.py        Talks to the GitHub API        -> Singleton pattern
  models.py               User and Repo data classes
  factory.py              JSON -> model objects          -> Factory pattern
  sorting.py              Interchangeable sort orders    -> Strategy pattern
  service.py              Business logic (stats, validation)
templates/                HTML pages (Jinja2)
static/style.css          Styling
tests/                    Unit tests (pytest) with a fake API client
```

## Design patterns used
| Pattern | Where | Why |
|---|---|---|
| **Singleton** | `GitHubClient` | One shared HTTP session and cache for the whole app |
| **Factory** | `ModelFactory` | Raw API JSON is converted in one place; the rest of the code only sees clean objects |
| **Strategy** | `SortStrategy` and subclasses | Sort orders can be swapped at runtime; a new one is just a new class |
| **Dependency Injection** | `AnalyzerService(client)`, `create_app(service)` | Tests pass in a fake client, so they never touch the network |

## SOLID principles
- **Single Responsibility:** each module has one job (HTTP, models, conversion, sorting, logic, web).
- **Open/Closed:** add a new sort order without changing existing code.
- **Liskov Substitution:** any `SortStrategy` subclass can replace another.
- **Dependency Inversion:** the service depends on "a client with `get_user` and `get_repos`", not on a concrete HTTP class.

## Class diagram (UML)
```mermaid
classDiagram
    class GitHubClient {
        <<Singleton>>
        -_instance
        -_cache: dict
        +get_user(username) dict
        +get_repos(username) list
    }
    class ModelFactory {
        +create_user(data, repos_data) User
        +create_repo(data) Repo
    }
    class User {
        +username
        +name
        +followers
        +following
        +public_repos
        +repos: list~Repo~
    }
    class Repo {
        +name
        +language
        +stars
        +forks
        +updated_at
    }
    class SortStrategy {
        <<abstract>>
        +sort(repos) list
    }
    class SortByStars
    class SortByForks
    class SortByUpdated
    class SortByName
    class AnalyzerService {
        +validate_username(username) str
        +get_user(username) User
        +language_stats(repos) list
        +total_stars(repos) int
        +sorted_repos(repos, strategy) list
    }

    AnalyzerService --> GitHubClient : uses
    AnalyzerService --> ModelFactory : uses
    AnalyzerService --> SortStrategy : uses
    ModelFactory ..> User : creates
    ModelFactory ..> Repo : creates
    User "1" o-- "*" Repo
    SortStrategy <|-- SortByStars
    SortStrategy <|-- SortByForks
    SortStrategy <|-- SortByUpdated
    SortStrategy <|-- SortByName
```

## Sequence: searching a user
```mermaid
sequenceDiagram
    actor U as User
    participant W as Flask app
    participant S as AnalyzerService
    participant C as GitHubClient
    participant G as GitHub API
    U->>W: GET /user/octocat?sort=stars
    W->>S: get_user("octocat")
    S->>S: validate_username()
    S->>C: get_user() and get_repos()
    C->>G: HTTPS requests
    G-->>C: JSON
    C-->>S: JSON (cached)
    S-->>W: User object (via ModelFactory)
    W->>S: sorted_repos(), language_stats()
    W-->>U: Rendered HTML page
```
