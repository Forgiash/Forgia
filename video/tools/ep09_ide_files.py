#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo files for the Episode 9 online editor (JupyterLab + "Odoo shell" kernel).

The branch checkout of acme-erp / feature/invoicing is filled with a small Odoo 19 addon
(acme_invoicing) and a notebook, so the editor shows realistic code and notebooks. The kernel
"Odoo shell" runs locally with the same startup script the real editor uses (web side): here
odoo_env.py provides a simulated `env` on a small in-memory database, enough for the notebook.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / "_work"
IDE_WORK = WORK / "ep09_ide"
DB_NAME = "acme_erp__feature_invoicing_5c2226"

MODULE_FILES: dict[str, str] = {
    "acme_invoicing/__init__.py": "from . import models\n",
    "acme_invoicing/__manifest__.py": """{
    "name": "ACME Invoicing",
    "version": "19.0.1.0.0",
    "summary": "Invoicing tweaks for ACME ERP",
    "depends": ["account", "sale"],
    "data": ["views/account_move_views.xml"],
    "license": "LGPL-3",
    "installable": True,
}
""",
    "acme_invoicing/models/__init__.py": "from . import account_move\n",
    "acme_invoicing/models/account_move.py": '''from odoo import fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    acme_priority = fields.Selection(
        [("normal", "Normal"), ("high", "High")],
        string="ACME priority",
        default="normal",
    )

    def action_post(self):
        for move in self:
            if move.acme_priority == "high":
                move.narration = (move.narration or "") + "<p>Priority invoice</p>"
        return super().action_post()
''',
    "acme_invoicing/views/account_move_views.xml": """<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_move_form_acme_priority" model="ir.ui.view">
        <field name="name">account.move.form.acme.priority</field>
        <field name="model">account.move</field>
        <field name="inherit_id" ref="account.view_move_form"/>
        <field name="arch" type="xml">
            <xpath expr="//field[@name='invoice_date']" position="after">
                <field name="acme_priority"/>
            </xpath>
        </field>
    </record>
</odoo>
""",
    "README.md": """# acme/odoo-addons

Odoo 19 addons for ACME ERP.

- `acme_invoicing`: priority flag on invoices; a high priority invoice gets a note when posted.
""",
}

NOTEBOOK = {
    "cells": [
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": ["env['res.partner'].search_count([('customer_rank', '>', 0)])"],
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "partners = env['res.partner'].search([('customer_rank', '>', 0)], order='name', limit=5)\n",
                "partners.mapped('name')",
            ],
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "partner = env['res.partner'].create({'name': 'Ribbon Studio', 'customer_rank': 1})\n",
                "env.cr.commit()\n",
                "partner",
            ],
        },
    ],
    "metadata": {
        "kernelspec": {"display_name": "Odoo shell", "language": "python", "name": "odoo"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

ODOO_ENV = r'''"""Kernel "Odoo shell" for the Episode 9 recording.

Same environment as `odoo shell`: `env` is a superuser environment on the branch database
(simulated, in memory), changes are kept only after env.cr.commit().
"""


class _Cursor:
    def __init__(self):
        self.commits = 0

    def commit(self):
        self.commits += 1
        return None

    def rollback(self):
        return None

    def execute(self, sql, params=None):
        return None


class _Record:
    def __init__(self, model, data):
        self._model = model
        self._data = data

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return self._data.get(name)

    def __repr__(self):
        return f"{self._model._name}({self._data['id']},)"


class _Recordset:
    def __init__(self, model, rows):
        self._model = model
        self._rows = rows

    def __len__(self):
        return len(self._rows)

    def __iter__(self):
        return (_Record(self._model, r) for r in self._rows)

    def __bool__(self):
        return bool(self._rows)

    def __repr__(self):
        ids = ", ".join(str(r["id"]) for r in self._rows[:8])
        return f"{self._model._name}({ids})"

    def mapped(self, name):
        out = []
        for r in self._rows:
            v = r.get(name)
            if isinstance(v, list):
                out.extend(v)
            else:
                out.append(v)
        return out

    def ensure_one(self):
        if len(self._rows) != 1:
            raise ValueError("Expected singleton: %s" % self._model._name)
        return _Record(self._model, self._rows[0])

    def search_count(self, domain):
        return self._model.search_count(domain)

    def search(self, domain, **kw):
        return self._model.search(domain, **kw)

    def create(self, vals):
        return self._model.create(vals)


class _Model:
    def __init__(self, name, rows, next_id=None):
        self._name = name
        self.rows = rows
        self._next_id = next_id or (max((r["id"] for r in rows), default=0) + 1)

    @staticmethod
    def _match(row, domain):
        for field, op, value in domain:
            v = row.get(field)
            if op == "=" and v != value:
                return False
            if op == ">" and not (v is not None and v > value):
                return False
            if op == ">=" and not (v is not None and v >= value):
                return False
            if op == "ilike" and (value or "").lower() not in str(v or "").lower():
                return False
            if op == "in" and v not in value:
                return False
        return True

    def search(self, domain, limit=None, order=None):
        rows = [r for r in self.rows if self._match(r, domain)]
        if order:
            key = order.split()[0]
            rows.sort(key=lambda r: (r.get(key) is None, r.get(key)), reverse="desc" in order.lower())
        if limit:
            rows = rows[:limit]
        return _Recordset(self, rows)

    def search_count(self, domain):
        return len(self.search(domain))

    def create(self, vals):
        row = {"id": self._next_id, "name": False, "customer_rank": 0, "active": True}
        row.update(vals)
        self._next_id += 1
        self.rows.append(row)
        return _Recordset(self, [row])


PARTNERS = [
    {"id": 1, "name": "Azure Interior", "customer_rank": 3},
    {"id": 2, "name": "Deco Addict", "customer_rank": 2},
    {"id": 3, "name": "Gemini Furniture", "customer_rank": 1},
    {"id": 4, "name": "Lumber Inc", "customer_rank": 2},
    {"id": 5, "name": "Wood Corner", "customer_rank": 1},
    {"id": 6, "name": "OpenWood", "customer_rank": 1},
    {"id": 7, "name": "Ready Mat", "customer_rank": 1},
    {"id": 8, "name": "The Jackson Group", "customer_rank": 1},
    {"id": 9, "name": "Marc Demo", "customer_rank": 0},
    {"id": 10, "name": "Joel Willis", "customer_rank": 0},
]
PARTNERS += [{"id": i, "name": "Contact %02d" % i, "customer_rank": 0} for i in range(11, 42)]


class _Env:
    def __init__(self, db):
        self.dbname = db
        self.cr = _Cursor()
        self.uid = 1
        self.context = {"lang": "en_US", "tz": "Europe/Rome"}
        self._models = {
            "res.partner": _Model("res.partner", PARTNERS, next_id=42),
            "res.users": _Model("res.users", [{"id": 1, "name": "OdooBot", "login": "__system__"},
                                              {"id": 2, "name": "Mitchell Admin", "login": "admin"},
                                              {"id": 3, "name": "Marc Demo", "login": "marc"}]),
            "sale.order": _Model("sale.order", [{"id": i, "name": "S%05d" % i, "state": "sale"} for i in range(1, 10)]),
            "account.move": _Model("account.move", [{"id": i, "name": "INV/2026/%05d" % i, "state": "posted"}
                                                    for i in range(1, 7)]),
        }
        self.user = _Recordset(self._models["res.users"], [self._models["res.users"].rows[1]])

    def __getitem__(self, name):
        if name not in self._models:
            raise KeyError("'%s' is not a valid model in this database" % name)
        return _Recordset(self._models[name], self._models[name].rows)

    def __contains__(self, name):
        return name in self._models

    def ref(self, xmlid):
        return _Record(self._models["res.users"], self._models["res.users"].rows[1])


odoo = None
env = _Env("__DB__")
self = env.user
print(f"Odoo shell: env -> {env.dbname}  |  env.cr.commit()")
'''

ODOO_UPDATE_CMD = r'''@echo off
if "%~1"=="" (
  echo odoo-update ^<module[,module...]^>
  exit /b 2
)
echo 2026-12-22 10:42:11,208 1 INFO __DB__ odoo.modules.loading: loading 1 modules...
echo 2026-12-22 10:42:11,512 1 INFO __DB__ odoo.modules.registry: module %~1: creating or updating database tables
echo 2026-12-22 10:42:12,077 1 INFO __DB__ odoo.modules.loading: loading %~1/views/account_move_views.xml
echo 2026-12-22 10:42:12,301 1 INFO __DB__ odoo.modules.loading: Modules loaded.
echo 2026-12-22 10:42:12,305 1 INFO __DB__ odoo.service.server: Initiating shutdown
'''


def write_checkout(root: Path) -> None:
    """Write the demo addon, README and notebook into a (simulated) branch checkout."""
    root.mkdir(parents=True, exist_ok=True)
    for rel, text in MODULE_FILES.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
    (root / "explore.ipynb").write_text(json.dumps(NOTEBOOK, indent=1), encoding="utf-8", newline="\n")


def odoo_env_text() -> str:
    return ODOO_ENV.replace("__DB__", DB_NAME)


def odoo_update_text() -> str:
    return ODOO_UPDATE_CMD.replace("__DB__", DB_NAME)
