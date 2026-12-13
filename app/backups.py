"""Database + filestore backups, filestore helpers and the daily backup scheduler."""
import asyncio
import logging
from collections.abc import Callable
from datetime import datetime, timedelta

from sqlalchemy import select

from . import names
from .config import settings
from .db import SessionLocal
from .models import Backup, Branch, Project, utcnow
from .runtime import get_runtime

log = logging.getLogger("forgia")
_quiet: Callable[[str], None] = lambda _l: None


def _helper(name: str, script: str, volumes: dict, out: Callable[[str], None]) -> None:
    rc = get_runtime().run_task(name, settings.helper_image, ["sh", "-c", script], {}, volumes, out)
    if rc != 0:
        raise RuntimeError(f"operazione sul filestore fallita ({rc})")


async def copy_filestore(src_project: str, src_branch: str, dst_project: str, dst_branch: str,
                         out: Callable[[str], None] = _quiet) -> None:
    sdb, ddb = names.db_name(src_project, src_branch), names.db_name(dst_project, dst_branch)
    script = (f"rm -rf /dst/filestore/{ddb} && mkdir -p /dst/filestore && "
              f"if [ -d /src/filestore/{sdb} ]; then cp -a /src/filestore/{sdb} /dst/filestore/{ddb}; fi && "
              "chown -R $(stat -c %u:%g /dst) /dst/filestore")
    vols = {names.volume(src_project, src_branch): {"bind": "/src", "mode": "ro"},
            names.volume(dst_project, dst_branch): {"bind": "/dst", "mode": "rw"}}
    await asyncio.to_thread(_helper, names.container(dst_project, dst_branch) + "-fs", script, vols, out)


async def restore_filestore(project: str, branch: str, rel: str, out: Callable[[str], None] = _quiet) -> None:
    db = names.db_name(project, branch)
    script = (f"rm -rf /fs/filestore/{db} && mkdir -p /fs/filestore/{db} && "
              f"tar xzf /backups/{rel}.tgz -C /fs/filestore/{db} && chown -R $(stat -c %u:%g /fs) /fs/filestore")
    vols = {names.volume(project, branch): {"bind": "/fs", "mode": "rw"},
            str(names.backups_dir()): {"bind": "/backups", "mode": "ro"}}
    await asyncio.to_thread(_helper, names.container(project, branch) + "-fs", script, vols, out)


async def _tar_filestore(project: str, branch: str, rel: str, out: Callable[[str], None]) -> None:
    db = names.db_name(project, branch)
    script = (f"mkdir -p $(dirname /backups/{rel}) /tmp/empty && "
              f"if [ -d /fs/filestore/{db} ]; then tar czf /backups/{rel}.tgz -C /fs/filestore/{db} .; "
              f"else tar czf /backups/{rel}.tgz -C /tmp/empty .; fi")
    vols = {names.volume(project, branch): {"bind": "/fs", "mode": "ro"},
            str(names.backups_dir()): {"bind": "/backups", "mode": "rw"}}
    await asyncio.to_thread(_helper, names.container(project, branch) + "-fs", script, vols, out)


async def backup(project_id: int, project: str, branch: str, kind: str,
                 out: Callable[[str], None] = _quiet) -> int:
    """Dump database + filestore of a branch. Returns the Backup id; raises on failure."""
    rt = get_runtime()
    rel = f"{project}/{datetime.now():%Y%m%d-%H%M%S}-{names.slug(branch)[:30]}-{kind}"
    with SessionLocal() as s:
        bk = Backup(project_id=project_id, branch_name=branch, kind=kind, rel_path=rel)
        s.add(bk)
        s.commit()
        bid = bk.id
    status = "failed"
    try:
        db = names.db_name(project, branch)
        if not await asyncio.to_thread(rt.db_exists, db):
            raise RuntimeError(f"il database {db} non esiste")
        out(f"Backup {kind}: dump di {db}")
        await asyncio.to_thread(rt.dump_db, db, rel + ".dump")
        if settings.runtime != "fake":
            await _tar_filestore(project, branch, rel, out)
        status = "done"
        out("Backup completato")
    finally:
        size = sum(p.stat().st_size for ext in (".dump", ".tgz")
                   if (p := names.backups_dir() / (rel + ext)).exists())
        with SessionLocal() as s:
            bk = s.get(Backup, bid)
            bk.status, bk.size_bytes = status, size
            s.commit()
    return bid


def delete_files(rel: str) -> None:
    for ext in (".dump", ".tgz"):
        (names.backups_dir() / (rel + ext)).unlink(missing_ok=True)


def prune() -> int:
    """Remove automatic backups older than the retention period (manual ones are kept)."""
    limit = utcnow() - timedelta(days=settings.backup_retention_days)
    with SessionLocal() as s:
        old = s.scalars(select(Backup).where(Backup.created_at < limit, Backup.kind != "manual")).all()
        for bk in old:
            delete_files(bk.rel_path)
            s.delete(bk)
        s.commit()
        return len(old)


async def daily_backups() -> None:
    if datetime.now().hour < settings.backup_hour:
        return
    since = utcnow() - timedelta(hours=20)
    with SessionLocal() as s:
        rows = s.execute(select(Project.id, Project.name, Branch.name)
                         .join(Branch).where(Branch.stage == "prod")).all()
        todo = [r for r in rows if not s.scalar(select(Backup.id).where(
            Backup.project_id == r[0], Backup.kind == "daily", Backup.status == "done",
            Backup.created_at > since))]
    for pid, pname, bname in todo:
        try:
            await backup(pid, pname, bname, "daily")
        except Exception:
            log.exception("daily backup failed for %s", pname)
    prune()


async def scheduler() -> None:
    while True:
        try:
            await daily_backups()
        except Exception:
            log.exception("backup scheduler error")
        await asyncio.sleep(600)
