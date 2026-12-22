#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 19 (Development builds on your terms).

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines (written in Italian by the backend) are translated into English (from Episode 8);
- the builds of the two development branches print scripted logs that match the options saved in
  the console: feature/invoicing keeps its database and updates the modules; feature/report
  installs only a list of modules with tests and tags, then is recreated empty on Odoo 20.0.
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

KEEP = [
    "Project acme-erp · branch feature/invoicing (dev) · Odoo 19.0 Community",
    "(simulated) checkout acme/odoo-addons@feature/invoicing 4b7d2a9",
    "Modules in the repository: acme_invoicing, acme_reports",
    "Python libraries already in image forgia-acme-erp:19.0-7d2c9e1a4b",
    "Development: database kept between builds, updating the modules",
    "$ odoo -d acme_erp__feature_invoicing_4f2515 --db-filter ^acme_erp__feature_invoicing_4f2515$ -u acme_invoicing,acme_reports --stop-after-init --no-http --load-language=it_IT",
    "2026-01-01 00:00:00,000 1 INFO ? odoo: Odoo version 19.0",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: loading 1 modules...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: loading acme_invoicing...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: Modules loaded.",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.service.server: Initiating shutdown",
    "Service started: http://acme-erp-feature-invoicing.forgia.localhost",
    "Outgoing emails captured by the mail catcher (none reach the recipients): Email tab",
    "Build finished: success",
]

MODULES_TESTS = [
    "Project acme-erp · branch feature/report (dev) · Odoo 19.0 Community",
    "(simulated) checkout acme/odoo-addons@feature/report 2c9e5f1",
    "Modules in the repository: acme_invoicing, acme_reports",
    "Python libraries already in image forgia-acme-erp:19.0-7d2c9e1a4b",
    "Development: new database with demo data",
    "Modules chosen for this branch: sale_management, acme_reports",
    "Installing 1 repository modules (acme_reports) and 1 Odoo/Enterprise modules (sale_management)",
    "Test with the branch test tags: /acme_reports",
    "Step 1: 1 Odoo/Enterprise modules required by the customizations",
    "$ odoo -d acme_erp__feature_report_7e3b1c --db-filter ^acme_erp__feature_report_7e3b1c$ -i sale_management --with-demo --stop-after-init --no-http --load-language=it_IT",
    "2026-01-01 00:00:00,000 1 INFO ? odoo: Odoo version 19.0",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: loading 1 modules...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: loading sale_management...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: Modules loaded.",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.service.server: Initiating shutdown",
    "Step 2: 1 repository modules",
    "$ odoo -d acme_erp__feature_report_7e3b1c --db-filter ^acme_erp__feature_report_7e3b1c$ -i acme_reports --with-demo --test-tags /acme_reports --stop-after-init --no-http --load-language=it_IT",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: loading 1 modules...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: loading acme_reports...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.addons.acme_reports.tests.test_report: Starting TestReport.test_invoice_margin...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.tests.result: 0 failed, 0 error(s) of 12 tests",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: Modules loaded.",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.service.server: Initiating shutdown",
    "Service started: http://acme-erp-feature-report.forgia.localhost",
    "Outgoing emails captured by the mail catcher (none reach the recipients): Email tab",
    "Build finished: success",
]

VERSION20 = [
    "Project acme-erp · branch feature/report (dev) · Odoo 20.0 Community",
    "(simulated) checkout acme/odoo-addons@feature/report 2c9e5f1",
    "Modules in the repository: acme_invoicing, acme_reports",
    "Python libraries already in image forgia-acme-erp:20.0-a1c4f7e9b2",
    "Development: new database with demo data",
    "Modules chosen for this branch: sale_management, acme_reports",
    "Installing 1 repository modules (acme_reports) and 1 Odoo/Enterprise modules (sale_management)",
    "Test with the branch test tags: /acme_reports",
    "Step 1: 1 Odoo/Enterprise modules required by the customizations",
    "$ odoo -d acme_erp__feature_report_7e3b1c --db-filter ^acme_erp__feature_report_7e3b1c$ -i sale_management --with-demo --stop-after-init --no-http --load-language=it_IT",
    "2026-01-01 00:00:00,000 1 INFO ? odoo: Odoo version 20.0",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: loading 1 modules...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: loading sale_management...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: Modules loaded.",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.service.server: Initiating shutdown",
    "Step 2: 1 repository modules",
    "$ odoo -d acme_erp__feature_report_7e3b1c --db-filter ^acme_erp__feature_report_7e3b1c$ -i acme_reports --with-demo --test-tags /acme_reports --stop-after-init --no-http --load-language=it_IT",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: loading 1 modules...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: loading acme_reports...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.addons.acme_reports.tests.test_report: Starting TestReport.test_invoice_margin...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.tests.result: 0 failed, 0 error(s) of 12 tests",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.modules.loading: Modules loaded.",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_report_7e3b1c odoo.service.server: Initiating shutdown",
    "Service started: http://acme-erp-feature-report.forgia.localhost",
    "Outgoing emails captured by the mail catcher (none reach the recipients): Email tab",
    "Build finished: success",
]

# Rebuilds/version changes on the two development branches pop one script each.
SCRIPTS = {
    "feature/invoicing": [{"status": "success", "lines": KEEP, "gap": 0.22}],
    "feature/report": [{"status": "success", "lines": MODULES_TESTS, "gap": 0.15},
                       {"status": "success", "lines": VERSION20, "gap": 0.15}],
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
            if b is not None and bd is not None and bd.trigger in ("manual", "reset") and SCRIPTS.get(b.name):
                script = SCRIPTS[b.name].pop(0)
        if script is None:
            return await orig_run_build(build_id, restore_backup_id, reset_db, import_file, delete_import,
                                        revive, upgrade_contract=upgrade_contract, upgrade_target=upgrade_target)
        log = builder.BuildLog(build_id)
        builder.ACTIVE[build_id] = log
        log.save(status="running", started_at=utcnow())
        try:
            # the first lines go in at once, so the console never shows its "Waiting…" placeholder
            gap = script.get("gap", 0.2)
            for i, line in enumerate(script["lines"]):
                if i >= 2:
                    await asyncio.sleep(gap)
                log.write(line)
        finally:
            log.save(status=script["status"], finished_at=utcnow())
            builder.ACTIVE.pop(build_id, None)
            builder.bus.publish(log.channel, builder.END)
        return script["status"]

    builder.run_build = run_build  # type: ignore[assignment]


if __name__ == "__main__":
    install_patch()
    print("[ep19] demo server ready: English build logs, scripted dev builds for feature/invoicing and feature/report", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
