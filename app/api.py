import asyncio
import logging
import re
import secrets
import shutil
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import backups, builder, bus, names
from .auth import require_token, ws_authorized
from .config import settings
from .db import SessionLocal, get_session
from .models import Backup, Branch, Build, Project
from .runtime import get_runtime
from .schemas import (BackupCreate, BackupOut, BranchCreate, BranchOut, BranchRename, BranchUpdate, BuildDetail,
                      BuildOut, OffsiteIn, ProjectCreate, ProjectOut, ProjectUpdate, RestoreIn)
from .tasks import spawn

router = APIRouter(prefix="/api", dependencies=[Depends(require_token)])
ws_router = APIRouter(prefix="/api/ws")
log = logging.getLogger("forgia")


# ---------- helpers ----------
def _get(s: Session, model, id_: int):
    obj = s.get(model, id_)
    if obj is None:
        raise HTTPException(404, f"{model.__name__} {id_} non trovato")
    return obj


def branch_out(b: Branch) -> BranchOut:
    out = BranchOut.model_validate(b)
    out.url = names.url(b.project.name, b.name, b.stage)
    out.container_status = get_runtime().status(names.container(b.project.name, b.name))
    out.last_build = BuildOut.model_validate(b.builds[0]) if b.builds else None
    return out


def project_out(p: Project) -> ProjectOut:
    out = ProjectOut.model_validate(p, from_attributes=True)
    out.offsite = backups.offsite_public(p.offsite)
    out.backup_frequency = p.backup_frequency or "daily"
    out.backup_hour = 3 if p.backup_hour is None else p.backup_hour
    out.backup_keep_days = p.backup_keep_days or 14
    out.backup_staging = bool(p.backup_staging)
    out.branches = [branch_out(b) for b in p.branches]
    return out


async def destroy_branch(project: str, branch: str) -> list[str]:
    """Remove container, database, files and sources of a branch. Every step is tried even if
    an earlier one fails, so nothing is left behind by a single error. Returns the errors."""
    rt = get_runtime()
    cname = names.container(project, branch)
    steps = [(f"container {n}", rt.remove, n) for n in (cname, cname + "-task", cname + "-fs")]
    steps += [(f"database {names.db_name(project, branch)}", rt.drop_db, names.db_name(project, branch)),
              (f"file {names.volume(project, branch)}", rt.remove_volume, names.volume(project, branch)),
              ("sorgenti", shutil.rmtree, names.src_dir(project, branch))]
    errors = []
    for what, fn, arg in steps:
        try:
            await asyncio.to_thread(fn, arg)
        except FileNotFoundError:
            pass
        except Exception as e:  # noqa: BLE001
            errors.append(f"{what}: {str(e)[:200]}")
    if errors:
        log.warning("eliminazione di %s/%s incompleta: %s", project, branch, "; ".join(errors))
    return errors


SECOND_PASS_S = 60  # a thread of an interrupted build may still be finishing its last step


# ---------- projects ----------
@router.get("/projects", response_model=list[ProjectOut])
def list_projects(s: Session = Depends(get_session)):
    return [project_out(p) for p in s.scalars(select(Project).order_by(Project.name))]


@router.post("/projects", response_model=ProjectOut, status_code=201)
async def create_project(data: ProjectCreate, s: Session = Depends(get_session)):
    if s.scalar(select(Project).where(Project.name == data.name)):
        raise HTTPException(409, "nome già in uso")
    p = Project(**data.model_dump(exclude={"production_branch"}), webhook_secret=secrets.token_urlsafe(24))
    b = Branch(name=data.production_branch, stage="prod")
    p.branches.append(b)
    s.add(p)
    s.commit()
    builder.queue_build(s, b, "create", message="creazione istanza")
    s.refresh(p)
    return project_out(p)


@router.get("/projects/{pid}", response_model=ProjectOut)
def get_project(pid: int, s: Session = Depends(get_session)):
    return project_out(_get(s, Project, pid))


@router.patch("/projects/{pid}", response_model=ProjectOut)
def update_project(pid: int, data: ProjectUpdate, s: Session = Depends(get_session)):
    p = _get(s, Project, pid)
    fields = data.model_dump(exclude_unset=True)
    off = fields.pop("offsite", None)
    for k, v in fields.items():
        setattr(p, k, v)
    if off is not None:
        p.offsite = _merge_offsite(p.offsite, off)
    s.commit()
    return project_out(p)


def _merge_offsite(old: dict | None, new: dict) -> dict:
    if not new.get("type"):
        return {}
    merged = {k: v for k, v in new.items() if v is not None}
    for k in backups.SECRET_KEYS:  # empty secret = keep the stored one
        if not new.get(k) and (old or {}).get(k):
            merged[k] = old[k]
    return merged


@router.post("/projects/{pid}/offsite/test")
async def test_offsite(pid: int, data: OffsiteIn | None = None, s: Session = Depends(get_session)):
    """Try the off-site destination: the stored one, or the one being edited (not saved)."""
    p = _get(s, Project, pid)
    cfg = _merge_offsite(p.offsite, data.model_dump()) if data else dict(p.offsite or {})
    ok, msg = await backups.test_offsite(cfg)
    return {"ok": ok, "message": msg}


@router.delete("/projects/{pid}", status_code=204)
async def delete_project(pid: int, confirm: str = "", with_backups: bool = False,
                         s: Session = Depends(get_session)):
    """Delete a project with all its instances: containers, databases, files and sources.
    `confirm` must repeat the project name. With `with_backups` its backups go too."""
    p = _get(s, Project, pid)
    if confirm != p.name:
        raise HTTPException(400, "per eliminare il progetto scrivi esattamente il suo nome")
    pname, branches, branch_ids = p.name, [b.name for b in p.branches], [b.id for b in p.branches]
    await builder.stop_builds(branch_ids)
    s.expire_all()
    p = _get(s, Project, pid)
    rels = [bk.rel_path for bk in p.backups]
    s.delete(p)
    s.commit()

    async def cleanup():
        for b in branches:
            await destroy_branch(pname, b)
        if with_backups:
            for rel in rels:
                backups.delete_files(rel)
            folder = names.backups_dir() / pname
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
        await asyncio.sleep(SECOND_PASS_S)
        with SessionLocal() as s2:  # second pass, unless a new project took the same name
            if s2.scalar(select(Project).where(Project.name == pname)):
                return
        for b in branches:
            await destroy_branch(pname, b)

    spawn(cleanup())


# ---------- branches ----------
@router.post("/projects/{pid}/branches", response_model=BranchOut, status_code=201)
async def create_branch(pid: int, data: BranchCreate, s: Session = Depends(get_session)):
    p = _get(s, Project, pid)
    if any(b.name == data.name for b in p.branches):
        raise HTTPException(409, "branch già presente")
    b = Branch(project_id=p.id, name=data.name, stage=data.stage)
    s.add(b)
    s.commit()
    builder.queue_build(s, b, "create", message="nuovo branch")
    s.refresh(b)
    return branch_out(b)


@router.patch("/branches/{bid}", response_model=BranchOut)
def update_branch(bid: int, data: BranchUpdate, s: Session = Depends(get_session)):
    b = _get(s, Branch, bid)
    if data.stage and (data.stage == "prod") != (b.stage == "prod"):
        raise HTTPException(400, "la produzione non si sposta: unisci il branch con /merge")
    if data.stage and data.stage != b.stage:
        b.stage = data.stage
        b.refresh_from_prod = data.stage == "staging"
    if data.refresh_from_prod is not None:
        b.refresh_from_prod = data.refresh_from_prod
    if data.auto_build is not None:
        b.auto_build = data.auto_build
    s.commit()
    return branch_out(b)


@router.delete("/branches/{bid}", status_code=204)
async def delete_branch(bid: int, s: Session = Depends(get_session)):
    b = _get(s, Branch, bid)
    if b.stage == "prod":
        raise HTTPException(400, "il branch di produzione non si elimina")
    pname, bname = b.project.name, b.name
    s.delete(b)
    s.commit()
    spawn(destroy_branch(pname, bname))


@router.post("/branches/{bid}/rename", response_model=BuildOut, status_code=202)
async def rename_branch(bid: int, data: BranchRename, s: Session = Depends(get_session)):
    """Follow a branch renamed on GitHub: the instance (database, files, history, backups) moves to
    the new name, after a safety backup. The new branch must already exist on GitHub."""
    b = _get(s, Branch, bid)
    new = data.name.strip()
    if new == b.name:
        raise HTTPException(400, "il nome e' gia' questo")
    if ".." in new or new.endswith((".lock", "/", ".")):
        raise HTTPException(422, "nome di branch non valido")
    if builder.busy(b.id):
        raise HTTPException(409, "c'e' una build in corso su questo branch: aspetta che finisca")
    other = next((x for x in b.project.branches if x.name == new), None)
    if other is not None:
        if other.stage == "prod" or not data.replace:
            raise HTTPException(409, f"esiste gia' un branch {new} in Forgia"
                                     + ("" if other.stage == "prod" else ": confermi di sostituirlo?"))
        pname = b.project.name
        await builder.stop_builds([other.id])
        s.delete(s.get(Branch, other.id))
        s.commit()
        await destroy_branch(pname, new)
        s.refresh(b)
    bd = Build(branch_id=b.id, message=f"rinomina {b.name} -> {new}"[:300], trigger="rename")
    s.add(bd)
    s.commit()
    builder.track(b.id, spawn(builder.run_rename(bd.id, new)))
    return BuildOut.model_validate(bd)


@router.post("/branches/{bid}/merge", response_model=BuildOut, status_code=202)
async def merge_into_production(bid: int, s: Session = Depends(get_session)):
    """Promote a branch: merge it into the production branch on GitHub, then deploy."""
    b = _get(s, Branch, bid)
    p = b.project
    prod = next((x for x in p.branches if x.stage == "prod"), None)
    if b.stage == "prod" or prod is None:
        raise HTTPException(400, "serve un branch diverso dalla produzione")
    if not p.repo:
        raise HTTPException(400, "il progetto non ha un repository")
    sha = None
    if settings.runtime != "fake":
        if not p.git_token:
            raise HTTPException(400, "serve un token GitHub con permesso di scrittura")
        import httpx

        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(f"https://api.github.com/repos/{p.repo}/merges",
                             headers={"Authorization": f"Bearer {p.git_token}",
                                      "Accept": "application/vnd.github+json"},
                             json={"base": prod.name, "head": b.name,
                                   "commit_message": f"Merge {b.name} in {prod.name} (Forgia)"})
        if r.status_code == 409:
            raise HTTPException(409, "conflitto di merge: risolvilo su GitHub")
        if r.status_code not in (201, 204):
            raise HTTPException(502, f"GitHub ha risposto {r.status_code}: {r.text[:200]}")
        sha = r.json()["sha"] if r.status_code == 201 else None
    bd = builder.queue_build(s, prod, "merge", commit=sha, message=f"merge di {b.name}")
    return BuildOut.model_validate(bd)


@router.get("/branches/{bid}/builds", response_model=list[BuildOut])
def list_builds(bid: int, limit: int = 30, s: Session = Depends(get_session)):
    return s.scalars(select(Build).where(Build.branch_id == bid).order_by(Build.id.desc()).limit(limit)).all()


@router.post("/branches/{bid}/builds", response_model=BuildOut, status_code=202)
async def rebuild(bid: int, s: Session = Depends(get_session)):
    b = _get(s, Branch, bid)
    return BuildOut.model_validate(builder.queue_build(s, b, "manual", message="ricostruzione manuale"))


@router.post("/branches/{bid}/reset", response_model=BuildOut, status_code=202)
async def reset_database(bid: int, s: Session = Depends(get_session)):
    """Drop the branch database (production: after a backup) and rebuild it from scratch."""
    b = _get(s, Branch, bid)
    bd = builder.queue_build(s, b, "reset", message="database ricreato da zero", reset_db=True)
    return BuildOut.model_validate(bd)


IMPORT_NAME = re.compile(r"^[\w.-]+\.zip$")


def _import_file(name: str):
    if not IMPORT_NAME.match(name) or name.startswith("."):
        raise HTTPException(400, "nome di file non valido")
    path = builder.imports_dir() / name
    if not path.is_file():
        raise HTTPException(404, "file non trovato: caricalo prima con importa-odoosh.cmd")
    return path


@router.get("/imports")
def list_imports():
    """Odoo.sh backups uploaded to the server, ready to import, and the free disk space."""
    d = builder.imports_dir()
    d.mkdir(parents=True, exist_ok=True)
    files = sorted((f for f in d.iterdir() if f.is_file() and f.suffix == ".zip"),
                   key=lambda f: f.stat().st_mtime, reverse=True)
    return {"files": [{"name": f.name, "size_bytes": f.stat().st_size,
                       "modified": datetime.fromtimestamp(f.stat().st_mtime, timezone.utc).isoformat()}
                      for f in files],
            "free_bytes": shutil.disk_usage(d).free}


@router.delete("/imports/{name}", status_code=204)
def delete_import(name: str):
    _import_file(name).unlink()


# Upload from the console in chunks: a multi-GB zip survives a dropped connection (the upload
# resumes from what the server already has) and no single request is long enough to time out.
UPLOAD_ID = re.compile(r"^[0-9a-f]{16}$")


class UploadStart(BaseModel):
    name: str
    size: int
    modified: int = 0


def _part(uid: str):
    if not UPLOAD_ID.match(uid):
        raise HTTPException(400, "caricamento non valido")
    return builder.imports_dir() / f".upload-{uid}.part"


@router.post("/imports/upload")
def upload_start(data: UploadStart):
    """Start (or resume) an upload: the same file gets the same id, and `received` says where to go on."""
    import hashlib
    import time
    if not data.name.lower().endswith(".zip"):
        raise HTTPException(400, "serve lo zip scaricato da Odoo.sh")
    d = builder.imports_dir()
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob(".upload-*.part"):  # abandoned uploads
        if time.time() - old.stat().st_mtime > 2 * 86400:
            old.unlink(missing_ok=True)
    uid = hashlib.sha1(f"{data.name}|{data.size}|{data.modified}".encode()).hexdigest()[:16]
    part = _part(uid)
    received = part.stat().st_size if part.exists() else 0
    if received > data.size:
        part.unlink()
        received = 0
    free = shutil.disk_usage(d).free
    if data.size - received > free - 512 * 1024**2:
        raise HTTPException(507, f"spazio insufficiente sul server: liberi {free / 1024**3:.1f} GB, "
                                 f"il file e' {data.size / 1024**3:.1f} GB")
    return {"id": uid, "received": received, "free_bytes": free}


@router.put("/imports/upload/{uid}")
async def upload_chunk(uid: str, request: Request, offset: int):
    part = _part(uid)
    have = part.stat().st_size if part.exists() else 0
    if offset != have:  # out of step (e.g. a retried chunk that had already arrived): tell where we are
        return {"received": have, "resync": True}
    with open(part, "ab") as f:
        async for chunk in request.stream():
            f.write(chunk)
    return {"received": part.stat().st_size}


@router.post("/imports/upload/{uid}/finish")
def upload_finish(uid: str):
    import zipfile
    from datetime import datetime as dt
    part = _part(uid)
    if not part.exists():
        raise HTTPException(404, "caricamento non trovato")
    try:
        with zipfile.ZipFile(part) as z:
            names = z.namelist()
    except zipfile.BadZipFile:
        part.unlink()
        raise HTTPException(400, "il file non e' uno zip valido (caricamento incompleto?)") from None
    if not any(n.rsplit("/", 1)[-1] == "dump.sql" or n.endswith(".dump") for n in names):
        part.unlink()
        raise HTTPException(400, "nello zip non c'e' dump.sql: serve un backup scaricato da Odoo.sh")
    name = f"odoosh-{dt.now():%Y%m%d-%H%M%S}.zip"
    part.rename(builder.imports_dir() / name)
    return {"name": name, "filestore": any(n.startswith("filestore/") for n in names)}


class ImportIn(BaseModel):
    file: str
    delete_after: bool = True


@router.post("/branches/{bid}/import", response_model=BuildOut, status_code=202)
async def import_odoosh(bid: int, data: ImportIn, s: Session = Depends(get_session)):
    """Replace the branch database and files with an Odoo.sh backup (always neutralized)."""
    b = _get(s, Branch, bid)
    _import_file(data.file)
    bd = builder.queue_build(s, b, "import", message=f"importazione da Odoo.sh ({data.file})",
                             import_file=data.file, delete_import=data.delete_after)
    return BuildOut.model_validate(bd)


@router.get("/builds/{build_id}", response_model=BuildDetail)
def get_build(build_id: int, after: int | None = None, s: Session = Depends(get_session)):
    """With ?after=N only the log lines from N on: a long build log is not resent every poll."""
    bd = _get(s, Build, build_id)
    out = BuildDetail.model_validate(bd)
    lines = list(builder.ACTIVE[build_id].lines) if build_id in builder.ACTIVE else (bd.log or "").split("\n")
    if lines == [""]:
        lines = []
    start = min(max(after or 0, 0), len(lines))
    out.log, out.offset, out.total_lines = "\n".join(lines[start:]), start, len(lines)
    return out


@router.get("/branches/{bid}/logs")
def runtime_logs(bid: int, tail: int = 200, s: Session = Depends(get_session)):
    b = _get(s, Branch, bid)
    return {"logs": get_runtime().logs(names.container(b.project.name, b.name), min(tail, 5000))}


@router.get("/branches/{bid}/metrics")
def metrics(bid: int, s: Session = Depends(get_session)):
    b = _get(s, Branch, bid)
    return get_runtime().stats(names.container(b.project.name, b.name))


@router.get("/branches/{bid}/metrics/history")
async def metrics_history(bid: int, frm: str | None = None, to: str | None = None,
                          s: Session = Depends(get_session)):
    from . import metrics, system
    _get(s, Branch, bid)
    start, end = system._range(frm, to)
    return await asyncio.to_thread(metrics.history, f"b:{bid}", start, end)


# ---------- backups ----------
@router.get("/projects/{pid}/backups", response_model=list[BackupOut])
def list_backups(pid: int, s: Session = Depends(get_session)):
    return _get(s, Project, pid).backups


@router.post("/projects/{pid}/backups", response_model=BackupOut, status_code=201)
async def create_backup(pid: int, data: BackupCreate | None = None, s: Session = Depends(get_session)):
    p = _get(s, Project, pid)
    bid = data.branch_id if data else None
    b = _get(s, Branch, bid) if bid else next((x for x in p.branches if x.stage == "prod"), None)
    if b is None or b.project_id != p.id:
        raise HTTPException(400, "branch non valido")
    try:
        backup_id = await backups.backup(p.id, p.name, b.name, "manual")
    except RuntimeError as e:
        raise HTTPException(409, str(e)) from e
    s.expire_all()
    return s.get(Backup, backup_id)


@router.post("/backups/{backup_id}/restore", response_model=BuildOut, status_code=202)
async def restore_backup(backup_id: int, data: RestoreIn | None = None, s: Session = Depends(get_session)):
    bk = _get(s, Backup, backup_id)
    if bk.status != "done":
        raise HTTPException(400, "backup non completo")
    if data and data.branch_id:
        target = _get(s, Branch, data.branch_id)
    else:
        target = next((x for x in bk.project.branches if x.name == bk.branch_name), None)
    if target is None or target.project_id != bk.project_id:
        raise HTTPException(400, "branch di destinazione non valido")
    bd = builder.queue_build(s, target, "restore", message=f"ripristino backup {bk.id}",
                             restore_backup_id=bk.id)
    return BuildOut.model_validate(bd)


@router.get("/backups/{backup_id}/download")
def download_backup(backup_id: int, part: str = "db", s: Session = Depends(get_session)):
    """The database dump (part=db, pg_dump custom format) or the files (part=files, .tgz) of a backup,
    e.g. to work locally on a copy of the (neutralized) staging data."""
    from fastapi.responses import FileResponse
    bk = _get(s, Backup, backup_id)
    if bk.status != "done":
        raise HTTPException(400, "backup non completo")
    ext = {"db": ".dump", "files": ".tgz"}.get(part)
    if not ext:
        raise HTTPException(400, "part deve essere db o files")
    path = names.backups_dir() / (bk.rel_path + ext)
    if not path.is_file():
        raise HTTPException(404, "file del backup non trovato sul server")
    return FileResponse(path, filename=f"{bk.project.name}-{names.slug(bk.branch_name)}-{bk.id}{ext}",
                        media_type="application/octet-stream")


@router.delete("/backups/{backup_id}", status_code=204)
def delete_backup(backup_id: int, s: Session = Depends(get_session)):
    bk = _get(s, Backup, backup_id)
    backups.delete_files(bk.rel_path)
    s.delete(bk)
    s.commit()


# ---------- websockets ----------
@ws_router.websocket("/builds/{build_id}")
async def ws_build_log(ws: WebSocket, build_id: int):
    """Sends the log so far, then new lines live; closes when the build ends."""
    await ws.accept()
    if not await ws_authorized(ws):
        return
    try:
        while (live := builder.ACTIVE.get(build_id)) is None:
            with SessionLocal() as s:
                bd = s.get(Build, build_id)
                status, text = (bd.status, bd.log) if bd else ("missing", "")
            if status != "queued":  # finished (or unknown): send the stored log
                if text:
                    await ws.send_text(text)
                await ws.close()
                return
            await asyncio.sleep(0.5)  # waiting for another build on the same branch
    except WebSocketDisconnect:
        return
    q = bus.subscribe(live.channel)  # same tick as the snapshot: no lines lost
    try:
        if live.lines:
            await ws.send_text("\n".join(live.lines))
        while (msg := await q.get()) != builder.END:
            await ws.send_text(msg)
        await ws.close()
    except WebSocketDisconnect:
        pass
    finally:
        bus.unsubscribe(live.channel, q)


@ws_router.websocket("/branches/{bid}/shell")
async def ws_shell(ws: WebSocket, bid: int):
    """One command per message, run with bash inside the branch container."""
    await ws.accept()
    if not await ws_authorized(ws):
        return
    with SessionLocal() as s:
        b = s.get(Branch, bid)
        cname = names.container(b.project.name, b.name) if b else None
        # psql works out of the box: psql -c "select ..." on this branch's database
        env = {"PGHOST": settings.pg_container, "PGUSER": settings.pg_user, "PGPASSWORD": settings.pg_password,
               "PGDATABASE": names.db_name(b.project.name, b.name), "PAGER": "cat"} if b else {}
    if cname is None:
        await ws.close(code=4404)
        return
    try:
        while True:
            cmd = (await ws.receive_text()).strip()
            if not cmd:
                continue
            code, out = await asyncio.to_thread(get_runtime().exec, cname, cmd, env)
            await ws.send_json({"cmd": cmd, "exit_code": code, "output": out[-200_000:]})
    except WebSocketDisconnect:
        pass
