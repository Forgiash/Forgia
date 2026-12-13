"""Build pipeline, modelled on how Odoo.sh treats each kind of branch:

- dev:      fresh database every build, demo data, tests of the repo modules
- staging:  copy of production (neutralized) on first build or when asked, then module update
- prod:     backup, module update; if the update fails the backup and the previous code come back
"""
import asyncio
import re
import time
from collections import defaultdict
from types import SimpleNamespace

from sqlalchemy import select

from . import backups, bus, gitops, names, odoo
from .config import settings
from .db import SessionLocal
from .models import Backup, Branch, Build, utcnow
from .runtime import get_runtime
from .tasks import spawn

_locks: dict[int, asyncio.Lock] = defaultdict(asyncio.Lock)
ACTIVE: dict[int, "BuildLog"] = {}  # running builds, for live log streaming
ERROR_RE = re.compile(r" (ERROR|CRITICAL) ")
END = "\x00END"


def snapshot(obj) -> SimpleNamespace:
    return SimpleNamespace(**{c.name: getattr(obj, c.name) for c in obj.__table__.columns})


class BuildLog:
    def __init__(self, build_id: int) -> None:
        self.build_id = build_id
        self.lines: list[str] = []
        self.errors = 0
        self.loop = asyncio.get_running_loop()
        self.channel = f"build:{build_id}"

    def write(self, line: str) -> None:
        line = line.rstrip()
        if ERROR_RE.search(line):
            self.errors += 1
        text = f"{time.strftime('%H:%M:%S')} {line}"
        self.lines.append(text)
        bus.publish(self.channel, text)

    def threadsafe(self):
        return lambda line: self.loop.call_soon_threadsafe(self.write, line)

    def save(self, **fields) -> None:
        with SessionLocal() as s:
            bd = s.get(Build, self.build_id)
            if bd is None:
                return
            bd.log = "\n".join(self.lines[-20000:])
            for k, v in fields.items():
                setattr(bd, k, v)
            s.commit()

    async def flush_loop(self) -> None:
        while True:
            await asyncio.sleep(1.5)
            self.save()


def queue_build(s, branch: Branch, trigger: str, commit: str | None = None, message: str = "",
                author: str = "", restore_backup_id: int | None = None, reset_db: bool = False) -> Build:
    bd = Build(branch_id=branch.id, commit=commit, message=message[:300], author=author[:120], trigger=trigger)
    s.add(bd)
    s.commit()
    spawn(run_build(bd.id, restore_backup_id, reset_db))
    return bd


async def _drop_database(p, b, log: BuildLog) -> None:
    rt = get_runtime()
    await asyncio.to_thread(rt.remove, names.container(p.name, b.name))
    await asyncio.to_thread(rt.drop_db, names.db_name(p.name, b.name))
    await asyncio.to_thread(rt.remove_volume, names.volume(p.name, b.name))
    log.write("Database e file dell'istanza rimossi")


async def run_build(build_id: int, restore_backup_id: int | None = None, reset_db: bool = False) -> str:
    with SessionLocal() as s:
        branch_id = s.get(Build, build_id).branch_id
    async with _locks[branch_id]:
        log = BuildLog(build_id)
        ACTIVE[build_id] = log
        log.save(status="running", started_at=utcnow())
        flusher = spawn(log.flush_loop())
        status = "failed"
        try:
            status = await _pipeline(build_id, log, restore_backup_id, reset_db)
        except Exception as e:  # noqa: BLE001 - every failure ends up in the build log
            log.write(f"ERRORE: {e}")
        finally:
            flusher.cancel()
            log.write(f"Build terminata: {status}")
            log.save(status=status, finished_at=utcnow())
            ACTIVE.pop(build_id, None)
            bus.publish(log.channel, END)
    return status


async def _odoo(p, b, cmd: list[str], log: BuildLog) -> tuple[int, int]:
    """Run a one-shot Odoo command; returns (exit code, error lines)."""
    before = log.errors
    log.write("$ " + " ".join(cmd))
    rc = await asyncio.to_thread(get_runtime().run_task, names.container(p.name, b.name) + "-task",
                                 odoo.image(p), cmd, odoo.env(), odoo.volumes(p, b), log.threadsafe())
    await asyncio.sleep(0)  # let queued log lines land before counting
    return rc, log.errors - before


FAIL_PATTERNS = [
    re.compile(r"Module loading (\w+) failed"),
    re.compile(r'(?:install|load) module "(\w+)"'),
    re.compile(r"odoo\.addons\.(\w+)\."),
]
LOADING_RE = re.compile(r"Loading module (\w+) \(")


def _failed_module(lines: list[str], candidates: set[str]) -> str | None:
    """The repository module responsible for a failed Odoo run, read from its log."""
    for pat in FAIL_PATTERNS:
        for line in reversed(lines):
            for m in pat.findall(line):
                if m in candidates:
                    return m
    for line in reversed(lines):  # last module Odoo started loading
        m = LOADING_RE.search(line)
        if m:
            return m.group(1) if m.group(1) in candidates else None
    return None


def _dependents(module: str, modules: list[str], repo_dir) -> set[str]:
    deps = {m: set(odoo.read_depends(repo_dir / m) or []) for m in modules}
    out, changed = {module}, True
    while changed:
        changed = False
        for m, d in deps.items():
            if m not in out and d & out:
                out.add(m)
                changed = True
    return out


async def _init_db(p, b, modules: list[str], base_deps: list[str], with_demo: bool, tests: bool,
                   log: BuildLog, repo_dir=None, max_skips: int = 20) -> int:
    """New database in two passes, like a production that grew over time:
    first the Odoo/Enterprise modules the repository needs, then the repository's modules.
    Repository modules that cannot be installed on a fresh database are skipped (with the ones
    that depend on them) and the second pass is retried from a copy of the first."""
    rt, T = get_runtime(), asyncio.to_thread
    db = names.db_name(p.name, b.name)
    if base_deps and modules:
        log.write(f"Passo 1: {len(base_deps)} moduli di Odoo/Enterprise richiesti dalle personalizzazioni")
        rc, _ = await _odoo(p, b, odoo.init_cmd(p, b, base_deps, with_demo=with_demo, tests=False), log)
        if rc != 0:
            return rc
    if not modules:
        rc, _ = await _odoo(p, b, odoo.init_cmd(p, b, [], with_demo=with_demo, tests=False), log)
        return rc
    snapshot = db[:55] + "_pass1"
    have_snapshot = False
    skipped: dict[str, str] = {}
    todo = list(modules)
    try:
        if repo_dir is not None:
            await T(rt.copy_db, db, snapshot)
            have_snapshot = True
        while True:
            log.write(f"Passo 2: {len(todo)} moduli del repository")
            start = len(log.lines)
            rc, _ = await _odoo(p, b, odoo.init_cmd(p, b, todo, with_demo=with_demo, tests=tests), log)
            if rc == 0 or not have_snapshot or len(skipped) >= max_skips:
                break
            bad = _failed_module(log.lines[start:], set(todo))
            if not bad:
                log.write("Non riesco a capire quale modulo ha causato l'errore: mi fermo qui")
                break
            drop = _dependents(bad, todo, repo_dir) & set(todo)
            for m in sorted(drop):
                skipped[m] = "errore in installazione" if m == bad else f"dipende da {bad}"
            todo = [m for m in todo if m not in drop]
            log.write(f"ATTENZIONE: salto {bad}" + (f" e {len(drop) - 1} moduli che ne dipendono" if len(drop) > 1 else "")
                      + "; riparto dal passo 1 salvato")
            await T(rt.drop_db, db)
            await T(rt.copy_db, snapshot, db)
    finally:
        if have_snapshot:
            await T(rt.drop_db, snapshot)
    if skipped:
        log.write(f"RIEPILOGO: {len(skipped)} moduli non installati (da correggere nel repository):")
        for m, why in sorted(skipped.items()):
            log.write(f"  - {m}: {why}")
    return rc


async def start_service(p, b, log: BuildLog) -> bool:
    rt, cname = get_runtime(), names.container(p.name, b.name)
    await asyncio.to_thread(rt.start_service, cname, odoo.image(p), odoo.service_cmd(p, b),
                            odoo.env(), odoo.volumes(p, b), odoo.labels(p, b))
    log.write(f"Servizio avviato: {names.url(p.name, b.name, b.stage)}")
    if settings.runtime == "fake":
        return True
    import httpx

    deadline = time.monotonic() + settings.healthcheck_timeout
    async with httpx.AsyncClient(timeout=5) as c:
        while time.monotonic() < deadline:
            try:
                r = await c.get(f"http://{cname}:8069/web/login")
                if r.status_code < 500:
                    log.write("Controllo di salute superato")
                    return True
            except httpx.HTTPError:
                pass
            await asyncio.sleep(3)
    log.write("ERRORE: Odoo non risponde entro il tempo limite")
    return False


_core_cache: dict[str, set[str]] = {}


async def _core_modules(p, log: BuildLog) -> set[str]:
    """Names of the modules shipped in the Odoo image (community), cached per image."""
    img = odoo.image(p)
    if img not in _core_cache:
        names_found: list[str] = []
        rc = await asyncio.to_thread(
            get_runtime().run_task, names.container(p.name, "core-list"), img,
            ["sh", "-c", f"ls {odoo.BASE_ADDONS}"], {}, {}, names_found.append)
        if rc != 0 or not names_found:
            log.write("Elenco dei moduli di Odoo non disponibile: salto il controllo delle dipendenze")
            return set()
        _core_cache[img] = {n.strip() for n in names_found if n.strip()}
    return _core_cache[img]


async def _python_requirements(p, src, extra: list[str], log: BuildLog) -> None:
    """Like Odoo.sh: install requirements.txt (and the modules' python deps) in a project image."""
    import hashlib

    req = src / "requirements.txt"
    data = req.read_bytes() if req.is_file() else b""
    if not data.strip() and not extra:
        return
    extra_txt = ("\n".join(extra) + "\n").encode() if extra else b""
    base = f"{settings.odoo_image}:{p.odoo_version}"
    recipe = data + extra_txt + base.encode() + odoo.REQUIREMENTS_SCRIPT.encode()
    tag = f"forgia-{p.name}:{p.odoo_version}-{hashlib.sha1(recipe).hexdigest()[:10]}"
    rt = get_runtime()
    if not await asyncio.to_thread(rt.image_exists, tag):
        if extra:
            log.write(f"Librerie dichiarate nei moduli: {', '.join(extra)}")
        log.write(f"Preparo l'immagine con le librerie Python: {tag}")
        files = {"Dockerfile": odoo.requirements_dockerfile(base).encode(), "requirements.txt": data,
                 "extra.txt": extra_txt, "install-requirements.sh": odoo.REQUIREMENTS_SCRIPT.encode()}
        await asyncio.to_thread(rt.build_image, tag, files, log.threadsafe())
    else:
        log.write(f"Librerie Python gia' pronte nell'immagine {tag}")
    p.custom_image = tag


async def _restore(p, b, backup_id: int, log: BuildLog) -> None:
    with SessionLocal() as s:
        bk = s.get(Backup, backup_id)
        rel = bk.rel_path
    rt = get_runtime()
    log.write(f"Ripristino del backup {rel}")
    await asyncio.to_thread(rt.restore_db, names.db_name(p.name, b.name), rel + ".dump")
    if settings.runtime != "fake":
        await backups.restore_filestore(p.name, b.name, rel, log.write)


async def _pipeline(build_id: int, log: BuildLog, restore_backup_id: int | None, reset_db: bool = False) -> str:
    rt, T = get_runtime(), asyncio.to_thread
    with SessionLocal() as s:
        bd = s.get(Build, build_id)
        b, p = snapshot(bd.branch), snapshot(bd.branch.project)
        commit = bd.commit
        prev_commit = s.scalar(select(Build.commit).where(
            Build.branch_id == b.id, Build.status.in_(("success", "warning")), Build.id < build_id
        ).order_by(Build.id.desc()))
        prod = next((snapshot(x) for x in bd.branch.project.branches if x.stage == "prod"), None)

    db, cname = names.db_name(p.name, b.name), names.container(p.name, b.name)
    log.write(f"Progetto {p.name} · branch {b.name} ({b.stage}) · Odoo {p.odoo_version} {p.edition}")
    await T(rt.ensure_network)

    src = names.src_dir(p.name, b.name)
    sha, author, subject = await gitops.checkout(p, b.name, src, commit, log.write)
    with SessionLocal() as s:
        bd = s.get(Build, build_id)
        bd.commit = sha or bd.commit
        bd.author = bd.author or author
        bd.message = bd.message or subject
        s.commit()
    modules = odoo.detect_modules(odoo.addons_dir(p, b))
    log.write(f"Moduli nel repository: {', '.join(modules) or 'nessuno'}")
    if modules:
        available = await _core_modules(p, log) | odoo.enterprise_modules(p)
        if available:
            modules, skipped = odoo.installable(odoo.addons_dir(p, b), available)
            if skipped:
                log.write(f"ATTENZIONE: {len(skipped)} moduli del repository saltati per dipendenze mancanti:")
                for m, why in sorted(skipped.items()):
                    log.write(f"  - {m}: {why}")
    # python libraries: requirements.txt + external_dependencies of every module that will be
    # installed, including the Enterprise modules pulled in by the repository's ones
    dirs = [odoo.addons_dir(p, b)] + ([odoo.enterprise_dir(p)] if odoo.enterprise_dir(p) else [])
    closure = odoo.dependency_closure(modules, dirs)
    repo_set = set(modules)
    base_deps = sorted(m for m in closure if m not in repo_set and m != "base")
    extra = sorted({d for folder in dirs for d in odoo.manifest_python_deps(folder, closure)}, key=str.lower)
    await _python_requirements(p, src, extra, log)

    await T(rt.stop, cname)
    rc, pre_backup, fresh = 0, None, False
    if reset_db and not restore_backup_id:
        log.write("Richiesto: ricreare il database da zero")
        if b.stage == "prod" and await T(rt.db_exists, db):
            await backups.backup(p.id, p.name, b.name, "pre-deploy", log.write)
        await _drop_database(p, b, log)

    if restore_backup_id:
        await _restore(p, b, restore_backup_id, log)
        if b.stage != "prod":
            rc, _ = await _odoo(p, b, odoo.neutralize_cmd(p, b), log)
        if rc == 0 and modules:
            rc, _ = await _odoo(p, b, odoo.update_cmd(p, b, modules), log)

    elif b.stage == "dev":
        log.write("Sviluppo: nuovo database con dati dimostrativi")
        await T(rt.remove, cname)
        await T(rt.drop_db, db)
        await T(rt.remove_volume, names.volume(p.name, b.name))
        rc = await _init_db(p, b, modules, base_deps, with_demo=True, tests=p.run_tests, log=log,
                            repo_dir=odoo.addons_dir(p, b))

    elif b.stage == "staging":
        if b.refresh_from_prod or not await T(rt.db_exists, db):
            if prod and await T(rt.db_exists, names.db_name(p.name, prod.name)):
                log.write(f"Staging: copia del database di produzione ({prod.name})")
                await T(rt.copy_db, names.db_name(p.name, prod.name), db)
                if settings.runtime != "fake":
                    await backups.copy_filestore(p.name, prod.name, p.name, b.name, log.write)
                rc, _ = await _odoo(p, b, odoo.neutralize_cmd(p, b), log)
            else:
                log.write("Staging: nessuna produzione da copiare, database nuovo")
                fresh = True
                rc = await _init_db(p, b, modules, base_deps, with_demo=False, tests=False, log=log,
                            repo_dir=odoo.addons_dir(p, b))
            with SessionLocal() as s:
                s.get(Branch, b.id).refresh_from_prod = False
                s.commit()
        if rc == 0 and modules:
            rc, _ = await _odoo(p, b, odoo.update_cmd(p, b, modules), log)

    else:  # prod
        if not await T(rt.db_exists, db):
            log.write("Produzione: creazione del database")
            fresh = True
            rc = await _init_db(p, b, modules, base_deps, with_demo=False, tests=False, log=log,
                            repo_dir=odoo.addons_dir(p, b))
        else:
            pre_backup = await backups.backup(p.id, p.name, b.name, "pre-deploy", log.write)
            if modules:
                rc, _ = await _odoo(p, b, odoo.update_cmd(p, b, modules), log)

    if rc != 0:
        log.write(f"ERRORE: Odoo è uscito con codice {rc}")
        if fresh:
            log.write("Il database appena creato e' incompleto: lo rimuovo, la prossima build ripartira' da zero")
            await _drop_database(p, b, log)
        if b.stage == "prod" and pre_backup:
            log.write("Rollback: ripristino del backup e della versione precedente")
            await _restore(p, b, pre_backup, log)
            if prev_commit:
                await gitops.checkout(p, b.name, src, prev_commit, log.write)
            await start_service(p, b, log)
        return "failed"

    if not await start_service(p, b, log):
        return "failed"
    return "warning" if log.errors else "success"
