import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy import update

from . import api, backups, metrics, names, system, webhooks
from .config import settings
from .db import SessionLocal, add_missing_columns, engine
from .models import Base, Build, utcnow
from .runtime import get_runtime
from .tasks import spawn

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("forgia")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    for col in add_missing_columns(Base):
        log.info("database: aggiunta colonna %s", col)
    # Postgres (another user) writes dumps here, so the folder must be writable by it
    bdir = names.backups_dir()
    bdir.mkdir(parents=True, exist_ok=True)
    (bdir / "imports").mkdir(exist_ok=True)
    try:
        os.chmod(bdir, 0o777)
    except PermissionError:
        log.warning("impossibile rendere scrivibile %s", bdir)
    with SessionLocal() as s:  # builds cut short by a restart
        s.execute(update(Build).where(Build.status.in_(("queued", "running")))
                  .values(status="failed", finished_at=utcnow(), log=Build.log + "\nInterrotta da un riavvio."))
        s.commit()
    try:
        get_runtime().ensure_network()
    except Exception:
        log.exception("Docker non raggiungibile: controlla /var/run/docker.sock")
    sched = spawn(backups.scheduler())
    sampler = spawn(metrics.sampler())
    yield
    sched.cancel()
    sampler.cancel()


app = FastAPI(title="Forgia", version="0.1.0", lifespan=lifespan,
              description="Hosting gestito per Odoo: progetti, branch, build, backup.")
app.include_router(api.router)
app.include_router(system.router)
app.include_router(api.ws_router)
app.include_router(webhooks.router)


@app.get("/api/health", tags=["system"])
def health():
    return {"ok": True, "runtime": settings.runtime}


_web = Path(__file__).resolve().parent.parent / "web"
if _web.is_dir():
    app.mount("/", StaticFiles(directory=_web, html=True), name="web")
