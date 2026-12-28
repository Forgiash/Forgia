# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
"""Alerts about the server itself: a site that does not answer, a disk almost full, an HTTPS certificate
about to expire. Emails leave through System > Notifications (app/notify.py), which also chooses what to watch.

Every minute Forgia opens the sites through Traefik, as a browser would, and reads the free space; every hour
it looks at the certificates Traefik serves. A problem is reported once it has lasted a few checks in a row, then
once a day while it lasts, and once more when it is over. Nothing here can see the whole server going down:
that needs a check from outside (manual, 8.11).

The state lives in memory and is copied to the database, so that a restart of Forgia does not report the same
problem again. The email leaves before the copy: with a full disk the database cannot be written."""
import asyncio
import logging
import shutil
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import delete, select

from . import connect, httplog, names, notify
from .config import settings
from .db import SessionLocal
from .models import Branch, Build, WatchState, utcnow
from .runtime import get_runtime

log = logging.getLogger("forgia")
INTERVAL = 60
START_DELAY = 120            # after a reboot of the server Odoo needs a little to come up
CERT_EVERY = 3600
CERT_DAYS = 14               # Let's Encrypt certificates are renewed about 30 days before the end
REMIND = timedelta(hours=24)
RETRY = timedelta(minutes=10)  # an email that did not leave
STREAK = {"site": 3, "disk": 5, "cert": 1, "nocert": 6}   # checks in a row before the first email
DISK_BACK = 2                # percentage points below the threshold before the disk is fine again
DEFAULT_CERT = b"TRAEFIK DEFAULT CERT"
TIMEOUT = 15

_open: dict[tuple[str, str], dict] = {}     # (kind, target) -> {"since", "notified_at", "info"}
_streak: dict[tuple[str, str], int] = {}
_cookies: dict[str, object] = {}            # one Odoo session per site, not a new one every minute


# ---------- what to watch ----------
def sites() -> list[dict]:
    """Production and staging branches that should be answering: those with at least one good build. While a build runs
    ("busy") the site may be stopped on purpose, so it is neither down nor back."""
    out = []
    with SessionLocal() as s:
        for b in s.scalars(select(Branch)).all():
            if b.stage not in ("prod", "staging"):
                continue
            good = s.scalar(select(Build.id).where(Build.branch_id == b.id, Build.status.in_(("success", "warning"))).limit(1))
            if not good:
                continue
            busy = s.scalar(select(Build.id).where(Build.branch_id == b.id, Build.status == "running").limit(1))
            out.append({"project": b.project.name, "branch": b.name, "stage": b.stage, "busy": bool(busy),
                        "host": names.hostname(b.project.name, b.name, b.stage),
                        "url": names.url(b.project.name, b.name, b.stage),
                        "container": names.container(b.project.name, b.name),
                        "domains": names.domain_list(b.domains)})
    return out


async def probe(site: dict) -> tuple[str, str] | None:
    """None if the site answers, otherwise (reason, detail). It goes through Traefik, with the site's own name."""
    if settings.runtime == "fake":
        return None
    import httpx

    tls = bool(settings.cert_resolver)
    host = site["host"]
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT, verify=False, trust_env=False,
                                     cookies=_cookies.get(host)) as c:
            r = await c.get(f"{'https' if tls else 'http'}://{connect.TRAEFIK}/web/login?{httplog.PROBE}=1", headers={"Host": host},
                            extensions={"sni_hostname": host})
            if c.cookies:
                _cookies[host] = c.cookies
    except httpx.TimeoutException:
        return "timeout", str(TIMEOUT)
    except httpx.HTTPError:
        return "proxy", ""
    routed = not (r.status_code == 404 and r.text.strip() == "404 page not found")   # Traefik's own 404
    if routed and r.status_code < 500:
        # without its database Odoo sends everybody to the database pages
        return ("database", "") if "/web/database/" in r.headers.get("location", "") else None
    try:
        if await asyncio.to_thread(get_runtime().status, site["container"]) != "running":
            return "stopped", ""
    except Exception:  # noqa: BLE001 - Docker not answering: say what the browser sees
        pass
    return "http", str(r.status_code)


def disks() -> list[dict]:
    """Forgia's data and, when it is another disk, Docker's one (databases, attachments, images)."""
    out, seen = [], set()
    for name, path in (("data", settings.data_dir), ("docker", "/")):
        if not Path(path).exists():
            continue
        u = shutil.disk_usage(path)
        # the same disk seen twice; the free space may move a little between the two readings
        key = (u.total, u.free // (1 << 28))
        if u.total <= 0 or any(k[0] == key[0] and abs(k[1] - key[1]) <= 1 for k in seen):
            continue
        seen.add(key)
        # as df does: the space reserved to root is not usable
        out.append({"name": name, "pct": round(100 * u.used / max(1, u.used + u.free)), "free": u.free, "total": u.total})
    return out


def cert_hosts(watched: list[dict]) -> list[str]:
    if not settings.cert_resolver:
        return []
    console = f"console.{settings.base_domain}"
    if settings.cert_resolver == "self":   # one certificate for every address
        return [console]
    return list(dict.fromkeys([console, *(h for x in watched for h in (x["host"], *x["domains"]))]))


def cert_problem(der: bytes | None, now: datetime | None = None) -> tuple[str, dict] | None:
    """("cert", {...}) if it expires soon, ("nocert", {}) if Traefik has none for this address yet."""
    if der is None:
        return None      # Traefik does not answer: the sites say so
    if DEFAULT_CERT in der:
        return None if settings.cert_resolver == "self" else ("nocert", {})
    from cryptography import x509

    crt = x509.load_der_x509_certificate(der)
    now = now or datetime.now(timezone.utc)
    end, life = crt.not_valid_after_utc, crt.not_valid_after_utc - crt.not_valid_before_utc
    # short-lived certificates are renewed later: never before their last quarter
    if end - now > min(timedelta(days=CERT_DAYS), life / 4):
        return None
    return "cert", {"until": end.strftime("%Y-%m-%d"), "days": (end - now).days}


# ---------- one round ----------
KEEP: dict = {"keep": True}     # not judged in this round: leave it as it is


async def check(cfg: dict, certs: bool) -> dict[tuple[str, str], dict | None]:
    """(kind, target) -> details of the problem, None if fine, KEEP if it cannot be judged now.
    Targets that are no longer watched are absent."""
    found: dict[tuple[str, str], dict | None] = {}
    watched = await asyncio.to_thread(sites)
    scoped = [x for x in watched if notify.wanted(cfg, "site", x["stage"])]
    ready = [x for x in scoped if not x["busy"]]
    for x, bad in zip(ready, await asyncio.gather(*(probe(x) for x in ready))):
        found[("site", x["host"])] = {**{k: x[k] for k in ("project", "branch", "stage", "url")},
                                      "why": bad[0], "detail": bad[1]} if bad else None
    for x in scoped:
        if x["busy"]:
            found[("site", x["host"])] = KEEP
    if notify.wanted(cfg, "disk"):
        limit = cfg.get("disk_pct") or 90
        for d in await asyncio.to_thread(disks):
            key = ("disk", d["name"])
            floor = limit - DISK_BACK if key in _open else limit
            found[key] = d if d["pct"] >= floor else None
    if notify.wanted(cfg, "cert"):
        hosts = cert_hosts(watched)
        for h in hosts:
            for kind in ("cert", "nocert"):
                found[(kind, h)] = None if certs else KEEP
        if certs:
            for h, der in zip(hosts, await asyncio.gather(*(asyncio.to_thread(connect._served_cert, h) for h in hosts))):
                if der is None:
                    found[("cert", h)] = found[("nocert", h)] = KEEP
                    continue
                bad = cert_problem(der)
                if bad:
                    found[(bad[0], h)] = bad[1]
    return found


async def tick(cfg: dict | None, certs: bool = False, now: datetime | None = None) -> None:
    now = now or utcnow()
    found = await check(cfg, certs) if cfg else {}
    for key in [k for k in (*_open, *_streak) if k not in found]:   # no longer watched: forget it, no email
        _open.pop(key, None)
        _streak.pop(key, None)
    over = []
    for key, bad in found.items():
        if bad is KEEP:
            continue
        if bad is None:
            _streak.pop(key, None)
            st = _open.pop(key, None)
            if st and st["notified_at"]:
                over.append((key, st))
            continue
        _streak[key] = _streak.get(key, 0) + 1
        if key in _open:
            _open[key]["info"] = bad
        elif _streak[key] >= STREAK[key[0]]:
            _open[key] = {"since": now - timedelta(seconds=(_streak[key] - 1) * (CERT_EVERY if "cert" in key[0] else INTERVAL)),
                          "notified_at": None, "tried_at": None, "info": bad}
    due = [(k, st) for k, st in _open.items()
           if (now - st["notified_at"] >= REMIND if st["notified_at"] else True)
           and (st.get("tried_at") is None or now - st["tried_at"] >= RETRY)]
    for kind in STREAK:   # one email per kind of problem, however many sites it touches
        rows = [(k, st) for k, st in due if k[0] == kind]
        if rows:
            sent = await notify.send_watch(cfg, kind, [_line(k, st, now) for k, st in rows])
            for _, st in rows:
                st["tried_at"] = now
                if sent:
                    st["notified_at"] = now
        ended = [(k, st) for k, st in over if k[0] == kind]
        if ended:
            await notify.send_watch(cfg, kind, [_line(k, st, now) for k, st in ended], over=True)
    try:
        await asyncio.to_thread(_save)
    except Exception as e:  # noqa: BLE001 - for example the disk is full
        log.warning("avvisi: stato non salvato: %s", e)


def _line(key: tuple[str, str], st: dict, now: datetime) -> dict:
    return {**st["info"], "target": key[1], "minutes": max(1, int((now - st["since"]).total_seconds() // 60))}


# ---------- state ----------
_saved: dict | None = None


def _save() -> None:
    global _saved
    rows = {k: (st["since"], st["notified_at"], dict(st["info"])) for k, st in _open.items()}
    if rows == _saved:
        return
    with SessionLocal() as s:
        s.execute(delete(WatchState))
        s.add_all(WatchState(kind=k[0], target=k[1], since=v[0], notified_at=v[1], info=v[2]) for k, v in rows.items())
        s.commit()
    _saved = rows


def load() -> None:
    with SessionLocal() as s:
        for r in s.scalars(select(WatchState)).all():
            _open[(r.kind, r.target)] = {"since": r.since, "notified_at": r.notified_at, "tried_at": None,
                                         "info": dict(r.info or {})}


def problems() -> list[dict]:
    """What is wrong now, for System > Notifications."""
    return [{"kind": k[0], "target": k[1], "since": st["since"].isoformat() + "Z", "info": st["info"]}
            for k, st in sorted(_open.items(), key=lambda x: x[1]["since"])]


async def watcher() -> None:
    try:
        await asyncio.to_thread(load)
    except Exception:  # noqa: BLE001
        log.exception("avvisi: stato precedente non letto")
    await asyncio.sleep(START_DELAY)
    last_certs = None
    while True:
        try:
            cfg = await asyncio.to_thread(notify.snapshot)
            certs = last_certs is None or time.monotonic() - last_certs >= CERT_EVERY
            await tick(cfg if cfg and cfg.get("enabled") else None, certs)
            if certs:
                last_certs = time.monotonic()
        except Exception:  # noqa: BLE001
            log.exception("avvisi: controllo non riuscito")
        await asyncio.sleep(INTERVAL)
