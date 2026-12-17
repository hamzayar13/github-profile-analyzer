"""Web layer (Flask). Handles HTTP only; all logic lives in analyzer/service.py."""
from flask import Flask, redirect, render_template, request, url_for

from analyzer.github_client import GitHubError
from analyzer.service import AnalyzerService
from analyzer.sorting import STRATEGIES, get_strategy


def create_app(service=None):
    app = Flask(__name__)
    app.config["service"] = service or AnalyzerService()

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/search")
    def search():
        username = request.args.get("username", "").strip()
        if not username:
            return redirect(url_for("index"))
        return redirect(url_for("profile", username=username))

    @app.route("/user/<username>")
    def profile(username):
        svc = app.config["service"]
        sort_key = request.args.get("sort", "stars")
        try:
            user = svc.get_user(username)
        except GitHubError as exc:
            return render_template("index.html", error=str(exc), username=username), 400

        return render_template(
            "profile.html",
            user=user,
            repos=svc.sorted_repos(user.repos, get_strategy(sort_key)),
            languages=svc.language_stats(user.repos),
            total_stars=svc.total_stars(user.repos),
            strategies=STRATEGIES,
            current_sort=sort_key if sort_key in STRATEGIES else "stars",
        )

    return app


if __name__ == "__main__":
    create_app().run(debug=True, port=5001)
