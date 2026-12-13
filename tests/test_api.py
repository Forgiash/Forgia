"""End-to-end tests with the simulated runtime (no Docker needed)."""
import hashlib
import hmac
import json
import os
import tempfile
import time

TMP = tempfile.mkdtemp()
os.environ.update(FORGIA_RUNTIME="fake", FORGIA_API_TOKEN="t0k", FORGIA_DATA_DIR=TMP,
                  FORGIA_DATABASE_URL=f"sqlite:///{TMP}/forgia.db", FORGIA_CERT_RESOLVER="")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.runtime import get_runtime  # noqa: E402

H = {"Authorization": "Bearer t0k"}


@pytest.fixture(scope="module")
def c():
    with TestClient(app) as client:
        yield client


def wait_build(c, build_id, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        b = c.get(f"/api/builds/{build_id}", headers=H).json()
        if b["status"] in ("success", "warning", "failed"):
            return b
        time.sleep(0.05)
    raise AssertionError("build bloccata")


def test_auth_required(c):
    assert c.get("/api/projects").status_code == 401
    assert c.get("/api/health").json()["runtime"] == "fake"


def test_project_lifecycle(c):
    r = c.post("/api/projects", headers=H, json={"name": "acme-erp", "repo": "acme/addons", "odoo_version": "18.0"})
    assert r.status_code == 201, r.text
    p = r.json()
    prod = p["branches"][0]
    assert prod["stage"] == "prod" and prod["url"] == "http://acme-erp.forgia.localhost"
    first = c.get(f"/api/branches/{prod['id']}/builds", headers=H).json()[0]
    done = wait_build(c, first["id"])
    assert done["status"] == "success", done["log"]
    assert "Servizio avviato" in done["log"]

    # bad names rejected
    assert c.post("/api/projects", headers=H, json={"name": "Bad Name"}).status_code == 422
    assert c.post("/api/projects", headers=H, json={"name": "acme-erp"}).status_code == 409

    # webhook: wrong signature refused, right one builds a new dev branch
    body = json.dumps({"ref": "refs/heads/feat-x", "after": "a" * 40,
                       "repository": {"full_name": "acme/addons"},
                       "head_commit": {"message": "feat: x\n\nbody", "author": {"name": "Giulia"}}}).encode()
    bad = c.post("/api/webhooks/github", content=body, headers={"X-Hub-Signature-256": "sha256=00", "X-GitHub-Event": "push"})
    assert bad.status_code == 403
    sig = "sha256=" + hmac.new(p["webhook_secret"].encode(), body, hashlib.sha256).hexdigest()
    ok = c.post("/api/webhooks/github", content=body, headers={"X-Hub-Signature-256": sig, "X-GitHub-Event": "push"}).json()
    assert ok["builds"][0]["branch"] == "feat-x"
    b = wait_build(c, ok["builds"][0]["build_id"])
    assert b["status"] == "success" and b["message"] == "feat: x" and b["author"] == "Giulia"
    # same commit again: deduplicated
    again = c.post("/api/webhooks/github", content=body, headers={"X-Hub-Signature-256": sig, "X-GitHub-Event": "push"}).json()
    assert again["builds"] == []

    # dev -> staging copies production
    proj = c.get(f"/api/projects/{p['id']}", headers=H).json()
    dev = next(x for x in proj["branches"] if x["name"] == "feat-x")
    assert c.patch(f"/api/branches/{dev['id']}", headers=H, json={"stage": "prod"}).status_code == 400
    assert c.patch(f"/api/branches/{dev['id']}", headers=H, json={"stage": "staging"}).json()["stage"] == "staging"
    rb = c.post(f"/api/branches/{dev['id']}/builds", headers=H).json()
    log = wait_build(c, rb["id"])["log"]
    assert "copia del database di produzione" in log and "neutralize" in log

    # merge into production deploys prod with a pre-deploy backup
    m = c.post(f"/api/branches/{dev['id']}/merge", headers=H)
    assert m.status_code == 202
    assert "Backup pre-deploy" in wait_build(c, m.json()["id"])["log"]

    # manual backup + restore into staging
    bk = c.post(f"/api/projects/{p['id']}/backups", headers=H, json={})
    assert bk.status_code == 201 and bk.json()["status"] == "done" and bk.json()["size_bytes"] > 0
    rs = c.post(f"/api/backups/{bk.json()['id']}/restore", headers=H, json={"branch_id": dev["id"]})
    rlog = wait_build(c, rs.json()["id"])["log"]
    assert "Ripristino del backup" in rlog and "neutralize" in rlog
    kinds = {x["kind"] for x in c.get(f"/api/projects/{p['id']}/backups", headers=H).json()}
    assert kinds == {"manual", "pre-deploy"}

    # metrics, live logs over websocket, shell
    assert c.get(f"/api/branches/{prod['id']}/metrics", headers=H).json()["status"] == "running"
    with c.websocket_connect(f"/api/ws/builds/{first['id']}?token=t0k") as ws:
        assert "Build terminata: success" in ws.receive_text()
    with c.websocket_connect(f"/api/ws/branches/{prod['id']}/shell?token=t0k") as ws:
        ws.send_text("ls")
        assert ws.receive_json()["exit_code"] == 0

    # prod branch cannot be deleted, dev can; project deletion cleans up
    assert c.delete(f"/api/branches/{prod['id']}", headers=H).status_code == 400
    assert c.delete(f"/api/branches/{dev['id']}", headers=H).status_code == 204
    assert c.delete(f"/api/projects/{p['id']}", headers=H).status_code == 204
    time.sleep(0.2)
    assert not get_runtime().containers


def test_labels_and_commands():
    from types import SimpleNamespace

    from app import odoo
    p = SimpleNamespace(name="shop", odoo_version="19.0", edition="community", addons_subdir="")
    b = SimpleNamespace(name="main", stage="prod")
    assert "--with-demo" in odoo.init_cmd(p, b, ["x"], True, True)
    assert "--without-demo=all" in odoo.init_cmd(SimpleNamespace(**{**vars(p), "odoo_version": "17.0"}), b, [], False, False)
    lab = odoo.labels(p, b)
    assert any(k.endswith("-ws.rule") for k in lab)  # websocket router with workers


def test_failed_init_drops_database_and_reset(c):
    rt = get_runtime()
    p = c.post("/api/projects", headers=H, json={"name": "shop-test"}).json()
    prod = p["branches"][0]
    first = c.get(f"/api/branches/{prod['id']}/builds", headers=H).json()[0]
    assert wait_build(c, first["id"])["status"] == "success"
    from app import names
    db = names.db_name("shop-test", prod["name"])
    assert db in rt.dbs

    # an init that fails leaves no half-created database behind
    orig = rt.run_task
    rt.run_task = lambda *a, **k: 1
    try:
        bd = c.post(f"/api/branches/{prod['id']}/reset", headers=H).json()
        done = wait_build(c, bd["id"])
    finally:
        rt.run_task = orig
    assert done["status"] == "failed"
    assert "incompleto" in done["log"] and db not in rt.dbs

    # next build starts from scratch and succeeds
    bd = c.post(f"/api/branches/{prod['id']}/builds", headers=H).json()
    log = wait_build(c, bd["id"])["log"]
    assert "creazione del database" in log and db in rt.dbs


def test_fresh_install_skips_broken_modules(tmp_path):
    import asyncio
    from types import SimpleNamespace as N
    from app import builder

    def mod(n, deps):
        (tmp_path / n).mkdir()
        (tmp_path / n / "__manifest__.py").write_text(repr({"name": n, "depends": deps}))
    mod("good", ["base"]); mod("journal", ["account"]); mod("needs_journal", ["journal"]); mod("bad_acl", ["base"])

    rt = get_runtime()
    phase2 = []

    def fake_task(name, image, command, env, volumes, on_line, user=None):
        mods = command[command.index("-i") + 1].split(",")
        if "good" not in mods and "journal" not in mods and "bad_acl" not in mods:
            rt.dbs.add(command[command.index("-d") + 1])
            return 0  # pass 1
        phase2.append(mods)
        if "journal" in mods:
            on_line("INFO x odoo.modules.loading: Loading module journal (3/9)")
            on_line("Exception: Module loading journal failed: file journal/security/ir.model.access.csv could not be processed")
            return 255
        if "bad_acl" in mods:
            on_line('odoo.exceptions.UserError: Unable to install module "bad_acl" because an external dependency is not met')
            return 255
        return 0

    async def go():
        log = N(lines=[], errors=0, write=lambda l: log.lines.append(l), threadsafe=lambda: log.write)
        orig = rt.run_task
        rt.run_task = fake_task
        try:
            p = N(name="skiptest", odoo_version="19.0", edition="community", addons_subdir="", custom_image=None)
            b = N(name="main", stage="prod")
            rc = await builder._init_db(p, b, ["bad_acl", "good", "journal", "needs_journal"], ["account"],
                                        with_demo=False, tests=False, log=log, repo_dir=tmp_path)
            return rc, log.lines
        finally:
            rt.run_task = orig

    rc, lines = asyncio.run(go())
    assert rc == 0, lines
    assert phase2[-1] == ["base", "good"]
    text = "\n".join(lines)
    assert "journal: errore in installazione" in text
    assert "needs_journal: dipende da journal" in text
    assert "bad_acl: errore in installazione" in text
    assert not any(d.endswith("_pass1") for d in rt.dbs)
