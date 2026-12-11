#!/usr/bin/env python3
"""Rebuild the open-source section of the profile README from the GitHub API.

Lists every pull request the user opened against repositories they do not own,
with its number, link, state and the live star count of each project.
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
MAX_ROWS = 25
API = "https://api.github.com/search/issues"
MARK = "#0b5394"

ICON = {"merged": "&#9989;", "open": "&#128994;", "closed": "&#11036;"}
WORD = {"merged": "merged", "open": "open", "closed": "closed"}


def api(query: str) -> list:
    url = "{}?{}".format(API, urllib.parse.urlencode(
        {"q": query, "sort": "created", "order": "desc", "per_page": 100}))
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "{}-profile-bot".format(USER),
    }
    if TOKEN:
        headers["Authorization"] = "Bearer {}".format(TOKEN)
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp).get("items", [])


def repo_of(item: dict) -> str:
    return "/".join(item["repository_url"].split("/")[-2:])


def state_of(item: dict) -> str:
    if (item.get("pull_request") or {}).get("merged_at"):
        return "merged"
    return "open" if item.get("state") == "open" else "closed"


def star_badge(repo: str) -> str:
    return ("[![{0}](https://img.shields.io/github/stars/{0}?style=for-the-badge"
            "&logo=github&logoColor=white&label={1}&color=0b5394)]"
            "(https://github.com/{0})").format(repo, urllib.parse.quote(repo.split("/")[-1]))

def main() -> int:
    items = api("author:{} type:pr -user:{}".format(USER, USER))
    for item in items:
        item["_state"] = state_of(item)
        item["_repo"] = repo_of(item)
    items.sort(key=lambda i: i["created_at"], reverse=True)

    merged = [i for i in items if i["_state"] == "merged"]
    counts = {k: sum(1 for i in items if i["_state"] == k) for k in ICON}

    repos = sorted({i["_repo"] for i in items},
                   key=lambda r: (-sum(1 for i in merged if i["_repo"] == r), r))

    head = "**{} merged** &middot; {} opened in total, across {} project{}.".format(
        len(merged), len(items), len(repos), "" if len(repos) == 1 else "s")

    rows = ["| | PR | Project | Contribution |", "| :--: | :-- | :-- | :-- |"]
    for item in items[:MAX_ROWS]:
        title = item["title"].replace("|", "\\|")
        rows.append("| {} | [#{}]({}) | [`{}`](https://github.com/{}) | [{}]({}) |".format(
            ICON[item["_state"]],
            item["number"],
            item["html_url"],
            item["_repo"].split("/")[-1],
            item["_repo"],
            title,
            item["html_url"],
        ))

    extra = len(items) - MAX_ROWS
    if extra > 0:
        rows.append("| | | | [and {} more&hellip;](https://github.com/pulls?q=is%3Apr+author%3A{}) |".format(extra, USER))

    legend = "&#9989; merged &middot; &#128994; open &middot; &#11036; closed"
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y")

    block = "\n".join([
        "<!-- OSS:START -->",
        head,
        "",
        "<div align=\"center\">",
        "",
        " ".join(star_badge(r) for r in repos),
        "",
        "</div>",
        "",
        *rows,
        "",
        "<sub>{} &middot; auto-generated from the GitHub API, last refreshed {} UTC</sub>".format(legend, stamp),
        "<!-- OSS:END -->",
    ])

    text = README.read_text(encoding="utf-8")
    new = re.sub(r"<!-- OSS:START -->.*?<!-- OSS:END -->", lambda _: block, text, flags=re.S)
    if new == text:
        print("No change.")
        return 0
    README.write_text(new, encoding="utf-8")
    print("Updated: {} PRs, {} merged.".format(len(items), len(merged)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
