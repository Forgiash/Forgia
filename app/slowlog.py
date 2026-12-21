# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
"""Slow queries, like pg_slow_queries.log on Odoo.sh.

PostgreSQL writes every statement slower than a threshold in its log (the forgia-postgres container's
output). Each branch chooses its own threshold (0 = off):
- the server-wide log_min_duration_statement is the lowest threshold in use, set with ALTER SYSTEM and a
  reload, so it applies at once, even to the connections Odoo already keeps open;
- each database also gets its own value (ALTER DATABASE), for the connections opened afterwards;
- the console shows only the lines of the branch's database at or above the branch's threshold.
log_line_prefix gains the database name (db=...) so that the lines can be told apart."""
import re
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from . import names
from .db import SessionLocal
from .models import Branch
from .runtime import get_runtime

PREFIX = "%m [%p] db=%d "
LINE = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d(?:\.\d+)?(?: \S+)?) \[(\d+)\] db=(\S*) LOG:  "
                  r"duration: ([\d.]+) ms  (?:statement|execute [^:]*): ?(.*)$")
MAX_ENTRIES = 2000


def _thresholds() -> dict[str, int]:
    """database -> threshold in ms, for the branches that log slow queries."""
    with SessionLocal() as s:
        rows = s.execute(select(Branch).where(Branch.slow_ms > 0)).scalars().all()
        return {names.db_name(b.project.name, b.name): b.slow_ms for b in rows}


def apply(db: str | None = None, ms: int = 0) -> None:
    """Put Postgres in line with the thresholds (and, given db, that database's own value)."""
    rt = get_runtime()
    th = _thresholds()
    rt.pg_admin(f"ALTER SYSTEM SET log_line_prefix = '{PREFIX}'")
    rt.pg_admin(f"ALTER SYSTEM SET log_min_duration_statement = {min(th.values()) if th else -1}")
    rt.pg_admin("SELECT pg_reload_conf()")
    if db and rt.db_exists(db):
        if ms > 0:
            rt.pg_admin(f'ALTER DATABASE "{db}" SET log_min_duration_statement = {int(ms)}')
        else:
            rt.pg_admin(f'ALTER DATABASE "{db}" RESET log_min_duration_statement')


def parse(text: str, db: str, min_ms: float) -> list[dict]:
    out: list[dict] = []
    cur = None
    for line in text.splitlines():
        if cur is not None and line.startswith("\t"):
            cur["query"] += "\n" + line[1:]
            continue
        cur = None
        m = LINE.match(line)
        if not m or m.group(3) != db or float(m.group(4)) < min_ms:
            continue
        cur = {"at": m.group(1), "ms": round(float(m.group(4)), 1), "query": m.group(5)}
        out.append(cur)
    return out[-MAX_ENTRIES:]


_STR = re.compile(r"'(?:[^']|'')*'")
_NUM = re.compile(r"(?<![\w$])-?\d+(?:\.\d+)?\b")
_LIST = re.compile(r"\((?:\s*\?\s*,)+\s*\?\s*\)")


def shape(q: str) -> str:
    """The query without its values, to group the same query run with different data."""
    q = _NUM.sub("?", _STR.sub("?", q))
    q = _LIST.sub("(?, ...)", q)
    return re.sub(r"\s+", " ", q).strip()


def summary(entries: list[dict], top: int = 50) -> list[dict]:
    g: dict[str, dict] = {}
    for e in entries:
        k = e["shape"] = shape(e["query"])
        x = g.setdefault(k, {"query": k, "count": 0, "total_ms": 0.0, "max_ms": 0.0, "last": ""})
        x["count"] += 1
        x["total_ms"] += e["ms"]
        x["max_ms"] = max(x["max_ms"], e["ms"])
        x["last"] = e["at"]
    rows = sorted(g.values(), key=lambda x: -x["total_ms"])[:top]
    for x in rows:
        x["total_ms"] = round(x["total_ms"], 1)
        x["avg_ms"] = round(x["total_ms"] / x["count"], 1)
    return rows


def read(db: str, min_ms: int, hours: int) -> dict:
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    entries = parse(get_runtime().pg_logs(since), db, min_ms)
    return {"entries": entries, "summary": summary(entries)}
