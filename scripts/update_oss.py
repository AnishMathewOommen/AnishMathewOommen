#!/usr/bin/env python3
"""Refresh the auto-generated sections of the profile README.

Pulls every pull request authored by the user in repositories they do not own
and rewrites the block between the OSS markers.
Run by .github/workflows/update-profile.yml.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import re
import urllib.parse
import urllib.request

USER = os.environ.get("PROFILE_USER", "AnishMathewOommen")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README = pathlib.Path(__file__).resolve().parent.parent / "README.md"
MAX_ROWS = 6
API = "https://api.github.com/search/issues"


def search(query: str) -> dict:
    url = "{}?{}".format(API, urllib.parse.urlencode({"q": query, "sort": "updated", "per_page": 50}))
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "{}-profile-bot".format(USER),
    }
    if TOKEN:
        headers["Authorization"] = "Bearer {}".format(TOKEN)
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def repo_of(item: dict) -> str:
    return "/".join(item["repository_url"].split("/")[-2:])


def main() -> int:
    merged = search("author:{} type:pr is:merged".format(USER))["items"]
    external = [i for i in merged if not repo_of(i).lower().startswith(USER.lower() + "/")]
    external.sort(key=lambda i: i.get("closed_at") or i["updated_at"], reverse=True)

    repos = sorted({repo_of(i) for i in external})
    lines = ["| Merged | Project | Contribution |", "| :-- | :-- | :-- |"]
    for item in external[:MAX_ROWS]:
        when = (item.get("closed_at") or item["updated_at"])[:10]
        repo = repo_of(item)
        title = item["title"].replace("|", "\\|")
        lines.append("| `{}` | [{}](https://github.com/{}) | [{}](<{}>) |".format(
            when, repo, repo, title, item["html_url"]))

    summary = "**{} merged upstream pull requests** across {} project{} - {}.".format(
        len(external),
        len(repos),
        "" if len(repos) == 1 else "s",
        ", ".join("[{}](https://github.com/{})".format(r, r) for r in repos) or "n/a",
    )
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y")
    block = "\n".join([
        "<!-- OSS:START -->",
        summary,
        "",
        *lines,
        "",
        "<sub>Auto-generated from the GitHub API &middot; last refreshed {} UTC</sub>".format(stamp),
        "<!-- OSS:END -->",
    ])

    text = README.read_text(encoding="utf-8")
    new = re.sub(r"<!-- OSS:START -->.*?<!-- OSS:END -->", lambda _: block, text, flags=re.S)
    if new == text:
        print("No change.")
        return 0
    README.write_text(new, encoding="utf-8")
    print("Updated with {} merged PRs.".format(len(external)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
