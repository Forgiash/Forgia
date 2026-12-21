# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
"""What changed in an Odoo update: the new commits, grouped and ordered by how much they matter.

Odoo tags every commit subject, e.g. "[FIX] account: wrong tax on refunds". From the tag:
    security     [SEC], or "security"/"vulnerability"/"xss"/... in the subject
    fix          [FIX], [REV] (reverts)          - "important" when it mentions a crash, data loss...
    improvement  [IMP], [ADD], [PERF]
    other        [REF], [MOV], [I18N], [CLA], merges, untagged
The module is the word before ":" after the tag. "Important" is a keyword heuristic, not Odoo's own
rating: Odoo does not publish a severity for its commits.

Enterprise: the download clones history back to the previous release (git log, see enterprise.py).
Community: the official image carries its nightly date (ODOO_RELEASE), so the commits of odoo/odoo
between the two dates come from the GitHub API."""
import os
import re
from datetime import datetime, timedelta

import httpx

API = os.environ.get("FORGIA_GITHUB_API", "https://api.github.com")
LIMIT = 500  # commits kept per update: a weekly update of a stable branch is well below
ORDER = ("security", "fix", "improvement", "other")
TAG = re.compile(r"^\s*\[([A-Za-z0-9_]+)\]")
MODULE = re.compile(r"^\s*((?:\[[^\]]*\]\s*)*)([\w.]+(?:\s*,\s*[\w.]+)*)\s*:\s")
SECURITY = re.compile(r"\b(security|vulnerab\w*|xss|csrf|injection|cve-\d+|privilege)\b", re.I)
IMPORTANT = re.compile(r"\b(traceback|crash\w*|data loss|lost|loses?|corrupt\w*|access rights?|permission|leak\w*|"
                       r"deadlock|infinite loop|wrong (?:amount|total|tax|balance)|duplicat\w+ (?:entr|move|payment))\b",
                       re.I)
CATEGORY = {"SEC": "security", "FIX": "fix", "REV": "fix", "IMP": "improvement", "ADD": "improvement",
            "PERF": "improvement"}


def classify_one(subject: str) -> tuple[str, str, bool]:
    """(category, module, important) of one commit subject."""
    subject = re.sub(r"^\s*\[FW\]\s*", "", subject, flags=re.I)  # forward port: the next tag counts
    m = TAG.match(subject)
    tag = m.group(1).upper() if m else ""
    cat = CATEGORY.get(tag, "other")
    if SECURITY.search(subject) and cat != "other":
        cat = "security"
    if subject.lower().startswith(("merge ", "[merge]")):
        cat = "other"
    mm = MODULE.match(subject)
    module = mm.group(2).replace(" ", "") if mm else ""
    return cat, module, cat == "fix" and bool(IMPORTANT.search(subject))


def summarize(commits: list[dict], repo: str, source: str, since: str = "", until: str = "",
              truncated: bool = False) -> dict:
    """commits: [{"sha", "date", "subject"}] newest first -> the change report of one source."""
    items = []
    for c in commits[:LIMIT]:
        subject = (c.get("subject") or "").strip()
        cat, module, important = classify_one(subject)
        items.append({"category": cat, "module": module, "important": important, "subject": subject[:300],
                      "sha": c["sha"], "date": c.get("date", ""),
                      "url": f"https://github.com/{repo}/commit/{c['sha']}"})
    rank = {k: i for i, k in enumerate(ORDER)}
    items.sort(key=lambda x: (rank[x["category"]], not x["important"], x["module"] or "~", x["date"]))
    counts = {k: sum(1 for i in items if i["category"] == k) for k in ORDER}
    counts["important"] = sum(1 for i in items if i["important"])
    return {"source": source, "repo": repo, "since": since, "until": until, "total": len(items),
            "truncated": truncated or len(commits) > LIMIT, "counts": counts, "items": items}


def fetch_json(url: str, params: dict, token: str | None):
    """One GitHub API call (tests replace it)."""
    h = {"Accept": "application/vnd.github+json", "User-Agent": "forgia"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    r = httpx.get(url, params=params, headers=h, timeout=30)
    r.raise_for_status()
    return r.json()


def release_date(release: str | None) -> datetime | None:
    """ODOO_RELEASE of the official image, e.g. "20261210" -> that day."""
    try:
        return datetime.strptime((release or "")[:8], "%Y%m%d")
    except ValueError:
        return None


def community(version: str, old_release: str | None, new_release: str | None, token: str | None) -> dict | None:
    """Commits of odoo/odoo on the version branch between the nightly builds of two images."""
    old, new = release_date(old_release), release_date(new_release)
    if not old or not new or new <= old:
        return None
    since, until = old + timedelta(days=1), new + timedelta(days=1)  # a nightly holds its day's commits
    commits, truncated = [], False
    for page in range(1, LIMIT // 100 + 2):
        batch = fetch_json(f"{API}/repos/odoo/odoo/commits", {
            "sha": version, "since": since.strftime("%Y-%m-%dT00:00:00Z"),
            "until": until.strftime("%Y-%m-%dT00:00:00Z"), "per_page": 100, "page": page}, token)
        for c in batch:
            info = c.get("commit") or {}
            commits.append({"sha": c["sha"], "date": (info.get("committer") or {}).get("date", ""),
                            "subject": (info.get("message") or "").split("\n", 1)[0]})
        if len(batch) < 100:
            break
        if len(commits) >= LIMIT:
            truncated = True
            break
    return summarize(commits, "odoo/odoo", "community", since.date().isoformat(), new.date().isoformat(), truncated)
