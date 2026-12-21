# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
"""Naming rules shared by every component (containers, databases, hosts, paths)."""
import hashlib
import re
from pathlib import Path

from .config import settings

PROJECT_RE = re.compile(r"^[a-z][a-z0-9-]{2,39}$")


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", s.lower()).strip("-")


def _short(s: str) -> str:
    return hashlib.sha1(s.encode()).hexdigest()[:6]


def db_name(project: str, branch: str) -> str:
    b = re.sub(r"[^a-z0-9]+", "_", branch.lower()).strip("_")[:30]
    return f"{project.replace('-', '_')}__{b}_{_short(branch)}"[:63]


def container(project: str, branch: str) -> str:
    return f"forgia-{project}-{slug(branch)[:30]}-{_short(branch)}"[:63]


def volume(project: str, branch: str) -> str:
    return container(project, branch) + "-data"


def hostname(project: str, branch: str, stage: str) -> str:
    if stage == "prod":
        return f"{project}.{settings.base_domain}"
    return f"{project}-{slug(branch)[:30]}.{settings.base_domain}"


DOMAIN_RE = re.compile(r"^(?=.{4,253}$)([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")


def domain_list(raw: str | None) -> list[str]:
    return [d for d in (x.strip().lower().rstrip(".") for x in re.split(r"[,\s;]+", raw or "")) if d]


def url(project: str, branch: str, stage: str) -> str:
    scheme = "https" if settings.cert_resolver else "http"
    port = f":{settings.public_port}" if settings.public_port else ""
    return f"{scheme}://{hostname(project, branch, stage)}{port}"


def src_dir(project: str, branch: str) -> Path:
    return Path(settings.data_dir) / "src" / project / f"{slug(branch)[:30]}-{_short(branch)}"


def backups_dir() -> Path:
    return Path(settings.data_dir) / "backups"
