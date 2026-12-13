from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .names import PROJECT_RE

Stage = Literal["prod", "staging", "dev"]
Version = Literal["16.0", "17.0", "18.0", "19.0", "20.0"]


def normalize_repo(v: str | None) -> str | None:
    """Accepts owner/name, https://github.com/owner/name(.git), git@github.com:owner/name.git."""
    if not v or not v.strip():
        return None
    v = v.strip().removesuffix("/").removesuffix(".git")
    for prefix in ("https://github.com/", "http://github.com/", "github.com/", "git@github.com:"):
        if v.lower().startswith(prefix):
            v = v[len(prefix):]
    if v.count("/") != 1 or not all(v.split("/")):
        raise ValueError("formato atteso: owner/name, per esempio Bardinish/psbe-bardini")
    return v


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ProjectCreate(BaseModel):
    name: str
    repo: str | None = Field(None, description="owner/name su GitHub")
    git_token: str | None = None
    odoo_version: Version = "18.0"
    edition: Literal["community", "enterprise"] = "community"
    addons_subdir: str = ""
    production_branch: str = "main"
    auto_branches: bool = True
    run_tests: bool = True

    @field_validator("name")
    @classmethod
    def _name(cls, v: str) -> str:
        if not PROJECT_RE.match(v):
            raise ValueError("3-40 caratteri: minuscole, numeri e trattini, inizia con una lettera")
        if v in ("console", "www", "api", "traefik"):
            raise ValueError("nome riservato")
        return v

    @field_validator("repo")
    @classmethod
    def _repo(cls, v: str | None) -> str | None:
        return normalize_repo(v)


class ProjectUpdate(BaseModel):
    repo: str | None = None
    git_token: str | None = None
    odoo_version: Version | None = None
    addons_subdir: str | None = None
    auto_branches: bool | None = None
    run_tests: bool | None = None

    @field_validator("repo")
    @classmethod
    def _repo(cls, v: str | None) -> str | None:
        return normalize_repo(v)

    @field_validator("git_token")
    @classmethod
    def _token(cls, v: str | None) -> str | None:
        return v.strip() if v else v


class BuildOut(ORM):
    id: int
    branch_id: int
    commit: str | None
    message: str
    author: str
    trigger: str
    status: str
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None


class BuildDetail(BuildOut):
    log: str


class BranchOut(ORM):
    id: int
    project_id: int
    name: str
    stage: Stage
    url: str = ""
    container_status: str = ""
    last_build: BuildOut | None = None


class BranchCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    stage: Literal["staging", "dev"] = "dev"


class BranchUpdate(BaseModel):
    stage: Stage | None = None
    refresh_from_prod: bool | None = None


class ProjectOut(ORM):
    id: int
    name: str
    repo: str | None
    odoo_version: str
    edition: str
    addons_subdir: str
    auto_branches: bool
    run_tests: bool
    webhook_secret: str
    created_at: datetime
    branches: list[BranchOut] = []


class BackupOut(ORM):
    id: int
    project_id: int
    branch_name: str
    kind: str
    status: str
    size_bytes: int
    created_at: datetime


class BackupCreate(BaseModel):
    branch_id: int | None = None  # default: production


class RestoreIn(BaseModel):
    branch_id: int | None = None  # default: the branch the backup comes from
