"""Refresh the profile badge using indexed commits visible to an authenticated GitHub token."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from urllib.parse import urlencode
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
  <title>Commits authored by guilherme-c-tech in the last 365 calendar days (UTC); indexed default branches visible to the token</title>
  <path fill="#211B13" d="M0 0h{left}v28H0z"/><path fill="#94713C" d="M{left} 0h{right}v28H135z"/>
  <g font-family="Verdana,DejaVu Sans,sans-serif" font-size="10" font-weight="bold" text-anchor="middle" letter-spacing=".65">
    <text x="{left/2}" y="18" fill="#F5E8CD">COMMIT ACTIVITY</text><text x="{left+right/2}" y="18" fill="#FFFFFF">{value}</text>
  </g>
</svg>\n'''


def main():
    count = count_commits()
    OUTPUT.write_text(render(count), encoding="utf-8")
    print(f"Commit activity (365 days): {count}")


if __name__ == "__main__":
    main()
