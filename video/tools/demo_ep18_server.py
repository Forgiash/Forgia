#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 18 (The build failed, now what? Read the log, copy it, fix, rebuild).

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines (written in Italian by the backend) are translated into English (from Episode 8);
- the Rebuilds on the development branch feature/invoicing print scripted logs instead of running
  the simulated pipeline: the first two fail with a typical error (XML view ParseError, then a
  missing Odoo dependency) and the third succeeds. A first failed build (missing Python library) is
  seeded by tools/reset_ep18.py.
"""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
REPO = r"C:\odoo\forgia\Forgia-repo"
sys.path.insert(0, REPO)
sys.path.insert(0, str(TOOLS))
os.environ.setdefault("FORGIA_RUNTIME", "fake")
os.environ.setdefault("FORGIA_API_TOKEN", "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3")
os.environ.setdefault("FORGIA_DATA_DIR", r"C:\odoo\forgia\video\_work\fake-data")
os.environ.setdefault("FORGIA_CERT_RESOLVER", "")

from app import builder  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.models import Branch, Build, utcnow  # noqa: E402
import demo_ep08_server as ep08  # noqa: E402

to_en = ep08.to_en

# ------------------------------------------------------------------ scripted logs (English)

FAIL_B = [
    "Project acme-erp · branch feature/invoicing (dev) · Odoo 19.0 Community",
    "(simulated) checkout acme/odoo-addons@feature/invoicing c41d7e2",
    "Modules in the repository: acme_invoicing",
    "Preparing the image with the Python libraries: forgia-acme-erp:19.0-7d2c9e1a4b",
    "  Collecting python-stdnum==1.20",
    "  Successfully installed python-stdnum-1.20",
    "Development: new database with demo data",
    "$ odoo -d acme_erp__feature_invoicing_4f2515 -i acme_invoicing --with-demo --stop-after-init --no-http --load-language=it_IT",
    "2026-01-01 00:00:00,000 1 INFO ? odoo: Odoo version 19.0",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: loading 1 modules...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: Loading module acme_invoicing (1/1)",
    "2026-01-01 00:00:00,000 1 WARNING acme_erp__feature_invoicing_4f2515 odoo.tools.convert: Parse error in file acme_invoicing/views/account_move_views.xml:12",
    '  <field name="acme_prioriti" widget="priority"/>',
    '  Field "acme_prioriti" does not exist in model "account.move"',
    "2026-01-01 00:00:00,000 1 ERROR acme_erp__feature_invoicing_4f2515 odoo.tools.convert: ParseError: while parsing file '/mnt/extra-addons/acme_invoicing/views/account_move_views.xml', near line 12",
    "2026-01-01 00:00:00,000 1 CRITICAL acme_erp__feature_invoicing_4f2515 odoo.service.server: Failed to initialize database.",
    "Build finished: failed",
]

FAIL_C = [
    "Project acme-erp · branch feature/invoicing (dev) · Odoo 19.0 Community",
    "(simulated) checkout acme/odoo-addons@feature/invoicing 5b8e0d1",
    "Modules in the repository: acme_invoicing",
    "Python libraries already in image forgia-acme-erp:19.0-7d2c9e1a4b",
    "Development: new database with demo data",
    "$ odoo -d acme_erp__feature_invoicing_4f2515 -i acme_invoicing --with-demo --stop-after-init --no-http --load-language=it_IT",
    "2026-01-01 00:00:00,000 1 INFO ? odoo: Odoo version 19.0",
    "2026-01-01 00:00:01,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: loading 1 modules...",
    "2026-01-01 00:00:01,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: Loading module acme_invoicing (1/1)",
    "2026-01-01 00:00:01,000 1 WARNING acme_erp__feature_invoicing_4f2515 odoo.modules.module: module acme_invoicing: not installable, skipped",
    '2026-01-01 00:00:01,000 1 ERROR acme_erp__feature_invoicing_4f2515 odoo.modules.loading: unable to install module "acme_invoicing": missing dependency "acme_core"',
    "2026-01-01 00:00:01,000 1 CRITICAL acme_erp__feature_invoicing_4f2515 odoo.service.server: Failed to initialize database.",
    "Build finished: failed",
]

SUCCESS = [
    "Project acme-erp · branch feature/invoicing (dev) · Odoo 19.0 Community",
    "(simulated) checkout acme/odoo-addons@feature/invoicing a8d1f04",
    "Modules in the repository: acme_invoicing",
    "Python libraries already in image forgia-acme-erp:19.0-7d2c9e1a4b",
    "Development: new database with demo data",
    "Tests disabled in the project",
    "$ odoo -d acme_erp__feature_invoicing_4f2515 -i acme_invoicing --with-demo --stop-after-init --no-http --load-language=it_IT",
    "2026-01-01 00:00:00,000 1 INFO ? odoo: Odoo version 19.0",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: loading 1 modules...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: Modules loaded.",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.service.server: Initiating shutdown",
    "Service started: http://acme-erp-feature-invoicing.forgia.localhost",
    "Outgoing emails captured by the mail catcher (none reach the recipients): Email tab",
    "Build finished: success",
]

# Rebuilds on feature/invoicing pop one script each: fail (view), fail (dependency), success.
SCRIPTS = {
    "feature/invoicing": [
        {"status": "failed", "lines": FAIL_B},
        {"status": "failed", "lines": FAIL_C},
        {"status": "success", "lines": SUCCESS},
    ],
}


def install_patch() -> None:
    ep08.install_patch()
    orig_run_build = builder.run_build

    async def run_build(build_id, restore_backup_id=None, reset_db=False, import_file=None,
                        delete_import=False, revive=False, upgrade_contract=None, upgrade_target=None):
        script = None
        with SessionLocal() as s:
            bd = s.get(Build, build_id)
            b = s.get(Branch, bd.branch_id) if bd else None
            if b is not None and bd is not None and bd.trigger == "manual" and SCRIPTS.get(b.name):
                script = SCRIPTS[b.name].pop(0)
        if script is None:
            return await orig_run_build(build_id, restore_backup_id, reset_db, import_file, delete_import,
                                        revive, upgrade_contract=upgrade_contract, upgrade_target=upgrade_target)
        log = builder.BuildLog(build_id)
        builder.ACTIVE[build_id] = log
        log.save(status="running", started_at=utcnow())
        try:
            # the first lines go in at once, so the console never shows its "Waiting…" placeholder
            for i, line in enumerate(script["lines"]):
                if i >= 2:
                    await asyncio.sleep(0.24)
                log.write(line)
        finally:
            log.save(status=script["status"], finished_at=utcnow())
            builder.ACTIVE.pop(build_id, None)
            builder.bus.publish(log.channel, builder.END)
        return script["status"]

    builder.run_build = run_build  # type: ignore[assignment]


if __name__ == "__main__":
    install_patch()
    print("[ep18] demo server ready: English build logs, scripted rebuilds on feature/invoicing", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
