#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 6 (Monitoring and diagnostics).

Runs the REAL Forgia backend in simulated mode (FORGIA_RUNTIME=fake) and adds demo data for the
diagnostics screens: Postgres slow-query log lines, a richer Odoo server log, English shell answers,
and a tiny local Mailpit-compatible API (port 8025) with three caught emails for feature/report.

It does not modify the Forgia code: patches are applied to this running process only.
"""
from __future__ import annotations

import json
import os
import sys
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

REPO = r"C:\odoo\forgia\Forgia-repo"
sys.path.insert(0, REPO)

os.environ.setdefault("FORGIA_RUNTIME", "fake")
os.environ.setdefault("FORGIA_API_TOKEN", "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3")
os.environ.setdefault("FORGIA_DATA_DIR", r"C:\odoo\forgia\video\_work\fake-data")
os.environ.setdefault("FORGIA_CERT_RESOLVER", "")
os.environ.setdefault("FORGIA_MAIL_CATCHER", "forgia-mailpit")
os.environ.setdefault("FORGIA_MAIL_CATCHER_API", "http://127.0.0.1:8025/mail")

from app import names, runtime  # noqa: E402

RT = runtime.get_runtime()
DB = names.db_name("acme-erp", "feature/report")
CNAME = names.container("acme-erp", "feature/report")
TAG = CNAME
NOW = datetime.now(timezone.utc)


def _ts(minutes_ago: float) -> str:
    return (NOW - timedelta(minutes=minutes_ago)).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " UTC"


def build_pg_log() -> str:
    queries = [
        (95, 1842.6, """SELECT "sale_order".id, "sale_order".name, "res_partner".complete_name, "sale_order".amount_total, "sale_order".date_order FROM "sale_order" JOIN "res_partner" ON "sale_order".partner_id = "res_partner".id WHERE "sale_order".state = 'sale' AND "sale_order".date_order >= '2026-11-21 00:00:00' ORDER BY "sale_order".date_order DESC, "sale_order".id DESC LIMIT 80"""),
        (73, 1450.2, """SELECT "sale_order".id, "sale_order".name, "res_partner".complete_name, "sale_order".amount_total, "sale_order".date_order FROM "sale_order" JOIN "res_partner" ON "sale_order".partner_id = "res_partner".id WHERE "sale_order".state = 'sale' AND "sale_order".date_order >= '2026-10-21 00:00:00' ORDER BY "sale_order".date_order DESC, "sale_order".id DESC LIMIT 120"""),
        (51, 980.4, """SELECT "sale_order".id, "sale_order".name, "res_partner".complete_name, "sale_order".amount_total, "sale_order".date_order FROM "sale_order" JOIN "res_partner" ON "sale_order".partner_id = "res_partner".id WHERE "sale_order".state = 'sale' AND "sale_order".date_order >= '2026-12-01 00:00:00' ORDER BY "sale_order".date_order DESC, "sale_order".id DESC LIMIT 60"""),
        (44, 935.4, """SELECT "account_move_line".id, "account_move_line".name, "account_move_line".debit, "account_move_line".credit, "account_move".name FROM "account_move_line" JOIN "account_move" ON "account_move_line".move_id = "account_move".id WHERE "account_move".state = 'posted' AND "account_move_line".account_id IN (SELECT id FROM "account_account" WHERE account_type = 'asset_receivable') AND "account_move_line".date_maturity < '2026-12-21' ORDER BY "account_move_line".date_maturity, "account_move_line".id"""),
        (29, 812.7, """SELECT "account_move_line".id, "account_move_line".name, "account_move_line".debit, "account_move_line".credit, "account_move".name FROM "account_move_line" JOIN "account_move" ON "account_move_line".move_id = "account_move".id WHERE "account_move".state = 'posted' AND "account_move_line".account_id IN (SELECT id FROM "account_account" WHERE account_type = 'liability_payable') AND "account_move_line".date_maturity < '2026-11-21' ORDER BY "account_move_line".date_maturity, "account_move_line".id"""),
        (22, 620.3, """SELECT "res_partner".id, "res_partner".complete_name, "res_partner".email, "res_partner".phone FROM "res_partner" WHERE "res_partner".active = true AND ("res_partner".email ILIKE '%mario.rossi@cliente.example%' OR "res_partner".complete_name ILIKE '%Mario Rossi%') ORDER BY "res_partner".complete_name LIMIT 20"""),
        (12, 545.8, """SELECT "res_partner".id, "res_partner".complete_name, "res_partner".email, "res_partner".phone FROM "res_partner" WHERE "res_partner".active = true AND ("res_partner".email ILIKE '%giulia.bianchi@cliente.example%' OR "res_partner".complete_name ILIKE '%Giulia Bianchi%') ORDER BY "res_partner".complete_name LIMIT 20"""),
        (5, 512.9, """SELECT "stock_move_line".id, "stock_move_line".lot_id, "stock_lot".name, "stock_move_line".quantity FROM "stock_move_line" JOIN "stock_lot" ON "stock_move_line".lot_id = "stock_lot".id JOIN "stock_move" ON "stock_move_line".move_id = "stock_move".id WHERE "stock_move".state = 'done' AND "stock_lot".name = 'LOT-2026-0042' ORDER BY "stock_move_line".date DESC LIMIT 50"""),
    ]
    lines = []
    for i, (mins, ms, sql) in enumerate(queries):
        lines.append(f"{_ts(mins)} [{2400 + i * 17}] db={DB} LOG:  duration: {ms:.3f} ms  statement: {sql}")
    return "\n".join(lines) + "\n"


SERVER_LOG = """2026-12-21 17:11:02,118 12 INFO {db} odoo.service.server: HTTP service (werkzeug) running on 0.0.0.0:8069
2026-12-21 17:11:08,332 14 INFO {db} odoo.http: "GET /web/login?db={db} HTTP/1.1" 200 - 3 0.042
2026-12-21 17:11:08,451 15 INFO {db} odoo.http: "GET /web/static/img/logo.png HTTP/1.1" 200 - 0 0.006
2026-12-21 17:12:14,027 16 INFO {db} odoo.modules.loading: Modules loaded.
2026-12-21 17:12:44,510 13 INFO {db} odoo.addons.base.models.ir_cron: Job 'Mail: fetch incoming mail' (1) started
2026-12-21 17:12:44,812 13 INFO {db} odoo.addons.base.models.ir_cron: Job 'Mail: fetch incoming mail' (1) done in 0.30s
2026-12-21 17:13:20,904 14 INFO {db} odoo.http: "GET /web HTTP/1.1" 303 - 0 0.018
2026-12-21 17:13:21,225 14 INFO {db} odoo.http: "GET /odoo HTTP/1.1" 200 - 2 0.089
2026-12-21 17:13:21,660 16 INFO {db} odoo.http: "POST /web/dataset/call_kw/res.partner/web_search_read HTTP/1.1" 200 - 1 0.034
2026-12-21 17:13:22,018 15 INFO {db} odoo.http: "POST /web/dataset/call_kw/sale.order/web_search_read HTTP/1.1" 200 - 5 1.842
2026-12-21 17:13:22,150 15 WARNING {db} odoo.http: Slow request: POST /web/dataset/call_kw/sale.order/web_search_read took 1.84 s
2026-12-21 17:13:22,370 17 INFO {db} odoo.http: "POST /web/dataset/call_kw/account.move/web_read HTTP/1.1" 200 - 4 1.031
2026-12-21 17:14:02,118 12 INFO {db} odoo.addons.base.models.ir_cron: Job 'Account: invoices validation' (2) started
2026-12-21 17:14:03,004 12 INFO {db} odoo.addons.base.models.ir_cron: Job 'Account: invoices validation' (2) done in 0.89s
2026-12-21 17:14:31,442 14 INFO {db} odoo.http: "GET /web/login?db={db} HTTP/1.1" 200 - 3 0.038
2026-12-21 17:14:42,219 16 INFO {db} odoo.http: "POST /web/login HTTP/1.1" 303 - 0 0.071
2026-12-21 17:14:42,886 17 INFO {db} odoo.http: "POST /web/dataset/call_kw/res.users/read HTTP/1.1" 200 - 1 0.021
2026-12-21 17:15:10,203 15 INFO {db} odoo.service.server: Worker exiting gracefully
""".format(db=DB)


def fake_logs(self, name: str, tail: int = 200) -> str:
    if name == CNAME:
        return SERVER_LOG
    return "INFO odoo.service.server: HTTP service (werkzeug) running on 0.0.0.0:8069\n"


def fake_exec(self, name: str, cmd: str, env: dict | None = None):
    self.calls.append(("exec", name, cmd, dict(env or {})))
    if self.status(name) != "running":
        return 1, "container not running\n"
    c = cmd.strip()
    if c == "odoo --version":
        return 0, "Odoo Server (19.0)\n"
    if c.startswith("psql"):
        return 0, " count\n-------\n     4\n(1 row)\n\n"
    if c in ("whoami", "id -un"):
        return 0, "odoo\n"
    if c in ("pwd",):
        return 0, "/var/lib/odoo\n"
    if c in ("ls", "ls -la", "ls -l"):
        return 0, "addons\nfilestore\nodoo.conf\n"
    return 0, f"bash: {c}: command not found\n"


# ---------------------------------------------------------------- local Mailpit API (demo)
def _mail_messages():
    def m(mid, subject, frm_name, frm_addr, to_name, to_addr, subject_html, body_html, ago_s, read):
        return {
            "ID": mid, "Username": TAG, "Read": read, "Size": 4200 + len(body_html),
            "From": {"Name": frm_name, "Address": frm_addr},
            "To": [{"Name": to_name, "Address": to_addr}],
            "Cc": [], "ReplyTo": [],
            "Subject": subject, "Created": (NOW - timedelta(seconds=ago_s)).isoformat().replace("+00:00", "Z"),
            "Date": (NOW - timedelta(seconds=ago_s)).isoformat().replace("+00:00", "Z"),
            "Snippet": subject_html, "Attachments": [], "Text": subject_html,
            "HTML": body_html,
        }
    return [
        m("ep06-m1", "Your quotation S00042", "Acme Srl", "info@acme.example", "Mario Rossi", "mario@cliente.example",
          "Dear Mario, please find here our quotation S00042 for 1,250.00 EUR.",
          "<div style=\"font-family:Segoe UI,Arial,sans-serif;font-size:14px;color:#1f2937;line-height:1.5\">"
          "<p>Dear Mario,</p><p>thank you for your request. Here is our quotation <b>S00042</b>:</p>"
          "<table cellpadding=\"8\" cellspacing=\"0\" style=\"border-collapse:collapse;margin:10px 0\">"
          "<tr style=\"background:#f6f4ef\"><th align=\"left\">Product</th><th align=\"right\">Amount</th></tr>"
          "<tr><td>ERP implementation &middot; 10 days</td><td align=\"right\">1,250.00 EUR</td></tr>"
          "<tr><td><b>Total</b></td><td align=\"right\"><b>1,250.00 EUR</b></td></tr></table>"
          "<p>Best regards,<br>Acme Srl</p></div>", 180, False),
        m("ep06-m2", "Welcome to the customer portal", "Acme Srl", "info@acme.example", "Giulia Bianchi", "giulia@cliente.example",
          "Your customer account is ready: set your password from this link.",
          "<div style=\"font-family:Segoe UI,Arial,sans-serif;font-size:14px;color:#1f2937;line-height:1.5\">"
          "<p>Hello Giulia,</p><p>your customer account is ready. You can follow your orders and invoices from the portal.</p>"
          "<p>Set your password using the link you received, then sign in as <b>giulia@cliente.example</b>.</p><p>Acme Srl</p></div>", 3600, True),
        m("ep06-m3", "Order S00043 confirmed", "Acme Srl", "orders@acme.example", "Mario Rossi", "mario@cliente.example",
          "Your order S00043 has been confirmed and is being prepared.",
          "<div style=\"font-family:Segoe UI,Arial,sans-serif;font-size:14px;color:#1f2937;line-height:1.5\">"
          "<p>Dear Mario,</p><p>your order <b>S00043</b> has been confirmed and is being prepared.</p>"
          "<p>Expected delivery: 23 December 2026.</p><p>Acme Srl</p></div>", 86400, True),
    ]


class MailHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # quiet
        pass

    def _send(self, obj):
        raw = json.dumps(obj).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urlparse(self.path).path
        msgs = _mail_messages()
        if path.endswith("/api/v1/search"):
            clean = [{k: v for k, v in m.items() if k not in ("HTML", "Text")} for m in msgs]
            self._send({"messages": clean, "messages_count": len(clean),
                        "messages_unread": sum(1 for m in clean if not m["Read"])})
            return
        if "/api/v1/message/" in path:
            mid = path.split("/api/v1/message/", 1)[1].split("/")[0]
            m = next((x for x in msgs if x["ID"] == mid), None)
            if m is None:
                self.send_response(404); self.end_headers(); return
            self._send(m)
            return
        self.send_response(404)
        self.end_headers()


def start_mailpit():
    srv = ThreadingHTTPServer(("127.0.0.1", 8025), MailHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()


if __name__ == "__main__":
    RT.pg_log_text = build_pg_log()
    RT.logs = fake_logs.__get__(RT, type(RT))
    RT.exec = fake_exec.__get__(RT, type(RT))
    start_mailpit()
    print(f"[ep06] db={DB} container={CNAME} pg_log_lines={len(RT.pg_log_text.splitlines())} mailpit=127.0.0.1:8025", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
