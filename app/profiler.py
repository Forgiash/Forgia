# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
"""Code profiler, like the Tools tab on Odoo.sh: records for at most five minutes what the Odoo workers
of a branch are doing and shows where their time goes, as a flame graph.

- py-spy samples the processes RATE times a second from a container of its own, made from forgia-api's
  image, that shares only the process namespace of the branch's Odoo: nothing is installed in the
  instance, which is neither restarted nor changed.
- py-spy records the waiting threads too (--idle). Most of them are workers with nothing to do and are
  left out here; the waits inside a request or a scheduled action stay, because waiting for PostgreSQL or
  for another server is exactly what makes a page slow.
- the command lines of the processes, which py-spy writes in its output, hold the database password:
  they are never saved, only the names of the functions are.
Recordings are small files in <data_dir>/profiles/<branch id>/, the last KEEP of each branch."""
import asyncio
import gzip
import json
import logging
import re
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from sqlalchemy import event
from sqlalchemy.orm import Session

from . import names
from .auth import Actor, audit, current_actor, need, require_token
from .config import settings
from .db import get_session
from .models import Branch
from .runtime import get_runtime
from .tasks import spawn

router = APIRouter(prefix="/api", dependencies=[Depends(require_token)])
log = logging.getLogger("forgia")

RATE = 100          # samples per second
MAX_SECONDS = 300   # as on Odoo.sh
GRACE = 60          # to write the result, after the recording
KEEP = 20
MAX_NODES = 12000   # boxes of the flame graph sent to the browser
MAX_DEPTH = 400
MAX_FUNCS = 300

_active: dict[int, dict] = {}   # branch id -> the recording in progress


# ---------- reading py-spy's output ----------
FRAME = re.compile(r"^(.+?) \((.+):(\d+)\)$")
PROCESS = re.compile(r'^process \d+:"')
WAITING = re.compile(r"/(odoo/service/server|threading|selectors|select|socketserver|socket|queue|subprocess"
                     r"|gevent/[\w/]+|concurrent/futures/\w+)\.py$")


def origin(path: str) -> str:
    """Whose code it is: own (the project's modules), ent (Enterprise), db (queries), odoo, lib."""
    if path.startswith("/mnt/extra-addons/"):
        return "own"
    if path.startswith("/mnt/enterprise/"):
        return "ent"
    if path.endswith("/odoo/sql_db.py"):
        return "db"
    if "/odoo/" in path or path.endswith("/bin/odoo"):
        return "odoo"
    return "lib"


def short(path: str) -> str:
    for mark in ("/mnt/extra-addons/", "/mnt/enterprise/", "/dist-packages/", "/site-packages/"):
        if mark in path:
            return path.split(mark, 1)[1]
    return re.sub(r"^/usr/(local/)?lib/python[\d.]+/", "", path)


def _work(frames: list[tuple]) -> tuple[str, list[tuple]] | None:
    """(http | cron | other, the frames from where that work starts), None for a thread with nothing to do."""
    waits = bool(WAITING.search(frames[-1][1]))
    if waits and any(p.endswith("/websocket.py") for _, p, _ in frames):
        return None   # a browser's open connection, waiting for news
    for kind, end in (("http", "/odoo/http.py"), ("cron", "/ir_cron.py")):
        for i, (_, path, _) in enumerate(frames):
            if path.endswith(end):
                return kind, frames[i:]
    return None if waits else ("other", frames)


def parse(raw: str) -> tuple[list[tuple], int]:
    """py-spy's raw output -> ([(kind, frames, samples)], how many times it looked)."""
    out, looks = [], 0
    for line in raw.splitlines():
        stack, _, n = line.rpartition(" ")
        if not n.isdigit():
            continue
        # only what reads as a frame is kept: a command line, even one split by a ";", never gets through
        tokens = stack.split(";")
        frames = [(m[1], m[2], int(m[3])) for m in map(FRAME.match, tokens) if m and not PROCESS.match(m[0])]
        if not frames:
            continue
        if frames[0][0] == "<module>" and sum(1 for t in tokens if PROCESS.match(t)) == 1:
            looks += int(n)   # the main thread of the main process: there at every look
        work = _work(frames)
        if work:
            out.append((work[0], work[1][:MAX_DEPTH], int(n)))
    return out, looks


def collapse(stacks: list[tuple]) -> str:
    """One line per stack ("kind;function (file:line);... samples"): what is saved and downloaded.
    Other tools, such as speedscope, open it too."""
    total: dict[str, int] = {}
    for kind, frames, n in stacks:
        k = ";".join([kind, *(f"{f} ({p}:{ln})".replace(";", ",") for f, p, ln in frames)])
        total[k] = total.get(k, 0) + n
    return "".join(f"{k} {n}\n" for k, n in sorted(total.items()))


def expand(text: str) -> list[tuple]:
    out = []
    for line in text.splitlines():
        stack, _, n = line.rpartition(" ")
        kind, *tokens = stack.split(";")
        out.append((kind, [(m[1], m[2], int(m[3])) for m in map(FRAME.match, tokens) if m], int(n)))
    return out


def totals(stacks: list[tuple], tick: float) -> dict:
    """Seconds of work recorded, and how many of them in requests, scheduled actions, queries, own modules."""
    t = dict.fromkeys(("busy", "http", "cron", "other", "db", "own"), 0)
    for kind, frames, n in stacks:
        t["busy"] += n
        t[kind] += n
        if origin(frames[-1][1]) == "db":
            t["db"] += n
        if any(origin(p) == "own" for _, p, _ in frames):
            t["own"] += n
    return {k: round(v * tick, 2) for k, v in t.items()}


def _top_line(lines: dict[int, int]) -> int:
    return max(lines, key=lambda k: lines[k]) if lines else 0


def graph(stacks: list[tuple]) -> dict:
    """The flame graph and the list of functions, in samples:
    funcs: [name, file, origin, line, own samples, samples with what it calls];
    nodes: the tree in depth-first order, [depth, function, line, samples]; the first level is the kind of
    work (function = "http", "cron" or "other"). Branches too thin to see are left out."""
    root: dict = {"n": 0, "kids": {}, "lines": {}}
    funcs: dict[tuple, dict] = {}
    for kind, frames, n in stacks:
        node = root["kids"].setdefault(kind, {"n": 0, "kids": {}, "lines": {}})
        node["n"] += n
        seen = set()
        for name, path, ln in frames:
            key = (name, path)
            node = node["kids"].setdefault(key, {"n": 0, "kids": {}, "lines": {}})
            node["n"] += n
            node["lines"][ln] = node["lines"].get(ln, 0) + n
            f = funcs.setdefault(key, {"self": 0, "total": 0, "lines": {}})
            f["lines"][ln] = f["lines"].get(ln, 0) + n
            if key not in seen:   # a recursive function counts once per sample
                seen.add(key)
                f["total"] += n
        funcs[key]["self"] += n

    sizes, todo = [], list(root["kids"].values())
    while todo:
        x = todo.pop()
        sizes.append(x["n"])
        todo.extend(x["kids"].values())
    sizes.sort(reverse=True)
    least = sizes[MAX_NODES] + 1 if len(sizes) > MAX_NODES else 1

    index: dict[tuple, int] = {}
    nodes: list[list] = []
    stack = [(0, k, x) for k, x in sorted(root["kids"].items(), key=lambda kx: kx[1]["n"])]
    while stack:
        depth, key, x = stack.pop()
        if x["n"] < least:
            continue
        nodes.append([depth, key if depth == 0 else index.setdefault(key, len(index)), _top_line(x["lines"]), x["n"]])
        stack.extend((depth + 1, k, y) for k, y in sorted(x["kids"].items(), key=lambda kx: kx[1]["n"]))
    # the list also keeps the heaviest functions that have no box
    for by in ("self", "total"):
        for key in sorted(funcs, key=lambda k: -funcs[k][by])[:MAX_FUNCS]:
            index.setdefault(key, len(index))
    out = [[name, short(path), origin(path), _top_line(funcs[name, path]["lines"]), funcs[name, path]["self"],
            funcs[name, path]["total"]] for name, path in index]
    return {"funcs": out, "nodes": nodes, "samples": sum(n for _, _, n in stacks)}


# ---------- files ----------
def folder(bid: int) -> Path:
    return Path(settings.data_dir) / "profiles" / str(bid)


@event.listens_for(Branch, "after_delete")
def _forget(_mapper, _conn, b) -> None:
    """The recordings go away with their branch: its number may be given to another one."""
    shutil.rmtree(folder(b.id), ignore_errors=True)


def _save(bid: int, meta: dict) -> None:
    d = folder(bid)
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / f"{meta['id']}.tmp"
    tmp.write_text(json.dumps(meta), encoding="utf-8")
    tmp.replace(d / f"{meta['id']}.json")


def _load(bid: int, pid: int) -> dict | None:
    try:
        return json.loads((folder(bid) / f"{pid}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _remove(bid: int, pid: int) -> None:
    for ext in ("txt.gz", "json"):
        (folder(bid) / f"{pid}.{ext}").unlink(missing_ok=True)


def listing(bid: int) -> list[dict]:
    """The branch's recordings, newest first."""
    ids = sorted((int(f.stem) for f in folder(bid).glob("*.json") if f.stem.isdigit()), reverse=True)
    return [m for m in (_load(bid, i) for i in ids) if m]


# ---------- recording ----------
def container(b: Branch) -> str:
    return names.container(b.project.name, b.name) + "-profiler"


async def _record(bid: int, cname: str, meta: dict) -> None:
    """Wait for py-spy to end (or be stopped), then keep what matters of its output."""
    rt, T = get_runtime(), asyncio.to_thread
    try:
        end = meta["id"] / 1000 + meta["seconds"] + GRACE
        while await T(rt.status, cname) == "running" and time.time() < end:
            await asyncio.sleep(0.5)
        raw, took, note = await T(rt.profile_result, cname)
        await T(_keep, bid, meta, raw, took, note)
    except Exception as e:  # noqa: BLE001
        log.exception("profiler: registrazione del branch %s non riuscita", bid)
        meta.update(status="failed", error="registrazione non riuscita: " + str(e)[:300])
        await T(_save, bid, meta)
    finally:
        _active.pop(bid, None)


def _keep(bid: int, meta: dict, raw: str | None, took: float, note: str) -> None:
    if not folder(bid).is_dir():
        return   # the branch was deleted meanwhile
    if raw is None:
        meta.update(status="failed", error=f"registrazione non riuscita: {note}" if note else
                    "registrazione interrotta: l'istanza si è fermata o riavviata, oppure è durata troppo poco")
        _save(bid, meta)
        return
    stacks, looks = parse(raw)
    # on a busy server py-spy looks less often than asked: a sample is then worth more time
    tick = took / looks if looks and looks < 0.9 * RATE * took else 1 / RATE
    (folder(bid) / f"{meta['id']}.txt.gz").write_bytes(gzip.compress(collapse(stacks).encode()))
    meta.update(status="done", took=round(looks * tick if looks else took, 1), tick=tick, **totals(stacks, tick))
    _save(bid, meta)
    for old in listing(bid)[KEEP:]:
        _remove(bid, old["id"])


def resume() -> None:
    """After a restart of forgia-api: take back the recordings that were in progress."""
    from sqlalchemy import select

    from .db import SessionLocal
    with SessionLocal() as s:
        branches = [(b.id, container(b)) for b in s.scalars(select(Branch)).all()]
    for bid, cname in branches:
        for meta in listing(bid):
            if meta["status"] == "running" and bid not in _active:
                _active[bid] = meta
                spawn(_record(bid, cname, meta))


# ---------- API ----------
class ProfileIn(BaseModel):
    seconds: int = Field(60, ge=5, le=MAX_SECONDS)


def _branch(bid: int, actor: Actor, s: Session) -> Branch:
    b = s.get(Branch, bid)
    if b is None:
        raise HTTPException(404, "branch non trovato")
    need(actor, b.project, b.stage)   # as for the shell and the server log
    return b


def _done(bid: int, pid: int) -> tuple[dict, str]:
    meta = _load(bid, pid)
    f = folder(bid) / f"{pid}.txt.gz"
    if meta is None or meta["status"] != "done" or not f.is_file():
        raise HTTPException(404, "registrazione non trovata")
    return meta, gzip.decompress(f.read_bytes()).decode()


@router.get("/branches/{bid}/profiles")
def list_profiles(bid: int, actor: Actor = Depends(current_actor), s: Session = Depends(get_session)):
    """The recordings of the branch, newest first; the one in progress has status "running"."""
    _branch(bid, actor, s)
    return {"max_seconds": MAX_SECONDS, "now": int(time.time() * 1000), "profiles": listing(bid)}


@router.post("/branches/{bid}/profiles", status_code=202)
async def start_profile(bid: int, data: ProfileIn | None = None, actor: Actor = Depends(current_actor),
                        s: Session = Depends(get_session)):
    """Start recording the branch's Odoo for `seconds` (5 to 300)."""
    b = _branch(bid, actor, s)
    seconds = (data or ProfileIn()).seconds
    if bid in _active:
        raise HTTPException(409, "c'è già una registrazione in corso su questo branch")
    rt, cname, target = get_runtime(), container(b), names.container(b.project.name, b.name)
    meta = {"id": int(time.time() * 1000), "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "seconds": seconds, "user": actor.username, "status": "running"}
    _active[bid] = meta   # before the first await: a second click finds it
    try:
        if await asyncio.to_thread(rt.status, target) != "running":
            raise HTTPException(409, "l'istanza Odoo non è in esecuzione")
        await asyncio.to_thread(rt.profile_start, cname, target, seconds, RATE)
        await asyncio.to_thread(_save, bid, meta)
    except HTTPException:
        _active.pop(bid, None)
        raise
    except Exception as e:  # noqa: BLE001
        _active.pop(bid, None)
        log.exception("profiler: avvio non riuscito su %s", target)
        await asyncio.to_thread(rt.remove, cname)
        raise HTTPException(502, "avvio del profiler non riuscito: " + str(e)[:300]) from e
    spawn(_record(bid, cname, meta))
    audit(actor, "branch.profile", f"{b.project.name}/{b.name}", f"{seconds} s")
    return meta


@router.post("/branches/{bid}/profiles/stop", status_code=202)
async def stop_profile(bid: int, actor: Actor = Depends(current_actor), s: Session = Depends(get_session)):
    """End the recording in progress now and keep what it saw."""
    b = _branch(bid, actor, s)
    if bid not in _active:
        raise HTTPException(409, "nessuna registrazione in corso su questo branch")
    await asyncio.to_thread(get_runtime().profile_stop, container(b))
    return {"ok": True}


@router.get("/branches/{bid}/profiles/{pid}")
def get_profile(bid: int, pid: int, actor: Actor = Depends(current_actor), s: Session = Depends(get_session)):
    """A recording with its flame graph and functions (times in samples: one is worth `tick` seconds)."""
    _branch(bid, actor, s)
    meta, text = _done(bid, pid)
    return {**meta, **graph(expand(text))}


@router.get("/branches/{bid}/profiles/{pid}/raw", response_class=PlainTextResponse)
def raw_profile(bid: int, pid: int, actor: Actor = Depends(current_actor), s: Session = Depends(get_session)):
    """The collapsed stacks, for speedscope and other flame graph tools."""
    b = _branch(bid, actor, s)
    _, text = _done(bid, pid)
    return PlainTextResponse(text, headers={
        "Content-Disposition": f'attachment; filename="{names.container(b.project.name, b.name)}-{pid}.collapsed.txt"'})


@router.delete("/branches/{bid}/profiles/{pid}", status_code=204)
def delete_profile(bid: int, pid: int, actor: Actor = Depends(current_actor), s: Session = Depends(get_session)):
    _branch(bid, actor, s)
    meta = _load(bid, pid)
    if meta is None:
        raise HTTPException(404, "registrazione non trovata")
    if meta["status"] == "running" and bid in _active:
        raise HTTPException(409, "c'è già una registrazione in corso su questo branch")
    _remove(bid, pid)
