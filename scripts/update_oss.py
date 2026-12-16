#!/usr/bin/env python3
"""Rebuild the generated parts of the profile README from the GitHub API.

Two blocks are rewritten in place:
  PRS  - the merged pull request count badge in the header
  OSS  - one collapsible section per project contributed to, ordered by the
         project's GitHub stars (most starred first)

Run by .github/workflows/update-profile.yml.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request

USER = os.environ.get("PROFILE_USER", "AnishMathewOommen")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README = pathlib.Path(__file__).resolve().parent.parent / "README.md"
API = "https://api.github.com/search/issues"
STYLE = "style=for-the-badge"
PAGE_SIZE = 100
MAX_PAGES = 10

ICON = {"merged": "&#9989;", "open": "&#128994;", "closed": "&#11036;"}


def headers() -> dict:
    out = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "{}-profile-bot".format(USER),
    }
    if TOKEN:
        out["Authorization"] = "Bearer {}".format(TOKEN)
    return out


def get_json(url: str, attempts: int = 3):
    """GET a GitHub API URL, retrying briefly on transient failures."""
    for attempt in range(1, attempts + 1):
        try:
            req = urllib.request.Request(url, headers=headers())
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as err:
            # Retry only rate limits and server errors; anything else is final.
            if err.code not in (403, 429, 500, 502, 503, 504) or attempt == attempts:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == attempts:
                raise
        time.sleep(5 * attempt)


def api(query: str) -> list:
    """Every result for a search query, following pagination."""
    items: list = []
    for page in range(1, MAX_PAGES + 1):
        url = "{}?{}".format(API, urllib.parse.urlencode({
            "q": query, "sort": "created", "order": "desc",
            "per_page": PAGE_SIZE, "page": page,
        }))
        batch = get_json(url).get("items", [])
        items.extend(batch)
        if len(batch) < PAGE_SIZE:
            break
    return items


def stars_of(repo: str) -> int:
    """Current stargazer count of a repository (0 if it was deleted or hidden)."""
    try:
        data = get_json("https://api.github.com/repos/{}".format(repo))
    except urllib.error.HTTPError as err:
        if err.code in (404, 451):
            return 0
        raise
    return int(data.get("stargazers_count", 0))


def repo_of(item: dict) -> str:
    return "/".join(item["repository_url"].split("/")[-2:])


def state_of(item: dict) -> str:
    if (item.get("pull_request") or {}).get("merged_at"):
        return "merged"
    return "open" if item.get("state") == "open" else "closed"


def date_of(item: dict) -> str:
    return (item.get("closed_at") or item.get("created_at") or "")[:10]


def cell(text: str) -> str:
    """Make a PR title safe as link text inside a markdown table."""
    for char in ("|", "[", "]"):
        text = text.replace(char, "\\" + char)
    return " ".join(text.split())


def esc(text: str) -> str:
    """Escape text for a static shields.io badge path."""
    return urllib.parse.quote(text.replace("_", "__").replace("-", "--"), safe="")


def img(src: str, alt: str) -> str:
    return '<img src="{}" alt="{}" />'.format(src, alt)


def link(href: str, inner: str) -> str:
    """Wrap a badge in a link so clicking it opens a GitHub page, not the image."""
    return '<a href="{}">{}</a>'.format(href, inner)



def pr_list(repo: str, *filters: str) -> str:
    """The project's pull request list, filtered to the pull requests USER opened."""
    query = " ".join(["is:pr", "author:{}".format(USER), *filters])
    return "https://github.com/{}/pulls?q={}".format(repo, urllib.parse.quote(query))



def summary_badges(repo: str, merged: int, total: int) -> str:
    """A row of equal-height badges: project, stars, merged count, opened count.

    Each badge links to its GitHub page: the project, its stargazers, and the
    merged / all pull requests USER opened there.
    """
    base = "https://img.shields.io/badge"
    return " ".join([
        link("https://github.com/{}".format(repo),
             img("{}/{}-151b23?{}&logo=github&logoColor=white".format(base, esc(repo), STYLE), repo)),
        link("https://github.com/{}/stargazers".format(repo),
             img("https://img.shields.io/github/stars/{}?{}&label=stars&color=0b5394".format(repo, STYLE),
                 "{} stars".format(repo))),
        link(pr_list(repo, "is:merged"),
             img("{}/merged-{}-2ea043?{}".format(base, merged, STYLE), "{} merged".format(merged))),
        link(pr_list(repo),
             img("{}/opened-{}-30363d?{}".format(base, total, STYLE), "{} opened".format(total))),
    ])


def details_for(repo: str, items: list) -> str:
    merged = [i for i in items if i["_state"] == "merged"]
    rows = ["| | PR | Contribution | Date |", "| :--: | :-- | :-- | :-- |"]
    for item in items:
        rows.append("| {} | [#{}]({}) | [{}]({}) | `{}` |".format(
            ICON[item["_state"]],
            item["number"],
            item["html_url"],
            cell(item["title"]),
            item["html_url"],
            date_of(item),
        ))
    summary = "<summary>&nbsp;{}</summary>".format(
        summary_badges(repo, len(merged), len(items)))
    return "\n".join(["<details>", summary, "", *rows, "", "</details>"])


def swap(text: str, name: str, body: str) -> str:
    """Replace the content between a pair of <!-- NAME:START/END --> markers."""
    block = "\n".join(["<!-- {}:START -->".format(name), body, "<!-- {}:END -->".format(name)])
    pattern = r"<!-- {0}:START -->.*?<!-- {0}:END -->".format(name)
    new, count = re.subn(pattern, lambda _: block, text, flags=re.S)
    if not count:
        raise SystemExit("Marker {} missing from README.md".format(name))
    return new


def main() -> int:
    items = api("author:{} type:pr -user:{}".format(USER, USER))
    if not items:
        print("No pull requests returned; leaving README.md untouched.")
        return 0

    for item in items:
        item["_state"] = state_of(item)
        item["_repo"] = repo_of(item)
    items.sort(key=lambda i: i["created_at"], reverse=True)

    by_repo: dict = {}
    for item in items:
        by_repo.setdefault(item["_repo"], []).append(item)

    # Most-starred project first; ties fall back to merged PRs, then PRs opened.
    stars = {repo: stars_of(repo) for repo in by_repo}
    order = sorted(by_repo, key=lambda r: (
        -stars[r],
        -sum(1 for i in by_repo[r] if i["_state"] == "merged"),
        -len(by_repo[r]),
        r))

    merged_total = sum(1 for i in items if i["_state"] == "merged")

    badge = link(
        "https://github.com/search?type=pullrequests&q={}".format(urllib.parse.quote(
            "is:pr is:merged author:{} -user:{}".format(USER, USER))),
        img(
            "https://img.shields.io/badge/upstream%20PRs%20merged-{}-0b5394?{}"
            "&logo=github&logoColor=white".format(merged_total, STYLE),
            "{} pull requests merged upstream".format(merged_total)))

    head = ("**{} pull requests merged** into {} project{} I do not own "
            "({} opened in total). Expand a project for every pull request.").format(
        merged_total, len(order), "" if len(order) == 1 else "s", len(items))
    sections = [head, ""]
    for repo in order:
        sections.append(details_for(repo, by_repo[repo]))
        sections.append("")

    print("Order by stars: " + ", ".join(
        "{} ({})".format(r, stars[r]) for r in order))

    text = README.read_text(encoding="utf-8")
    new = swap(text, "PRS", badge)
    new = swap(new, "OSS", "\n".join(sections).rstrip())
    if new == text:
        print("No change.")
        return 0
    README.write_text(new, encoding="utf-8")
    print("Updated: {} PRs, {} merged, {} projects.".format(
        len(items), merged_total, len(order)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
