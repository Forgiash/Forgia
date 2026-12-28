# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
"""Requests, errors and response times of an instance, like the Monitor on Odoo.sh.

They come from the lines Odoo itself writes in its log for every request (the container's output), so nothing
is added in front of the sites and no instance has to be rebuilt:

    2026-12-28 10:19:29,385 1 INFO db werkzeug: 1.2.3.4 - - [28/Dec/2026 10:19:29] "GET /web HTTP/1.1" 200 - 3 0.002 1.511

The last three numbers are the queries, the seconds spent in them and all the other seconds. An exception during a
JSON call (most clicks in the Odoo backend) is answered with status 200: it is recognised by the ERROR line that
odoo.http writes just before, from the same process. A message to the user (UserError) is a warning, not an error.

Left out: the websocket, which stays open for minutes, and Forgia's own check every minute (app/watch.py).
Requests that never reach Odoo, for example while it is stopped, are not here: those are the alerts' job."""
import re
import time
from datetime import datetime, timezone

from .runtime import get_runtime

PROBE = "forgia-check"        # marks the requests of app/watch.py
FIRST_WINDOW = 60             # seconds read the first time an instance is seen
MAX_GAP = 600                 # after a longer pause, do not pour the whole backlog into one minute
TAILS = (3000, 30000, 300000)  # lines read from the end of the log: more only if they were not enough

_ANSI = re.compile(r"\x1b\[[0-9;]*m")
_HEAD = r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d+ (\d+) "
REQUEST = re.compile(_HEAD + r'INFO \S+ werkzeug: .*?\] "(\S+) (.*)" (\d{3}) \S+'
                             r"(?: \d+ (\d+\.\d+) (-?\d+\.\d+))?")
ERROR = re.compile(_HEAD + r"(?:ERROR|CRITICAL) \S+ odoo\.http: ")
LONG_LIVED = ("/websocket", "/longpolling/")

_seen: dict[str, str] = {}               # container -> Docker's timestamp of the last line read
_pending: dict[str, dict[str, int]] = {}  # container -> process -> errors whose request line has not come yet


def parse(text: str, pending: dict[str, int] | None = None) -> dict:
    """Totals of some log lines. `pending` carries the errors across two readings."""
    pending = {} if pending is None else pending
    out = {"req": 0, "err": 0, "bad": 0, "timed": 0, "ms_sum": 0.0, "ms_max": 0.0}
    for line in text.splitlines():
        if "\x1b" in line:
            line = _ANSI.sub("", line)
        m = REQUEST.match(line)
        if not m:
            e = ERROR.match(line)
            if e:
                pending[e.group(1)] = pending.get(e.group(1), 0) + 1
            continue
        pid, _method, path, status, sql, rest = m.groups()
        failed = pending.pop(pid, 0)
        if failed > 1:
            pending[pid] = failed - 1
        if path.startswith(LONG_LIVED) or PROBE in path:
            continue
        code = int(status)
        out["req"] += 1
        if code >= 500 or failed:
            out["err"] += 1
        elif code >= 400:
            out["bad"] += 1
        if sql is not None and "/static/" not in path.split("?", 1)[0]:
            ms = max(0.0, (float(sql) + float(rest)) * 1000)
            out["timed"] += 1
            out["ms_sum"] += ms
            out["ms_max"] = max(out["ms_max"], ms)
    out["ms_sum"], out["ms_max"] = round(out["ms_sum"], 1), round(out["ms_max"], 1)
    return out


def _stamp(t: float) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f000Z")


def collect(name: str, now: float | None = None) -> dict | None:
    """What an instance served since the previous call; None if its log cannot be read."""
    now = now or time.time()
    last = _seen.get(name)
    if last is None:
        last = _stamp(now - FIRST_WINDOW)
    last = max(last, _stamp(now - MAX_GAP))
    since = int(datetime.fromisoformat(last[:19] + "+00:00").timestamp())
    lines: list[str] = []
    try:
        for tail in TAILS:
            lines = get_runtime().logs_since(name, since, tail)
            # fewer lines than asked, or the first is already older: nothing is missing
            if len(lines) < tail or lines[0][:30] <= last:
                break
    except Exception:  # noqa: BLE001 - the container is stopping, or Docker keeps no log for it
        return None
    fresh = [x for x in lines if x[:30] > last]
    _seen[name] = fresh[-1][:30] if fresh else last
    waiting = _pending.get(name, {})
    out = parse("\n".join(x[31:] for x in fresh), waiting)
    # an error without its request by the next reading is not going to find it
    _pending[name] = waiting if fresh else {}
    return out


def forget(alive: set[str]) -> None:
    for d in (_seen, _pending):
        for k in [k for k in d if k not in alive]:
            del d[k]
