"""Refresh the profile badge using indexed commits visible to an authenticated GitHub token."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

USERNAME = os.environ["GITHUB_REPOSITORY_OWNER"]
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "commit-activity.svg"


def count_commits():
    token = os.environ.get("COMMIT_ACTIVITY_TOKEN", "").strip()
    if not token:
        raise RuntimeError("Missing COMMIT_ACTIVITY_TOKEN; keeping previous badge.")
    today = datetime.now(timezone.utc).date()
    start = today - timedelta(days=364)
    q = f"author:{USERNAME} author-date:{start.isoformat()}..{today.isoformat()}"
    url = "https://api.github.com/search/commits?" + urlencode({"q": q, "per_page": 1})
    req = Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "Golden-Legacy-Profile", "X-GitHub-Api-Version": "2022-11-28"})
    # Only the aggregate count is retained; no repository details are published.
    with urlopen(req, timeout=30) as response:
        data = json.load(response)
    count = data.get("total_count")
    if data.get("incomplete_results") is not False or type(count) is not int or count < 0:
        raise RuntimeError("GitHub returned incomplete or invalid data; keeping previous badge.")
    return count


def render(count=None):
    value = "— / YEAR" if count is None else f"{count:,} / YEAR"
    value = escape(value)
    left = 144
    right = max(78, len(value) * 7 + 20)
    width = left + right
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="28" viewBox="0 0 {width} 28" role="img" aria-label="Commit activity: {value}">
  <title>Commits authored by {escape(USERNAME)} in the last 365 calendar days (UTC); indexed default branches visible to the token</title>
  <path fill="#211B13" d="M0 0h{left}v28H0z"/><path fill="#94713C" d="M{left} 0h{right}v28H{left}z"/>
  <g font-family="Verdana,DejaVu Sans,sans-serif" font-size="10" font-weight="bold" text-anchor="middle" letter-spacing=".65">
    <text x="{left/2}" y="18" fill="#F5E8CD">COMMIT ACTIVITY</text><text x="{left+right/2}" y="18" fill="#FFFFFF">{value}</text>
  </g>
</svg>\n'''


def count_public_repositories():
    url = "https://api.github.com/users/" + quote(USERNAME, safe="")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Golden-Legacy-Profile", "X-GitHub-Api-Version": "2022-11-28"}
    token = os.environ.get("COMMIT_ACTIVITY_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        data = json.load(response)
    count = data.get("public_repos")
    if type(count) is not int or count < 0:
        raise RuntimeError("Invalid public repository count; keeping previous badges.")
    return count


def render_repositories(count=None):
    value = "—" if count is None else f"{count:,}"
    left = 174
    right = max(36, len(value) * 8 + 20)
    width = left + right
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="28" viewBox="0 0 {width} 28" role="img" aria-label="Public repositories: {value}">
  <title>Public repositories: {value}</title>
  <rect width="{left}" height="28" fill="#211B13"/><rect x="{left}" width="{right}" height="28" fill="#94713C"/>
  <g font-family="Verdana,DejaVu Sans,sans-serif" font-size="10" font-weight="bold" text-anchor="middle" letter-spacing=".65">
    <text x="{left/2}" y="18" fill="#F5E8CD">PUBLIC REPOSITORIES</text><text x="{left+right/2}" y="18" fill="#FFFFFF">{value}</text>
  </g>
</svg>\n'''


def main():
    commits = count_commits()
    repositories = count_public_repositories()
    OUTPUT.write_text(render(commits), encoding="utf-8")
    OUTPUT.with_name("public-repositories.svg").write_text(render_repositories(repositories), encoding="utf-8")
    print(f"Commit activity (365 days): {commits}")
    print(f"Public repositories: {repositories}")


if __name__ == "__main__":
    main()
