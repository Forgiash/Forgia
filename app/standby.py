"""Standby server ("server di riserva"): a second VPS, ideally in another datacenter, ready to take over.

How it works (warm standby, like Odoo.sh keeps a copy in another datacenter):
- Postgres: the standby keeps a streaming replica of forgia-postgres. It connects through an SSH tunnel
  (container forgia-tunnel on the standby) to 127.0.0.1:<pg_local_port> of this server, as the role
  forgia_replica, using the physical replication slot forgia_riserva (WAL kept here while it is behind,
  at most standby_wal_keep). A few seconds of data at most are lost.
- Files: every few minutes the standby copies with rsync over SSH Forgia's folder (sources, Enterprise,
  backups, certificate authority...), a consistent snapshot of the console's database and the attachments
  of every instance (the forgia-*-data volumes), then reports how it went (status.json).
- The standby's SSH key can only run /usr/local/sbin/forgia-gate here (forced command): read-only rsync
  of those folders, the snapshot, the status report, and "isola" (stop this server after a promotion).
- Promotion happens on the standby (its own small console, or promuovi-riserva.cmd from the PC): Postgres
  becomes read-write, Forgia starts there with this server's settings and restarts every instance from the
  data it has. Clients follow when the DNS name moves to the standby's IP.

This module serves both sides: the "Server di riserva" tab of the primary (settings.role == "primary")
and the status page + Promote button of the standby (settings.role == "standby")."""
import asyncio
import base64
import hashlib
import hmac
import json
import logging
import re
import secrets
import time
from datetime import timedelta
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select

from .auth import Actor, audit, require_admin
from .config import settings
from .db import SessionLocal
from .models import Branch, Build, Project, utcnow
from .runtime import get_runtime

log = logging.getLogger("forgia")
T = asyncio.to_thread

REPL_USER = "forgia_replica"
SLOT = "forgia_riserva"
KEY_COMMENT = "forgia-riserva"
GATE = "/usr/local/sbin/forgia-gate"
PAIR_HOURS = 24
INTERVALS = (2, 5, 10, 15, 30, 60)
REVIVE_FLAG = ".forgia-riattiva"   # in data_dir: written by riserva.sh when it promotes this server
PUBKEY_RE = re.compile(r"^ssh-ed25519 [A-Za-z0-9+/]{60,80}={0,2}$")
IP_RE = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")

router = APIRouter(prefix="/api/system/standby", dependencies=[Depends(require_admin)])
public = APIRouter(prefix="/api/standby")


# ---------------------------------------------------------------- shared helpers
def state_dir() -> Path:
    """Primary only: settings, status and snapshot for the standby (never copied to the standby)."""
    return Path(settings.data_dir) / "standby"


def _read_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def _write(path: Path, text: str, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text)
    tmp.chmod(mode)
    tmp.replace(path)


def config() -> dict:
    return _read_json(state_dir() / "config.json") or {}


def _save(cfg: dict) -> None:
    _write(state_dir() / "config.json", json.dumps(cfg, indent=1))
    # the gate on the host reads the interval as a plain number
    _write(state_dir() / "interval", f"{int(cfg.get('interval_min') or 5)}\n", 0o644)


def portable_domain(domain: str | None = None) -> bool:
    """A name of your own can move to the standby's IP; <ip>.sslip.io (or nip.io) contains the IP itself."""
    d = (domain or settings.base_domain).lower()
    return not re.search(r"(^|\.)(sslip|nip)\.io$", d)


def console_url() -> str:
    scheme = "https" if settings.cert_resolver else "http"
    port = f":{settings.public_port}" if settings.public_port else ""
    return f"{scheme}://console.{settings.base_domain}{port}"


def _not_standby() -> None:
    if settings.role == "standby":
        raise HTTPException(409, "questo server e' una riserva: la configurazione si fa sul server principale")


def _sqlite_file() -> str:
    url = settings.database_url
    return url.split("sqlite:///", 1)[1] if url.startswith("sqlite:///") else str(Path(settings.data_dir) / "forgia.db")


# ---------------------------------------------------------------- primary: Postgres side
def _prepare_postgres(password: str) -> None:
    """Replication role, pg_hba line and WAL limit. Idempotent."""
    rt = get_runtime()
    rows = rt.pg_admin("SHOW wal_level")
    if rows and rows[0][0] == "minimal":
        raise RuntimeError("Postgres non e' pronto per la replica (wal_level=minimal)")
    rt.pg_admin(f"DO $$ BEGIN IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '{REPL_USER}') THEN "
                f"CREATE ROLE {REPL_USER} WITH REPLICATION LOGIN; END IF; END $$")
    rt.pg_admin(f"ALTER ROLE {REPL_USER} WITH REPLICATION LOGIN PASSWORD '{password}'")  # hex only
    rt.pg_admin(f"ALTER SYSTEM SET max_slot_wal_keep_size = '{settings.standby_wal_keep}'")
    rt.pg_shell(f"grep -q '^host replication {REPL_USER} ' \"$PGDATA/pg_hba.conf\" || "
                f"echo 'host replication {REPL_USER} all scram-sha-256' >> \"$PGDATA/pg_hba.conf\"")
    rt.pg_admin("SELECT pg_reload_conf()")


def _new_slot() -> None:
    """A fresh slot for a fresh standby (its base backup starts from now)."""
    _drop_slot()
    get_runtime().pg_admin(f"SELECT pg_create_physical_replication_slot('{SLOT}', true)")


def _drop_slot() -> None:
    rt = get_runtime()
    rt.pg_admin(f"SELECT pg_terminate_backend(active_pid) FROM pg_replication_slots "
                f"WHERE slot_name = '{SLOT}' AND active_pid IS NOT NULL")
    for _ in range(10):
        try:
            rt.pg_admin(f"SELECT pg_drop_replication_slot(slot_name) FROM pg_replication_slots "
                        f"WHERE slot_name = '{SLOT}'")
            return
        except RuntimeError:  # still active for a moment after the walsender was stopped
            time.sleep(1)


def replication() -> dict:
    """What Postgres here says about the standby: connected, how far behind, WAL kept for it."""
    rt = get_runtime()
    out = {"connected": False, "state": "", "lag_bytes": None, "replay_lag_s": None,
           "slot": False, "slot_active": False, "retained_bytes": None, "wal_status": ""}
    try:
        rows = rt.pg_admin(
            "SELECT state, pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn)::bigint, "
            "coalesce(extract(epoch FROM replay_lag), 0) FROM pg_stat_replication "
            f"WHERE application_name = '{SLOT}' ORDER BY backend_start DESC LIMIT 1")
        if rows:
            st, lag, rl = rows[0][:3]
            out.update(connected=True, state=st, lag_bytes=int(float(lag or 0)), replay_lag_s=round(float(rl or 0), 1))
        rows = rt.pg_admin(
            "SELECT active, coalesce(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn), 0)::bigint, "
            f"coalesce(wal_status, '') FROM pg_replication_slots WHERE slot_name = '{SLOT}'")
        if rows:
            act, kept, ws = rows[0][:3]
            out.update(slot=True, slot_active=act == "t", retained_bytes=int(float(kept or 0)), wal_status=ws)
    except Exception as e:  # noqa: BLE001 - Postgres down: show it, do not fail the page
        out["error"] = str(e)[:200]
    return out


# ---------------------------------------------------------------- primary: the host side (SSH key + gate)
GATE_SCRIPT = r'''#!/bin/sh
# Forgia: the only things the standby server may do on this server with its SSH key.
# Forced command of the key marked "forgia-riserva" in /root/.ssh/authorized_keys (written by the console,
# Sistema > Server di riserva). rsync only as sender (read only) and only Forgia's folder and the volumes
# of the instances; the tunnel to Postgres is allowed by permitopen in the same line.
set -f
DATA='__DATA__'
BACKEND='__BACKEND__'
DBFILE='__DBFILE__'
CMD=${SSH_ORIGINAL_COMMAND:-}
case "$CMD" in *..*|*';'*|*'|'*|*'&'*|*'`'*|*'$'*|*'>'*|*'<'*|*'\'*) echo "forgia-gate: comando non permesso" >&2; exit 1 ;; esac
VOLROOT="$(docker info -f '{{.DockerRootDir}}' 2>/dev/null || echo /var/lib/docker)/volumes"
case "$CMD" in
  "rsync --server --sender "*)
    for a in $CMD; do
      case "$a" in
        /*) case "$a" in
              "$DATA"/*|"$DATA") ;;
              "$VOLROOT"/forgia-*-data/_data|"$VOLROOT"/forgia-*-data/_data/) ;;
              *) echo "forgia-gate: percorso non permesso: $a" >&2; exit 1 ;;
            esac ;;
      esac
    done
    exec $CMD ;;
  volumi)
    docker volume ls -q | grep -E '^forgia-.+-data$' | while read -r v; do echo "$v $VOLROOT/$v/_data"; done ;;
  snapshot)
    mkdir -p "$DATA/standby"
    docker exec forgia-api python -c "import sqlite3, os; s = sqlite3.connect('$DBFILE'); d = sqlite3.connect('$DATA/standby/forgia.db.tmp'); s.backup(d); d.close(); s.close(); os.replace('$DATA/standby/forgia.db.tmp', '$DATA/standby/forgia.db')" ;;
  env) cat "$BACKEND/.env" ;;
  intervallo) cat "$DATA/standby/interval" 2>/dev/null || echo 5 ;;
  stato)
    mkdir -p "$DATA/standby"
    head -c 65536 > "$DATA/standby/status.json.tmp" && mv -f "$DATA/standby/status.json.tmp" "$DATA/standby/status.json" ;;
  isola)
    # the standby has been promoted: this server must stop writing, or the two would diverge
    mkdir -p "$DATA/standby"; date -u +%Y-%m-%dT%H:%M:%SZ > "$DATA/standby/isolato"
    for c in $(docker ps -q --filter label=forgia.project); do docker stop -t 20 "$c" >/dev/null; done
    docker stop -t 20 forgia-api >/dev/null 2>&1
    echo isolato ;;
  *) echo "forgia-gate: comando non permesso" >&2; exit 1 ;;
esac
'''

# FORGIA_STANDBY: installs the gate and (re)writes the standby's key line; prints what the standby needs
HOST_SCRIPT = r'''# FORGIA_STANDBY
set -e
GATE=__GATE__
echo "$1" | base64 -d > "$GATE.tmp"; chmod 755 "$GATE.tmp"; mv -f "$GATE.tmp" "$GATE"
if ! command -v rsync >/dev/null; then
  apt-get install -y -q rsync >/dev/null 2>&1 || { apt-get update -q >/dev/null 2>&1; apt-get install -y -q rsync >/dev/null 2>&1; } || true
fi
mkdir -p /root/.ssh; chmod 700 /root/.ssh; touch /root/.ssh/authorized_keys; chmod 600 /root/.ssh/authorized_keys
sed -i '/ __COMMENT__$/d' /root/.ssh/authorized_keys
if [ -n "$2" ]; then
  printf '%s\n' "restrict,port-forwarding,permitopen=\"127.0.0.1:$3\",command=\"$GATE\" $2 __COMMENT__" >> /root/.ssh/authorized_keys
fi
for k in /etc/ssh/ssh_host_ed25519_key.pub /etc/ssh/ssh_host_ecdsa_key.pub /etc/ssh/ssh_host_rsa_key.pub; do
  if [ -f "$k" ]; then echo "HOSTKEY $(cut -d' ' -f1,2 "$k")"; fi
done
echo "SSHPORT $(sshd -T 2>/dev/null | awk '/^port /{print $2; exit}')"
echo "ROOTLOGIN $(sshd -T 2>/dev/null | awk '/^permitrootlogin /{print $2; exit}')"
'''


def _host(pubkey: str) -> dict:
    rt = get_runtime()
    backend = rt.compose_dir() or "/root/forgia-backend"
    gate = (GATE_SCRIPT.replace("__DATA__", settings.data_dir.rstrip("/")).replace("__BACKEND__", backend)
            .replace("__DBFILE__", _sqlite_file()))
    script = HOST_SCRIPT.replace("__GATE__", GATE).replace("__COMMENT__", KEY_COMMENT)
    lines: list[str] = []
    rc = rt.host_script(script, [base64.b64encode(gate.encode()).decode(), pubkey, str(settings.pg_local_port)],
                        lines.append)
    if rc != 0:
        raise RuntimeError("configurazione SSH non riuscita: " + " ".join(lines[-3:])[:300])
    info = {"host_keys": [], "ssh_port": 22, "root_login": ""}
    for line in lines:
        if line.startswith("HOSTKEY "):
            info["host_keys"].append(line[8:].strip())
        elif line.startswith("SSHPORT ") and line[8:].strip().isdigit():
            info["ssh_port"] = int(line[8:].strip())
        elif line.startswith("ROOTLOGIN "):
            info["root_login"] = line[10:].strip()
    return info


# ---------------------------------------------------------------- primary: console API
def _sync_status() -> dict | None:
    st = _read_json(state_dir() / "status.json")
    if not isinstance(st, dict):
        return None
    keep = ("at", "ok", "seconds", "message", "volumes", "standby_ip", "lag_s", "in_recovery", "disk_free",
            "disk_total", "receiver")
    return {k: st.get(k) for k in keep}


def _age(iso: str | None) -> int | None:
    from datetime import datetime, timezone
    if not iso:
        return None
    try:
        d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return max(0, int((datetime.now(timezone.utc) - d).total_seconds()))


def overview() -> dict:
    cfg = config()
    paired = bool(cfg.get("standby_ip"))
    pair = cfg.get("pair") or {}
    pending = None
    if pair.get("expires") and pair["expires"] > utcnow().isoformat():
        pending = {"expires": pair["expires"] + "Z"}
    res = {"role": settings.role, "domain": settings.base_domain, "portable_domain": portable_domain(),
           "console_url": console_url(), "paired": paired, "standby_ip": cfg.get("standby_ip", ""),
           "paired_at": (cfg["paired_at"] + "Z") if cfg.get("paired_at") else None,
           "interval_min": int(cfg.get("interval_min") or 5), "intervals": list(INTERVALS), "pair_pending": pending,
           "isolated": (state_dir() / "isolato").exists(), "wal_keep": settings.standby_wal_keep,
           "replication": None, "sync": None, "sync_age_s": None, "problems": []}
    if not paired:
        if not res["portable_domain"]:
            res["problems"].append("domain_sslip")
        return res
    rep = replication()
    sync = _sync_status()
    age = _age(sync.get("at")) if sync else None
    res.update(replication=rep, sync=sync, sync_age_s=age)
    p = res["problems"]
    if not res["portable_domain"]:
        p.append("domain_sslip")
    if not rep["connected"]:
        p.append("not_connected")
    elif (rep["replay_lag_s"] or 0) > 300:
        p.append("lag_high")
    if rep["wal_status"] == "lost":
        p.append("slot_lost")
    if sync is None:
        p.append("never_synced")
    else:
        if not sync.get("ok"):
            p.append("sync_failed")
        if age is not None and age > max(3 * res["interval_min"] * 60, 15 * 60):
            p.append("sync_old")
    return res


@router.get("")
async def standby_status():
    _not_standby()
    return await T(overview)


class StandbyIn(BaseModel):
    interval_min: int = Field(5, ge=2, le=60)


@router.put("")
async def standby_save(data: StandbyIn, actor: Actor = Depends(require_admin)):
    _not_standby()
    if data.interval_min not in INTERVALS:
        raise HTTPException(400, "intervallo non valido")
    cfg = config()
    cfg["interval_min"] = data.interval_min
    await T(_save, cfg)
    audit(actor, "system.standby", "intervallo", f"{data.interval_min} min")
    return await T(overview)


@router.post("/pair-code")
async def standby_pair_code(actor: Actor = Depends(require_admin)):
    """A one-time code for installa-riserva.cmd: the console's address plus a secret, valid 24 hours."""
    _not_standby()
    cfg = config()
    cfg.setdefault("repl_password", secrets.token_hex(24))
    try:
        await T(_prepare_postgres, cfg["repl_password"])
    except RuntimeError as e:
        raise HTTPException(409, f"preparazione della replica non riuscita: {e}") from None
    token = secrets.token_urlsafe(24)
    expires = utcnow() + timedelta(hours=PAIR_HOURS)
    cfg["pair"] = {"hash": hashlib.sha256(token.encode()).hexdigest(), "expires": expires.isoformat()}
    cfg.setdefault("interval_min", 5)
    await T(_save, cfg)
    audit(actor, "system.standby", "codice di collegamento")
    return {"code": f"{console_url()}#{token}", "expires": expires.isoformat() + "Z"}


@router.delete("", status_code=204)
async def standby_unpair(actor: Actor = Depends(require_admin)):
    """Disconnect the standby: its key stops working, the slot (and the WAL it holds) goes away."""
    _not_standby()
    cfg = config()

    def work():
        _drop_slot()
        get_runtime().pg_admin(f"DO $$ BEGIN IF EXISTS (SELECT FROM pg_roles WHERE rolname = '{REPL_USER}') THEN "
                               f"ALTER ROLE {REPL_USER} NOLOGIN; END IF; END $$")
        _host("")
        for f in ("config.json", "status.json", "forgia.db", "isolato", "interval"):
            (state_dir() / f).unlink(missing_ok=True)
    try:
        await T(work)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(409, f"scollegamento non riuscito: {str(e)[:200]}") from None
    audit(actor, "system.standby", "scollegata", cfg.get("standby_ip", ""))


# ---- the standby calls this once, from install-riserva.sh, with the code shown in the console ----
_FAILS: list[float] = []


class PairIn(BaseModel):
    code: str = Field(max_length=200)
    public_key: str = Field(max_length=300)
    standby_ip: str = Field("", max_length=45)


@public.post("/pair")
async def pair(data: PairIn, request: Request):
    if settings.role == "standby":
        raise HTTPException(409, "questo server e' una riserva: la configurazione si fa sul server principale")
    now = time.time()
    _FAILS[:] = [t for t in _FAILS if now - t < 900]
    if len(_FAILS) >= 20:
        raise HTTPException(429, "troppi tentativi: riprova tra qualche minuto")
    cfg = config()
    pair_cfg = cfg.get("pair") or {}
    token = data.code.split("#", 1)[-1].strip()
    ok = (pair_cfg.get("hash") and pair_cfg.get("expires", "") > utcnow().isoformat()
          and hmac.compare_digest(hashlib.sha256(token.encode()).hexdigest(), pair_cfg["hash"]))
    if not ok:
        _FAILS.append(now)
        raise HTTPException(403, "codice di collegamento non valido o scaduto")
    key = " ".join(data.public_key.split()[:2])
    if not PUBKEY_RE.match(key):
        raise HTTPException(400, "chiave pubblica non valida")
    ip = data.standby_ip.strip() if IP_RE.match(data.standby_ip.strip()) else ""
    try:
        await T(_prepare_postgres, cfg["repl_password"])
        host = await T(_host, key)
        if host["root_login"] == "no":
            await T(_host, "")
            raise HTTPException(409, "il server non accetta l'accesso di root con chiave SSH (PermitRootLogin no)")
        await T(_new_slot)
    except RuntimeError as e:
        raise HTTPException(409, f"preparazione della replica non riuscita: {e}") from None
    cfg.pop("pair", None)
    cfg.update(standby_ip=ip or (request.client.host if request.client else ""), public_key=key,
               paired_at=utcnow().isoformat(timespec="seconds"))
    for f in ("status.json", "isolato"):
        (state_dir() / f).unlink(missing_ok=True)
    await T(_save, cfg)
    audit(None, "system.standby", "collegata", cfg["standby_ip"], ip=cfg["standby_ip"])
    return {"ssh_port": host["ssh_port"], "host_keys": host["host_keys"], "repl_user": REPL_USER,
            "repl_password": cfg["repl_password"], "slot": SLOT, "pg_port": settings.pg_local_port,
            "interval_min": int(cfg.get("interval_min") or 5), "data_dir": settings.data_dir,
            "domain": settings.base_domain, "portable_domain": portable_domain()}


# ---------------------------------------------------------------- standby side
def _conf() -> dict:
    """riserva.conf, written by install-riserva.sh (KEY=value lines)."""
    out = {}
    try:
        for line in (Path(settings.standby_dir) / "riserva.conf").read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip().strip("'\"")
    except OSError:
        pass
    return out


def _replica() -> dict:
    rt = get_runtime()
    out = {"in_recovery": None, "receiver": "", "last_tx_at": None, "last_tx_age_s": None, "unreplayed_bytes": None}
    try:
        rows = rt.pg_admin(
            "SELECT pg_is_in_recovery(), coalesce((SELECT status FROM pg_stat_wal_receiver LIMIT 1), ''), "
            "coalesce(to_char(pg_last_xact_replay_timestamp() AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"'), ''), "
            "coalesce(extract(epoch FROM now() - pg_last_xact_replay_timestamp())::bigint, -1), "
            "coalesce(pg_wal_lsn_diff(pg_last_wal_receive_lsn(), pg_last_wal_replay_lsn())::bigint, 0)")
        if rows:
            rec, recv, at, age, unrep = rows[0][:5]
            out.update(in_recovery=rec == "t", receiver=recv, last_tx_at=at or None,
                       last_tx_age_s=int(age) if age not in ("", "-1") else None, unreplayed_bytes=int(float(unrep or 0)))
    except Exception as e:  # noqa: BLE001
        out["error"] = str(e)[:200]
    return out


def local() -> dict:
    d = Path(settings.standby_dir)
    conf = _conf()
    state = ""
    try:
        state = (d / "promozione").read_text().strip()
    except OSError:
        pass
    try:
        plog = (d / "promuovi.log").read_text(errors="replace").splitlines()[-200:]
    except OSError:
        plog = []
    sync = _read_json(d / "stato-sync.json")
    return {"role": settings.role, "primary_ip": conf.get("PRIMARIO", ""), "own_ip": conf.get("RISERVA_IP", ""),
            "domain": settings.base_domain, "portable_domain": portable_domain(), "replica": _replica(),
            "sync": sync, "sync_age_s": _age(sync.get("at")) if isinstance(sync, dict) else None,
            "promotion": {"state": state, "log": plog}}


def _is_standby() -> None:
    if settings.role != "standby":
        raise HTTPException(409, "questo server non e' una riserva")


@public.get("/local")
async def standby_local(_: Actor = Depends(require_admin)):
    _is_standby()
    return await T(local)


class PromoteIn(BaseModel):
    confirm: Literal["PROMUOVI"]


PROMOTE_SCRIPT = r'''# FORGIA_STANDBY promote
set -e
cd "$1"
systemd-run --unit="forgia-promuovi-$(date +%s)" --collect /bin/sh "$1/riserva.sh" promuovi
'''


@public.post("/promote", status_code=202)
async def standby_promote(data: PromoteIn, actor: Actor = Depends(require_admin)):
    """Start the promotion on the host (a systemd unit: it goes on while this API is replaced by the full one)."""
    _is_standby()
    d = Path(settings.standby_dir)
    try:
        if (d / "promozione").read_text().strip() in ("in corso", "fatta"):
            raise HTTPException(409, "promozione gia' in corso")
    except OSError:
        pass
    rt = get_runtime()
    backend = rt.compose_dir() or "/root/forgia-backend"
    lines: list[str] = []
    rc = await T(rt.host_script, PROMOTE_SCRIPT, [backend], lines.append)
    if rc != 0:
        raise HTTPException(500, "avvio della promozione non riuscito: " + " ".join(lines[-3:])[:300])
    log.warning("standby: promozione avviata da %s", actor.username)
    return {"started": True}


# ---------------------------------------------------------------- after a promotion: start the instances
async def revive_all() -> None:
    """Restart every branch with the data replicated from the old primary: production first, then staging
    and development. Each restart is a build ("failover") in the branch history, with its log."""
    from . import builder

    flag = Path(settings.data_dir) / REVIVE_FLAG
    flag.unlink(missing_ok=True)
    order = {"prod": 0, "staging": 1, "dev": 2}
    with SessionLocal() as s:
        branches = sorted(s.scalars(select(Branch)).all(), key=lambda b: (order.get(b.stage, 3), b.id))
        jobs = []
        for b in branches:
            bd = Build(branch_id=b.id, trigger="failover", message="Riavvio sul server di riserva promosso",
                       author="Forgia")
            s.add(bd)
            s.commit()
            jobs.append((b.id, bd.id))
    for branch_id, build_id in jobs:
        task = asyncio.ensure_future(builder.run_build(build_id, revive=True))
        builder.track(branch_id, task)
        try:
            await task
        except Exception:  # noqa: BLE001
            log.exception("standby: riavvio del branch %s non riuscito", branch_id)


def revive_pending() -> bool:
    return (Path(settings.data_dir) / REVIVE_FLAG).exists()


__all__ = ["router", "public", "revive_all", "revive_pending", "Project"]
