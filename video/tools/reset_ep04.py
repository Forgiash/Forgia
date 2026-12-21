#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset the demo data for Episode 4: one acme-erp project with main, staging and feature/report."""
import json
import time
import urllib.request

BASE = "http://127.0.0.1:8000/api"
TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={
        "Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {path}: {e.code} {e.read().decode()[:300]}")


def main():
    for p in call("GET", "/projects"):
        call("DELETE", f"/projects/{p['id']}?confirm={p['name']}&with_backups=true")
        print("deleted", p["name"])
    time.sleep(1.5)
    p = call("POST", "/projects", {
        "name": "acme-erp", "repo": "acme/odoo-addons", "odoo_version": "18.0",
        "edition": "community", "git_token": "ghp_demo123", "run_tests": False, "auto_branches": True,
    })
    pid = p["id"]
    time.sleep(1.5)
    for b in ({"name": "staging", "stage": "staging"}, {"name": "feature/report", "stage": "dev"}):
        call("POST", f"/projects/{pid}/branches", b)
    for _ in range(25):
        time.sleep(1)
        p = call("GET", f"/projects/{pid}")
        bs = p["branches"]
        if len(bs) == 3 and all(b["last_build"]["status"] == "success" and b["container_status"] == "running" for b in bs):
            break
    print(f"project {p['id']} {p['name']} Odoo {p['odoo_version']} {p['edition']}")
    for b in p["branches"]:
        print(f"  branch {b['id']} {b['name']} [{b['stage']}] eff={b['effective_version']} build={b['last_build']['status']} container={b['container_status']}")
    u = call("GET", "/system/updates")
    for v in u["versions"]:
        print(f"  update plan {v['version']}: projects={v['projects']} freq={v['frequency']} last={v['last_status']} changes={list(v['changes'])}")


if __name__ == "__main__":
    main()
