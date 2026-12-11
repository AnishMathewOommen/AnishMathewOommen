#!/usr/bin/env python3
"""Rebuild the open-source section of the profile README from the GitHub API.

Groups every pull request the user opened against repositories they do not own
into one collapsible block per project. The summary line is a row of badges so
that the project, its star count and the PR counts all sit on the same baseline.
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
API = "https://api.github.com/search/issues"
STYLE = "style=for-the-badge"

ICON = {"merged": "&#9989;", "open": "&#128994;", "closed": "&#11036;"}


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


def date_of(item: dict) -> str:
    return (item.get("closed_at") or item.get("created_at") or "")[:10]


def esc(text: str) -> str:
    """Escape text for a static shields.io badge path."""
    return urllib.parse.quote(text.replace("_", "__").replace("-", "--"), safe="")


def img(src: str, alt: str) -> str:
    return '<img src="{}" alt="{}" />'.format(src, alt)


def summary_badges(repo: str, merged: int, total: int) -> str:
    """A row of equal-height badges: project, stars, merged count, opened count."""
    base = "https://img.shields.io/badge"
    return " ".join([
        img("{}/{}-151b23?{}&logo=github&logoColor=white".format(base, esc(repo), STYLE), repo),
        img("https://img.shields.io/github/stars/{}?{}&label=stars&color=0b5394".format(repo, STYLE),
            "{} stars".format(repo)),
        img("{}/merged-{}-2ea043?{}".format(base, merged, STYLE), "{} merged".format(merged)),
        img("{}/opened-{}-30363d?{}".format(base, total, STYLE), "{} opened".format(total)),
    ])

def details_for(repo: str, items: list) -> str:
    merged = [i for i in items if i["_state"] == "merged"]
    rows = ["| | PR | Contribution | Date |", "| :--: | :-- | :-- | :-- |"]
    for item in items:
        rows.append("| {} | [#{}]({}) | [{}]({}) | `{}` |".format(
            ICON[item["_state"]],
            item["number"],
            item["html_url"],
            item["title"].replace("|", "\\|"),
            item["html_url"],
            date_of(item),
        ))
    summary = "<summary>&nbsp;{}</summary>".format(
        summary_badges(repo, len(merged), len(items)))
    return "\n".join(["<details>", summary, "", *rows, "", "</details>"])


def main() -> int:
    items = api("author:{} type:pr -user:{}".format(USER, USER))
    for item in items:
        item["_state"] = state_of(item)
        item["_repo"] = repo_of(item)
    items.sort(key=lambda i: i["created_at"], reverse=True)

    by_repo: dict = {}
    for item in items:
        by_repo.setdefault(item["_repo"], []).append(item)

    order = sorted(by_repo, key=lambda r: (
        -sum(1 for i in by_repo[r] if i["_state"] == "merged"), -len(by_repo[r]), r))

    merged_total = sum(1 for i in items if i["_state"] == "merged")
    head = ("**{} pull requests merged** into {} project{} I do not own "
            "({} opened in total). Expand a project for every pull request.").format(
        merged_total, len(order), "" if len(order) == 1 else "s", len(items))

    legend = "&#9989; merged &middot; &#128994; open &middot; &#11036; closed"
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y")

    parts = ["<!-- OSS:START -->", head, ""]
    for repo in order:
        parts.append(details_for(repo, by_repo[repo]))
        parts.append("")
    parts.append("<sub>{} &middot; auto-generated from the GitHub API, "
                 "last refreshed {} UTC</sub>".format(legend, stamp))
    parts.append("<!-- OSS:END -->")
    block = "\n".join(parts)

    text = README.read_text(encoding="utf-8")
    new = re.sub(r"<!-- OSS:START -->.*?<!-- OSS:END -->", lambda _: block, text, flags=re.S)
    if new == text:
        print("No change.")
        return 0
    README.write_text(new, encoding="utf-8")
    print("Updated: {} PRs across {} projects.".format(len(items), len(order)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
