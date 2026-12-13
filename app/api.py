import asyncio
import secrets
import shutil

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import backups, builder, bus, names
from .auth import require_token, ws_authorized
from .config import settings
from .db import SessionLocal, get_session
from .models import Backup, Branch, Build, Project
from .runtime import get_runtime
from .schemas import (BackupCreate, BackupOut, BranchCreate, BranchOut, BranchUpdate, BuildDetail,
                      BuildOut, ProjectCreate, ProjectOut, ProjectUpdate, RestoreIn)
from .tasks import spawn

router = APIRouter(prefix="/api", dependencies=[Depends(require_token)])
ws_router = APIRouter(prefix="/api/ws")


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
    out.branches = [branch_out(b) for b in p.branches]
    return out


async def destroy_branch(project: str, branch: str) -> None:
    rt = get_runtime()
    cname = names.container(project, branch)
    for name in (cname, cname + "-task", cname + "-fs"):
        await asyncio.to_thread(rt.remove, name)
    await asyncio.to_thread(rt.drop_db, names.db_name(project, branch))
    await asyncio.to_thread(rt.remove_volume, names.volume(project, branch))
    shutil.rmtree(names.src_dir(project, branch), ignore_errors=True)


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
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    s.commit()
    return project_out(p)


@router.delete("/projects/{pid}", status_code=204)
async def delete_project(pid: int, s: Session = Depends(get_session)):
    p = _get(s, Project, pid)
    pname, branches = p.name, [b.name for b in p.branches]
    s.delete(p)
    s.commit()

    async def cleanup():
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


@router.get("/builds/{build_id}", response_model=BuildDetail)
def get_build(build_id: int, s: Session = Depends(get_session)):
    bd = _get(s, Build, build_id)
    out = BuildDetail.model_validate(bd)
    if build_id in builder.ACTIVE:
        out.log = "\n".join(builder.ACTIVE[build_id].lines)
    return out


@router.get("/branches/{bid}/logs")
def runtime_logs(bid: int, tail: int = 200, s: Session = Depends(get_session)):
    b = _get(s, Branch, bid)
    return {"logs": get_runtime().logs(names.container(b.project.name, b.name), min(tail, 5000))}


@router.get("/branches/{bid}/metrics")
def metrics(bid: int, s: Session = Depends(get_session)):
    b = _get(s, Branch, bid)
    return get_runtime().stats(names.container(b.project.name, b.name))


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
    if cname is None:
        await ws.close(code=4404)
        return
    try:
        while True:
            cmd = (await ws.receive_text()).strip()
            if not cmd:
                continue
            code, out = await asyncio.to_thread(get_runtime().exec, cname, cmd)
            await ws.send_json({"cmd": cmd, "exit_code": code, "output": out[-200_000:]})
    except WebSocketDisconnect:
        pass
