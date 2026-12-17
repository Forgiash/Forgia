from datetime import datetime
from typing import Literal

from pydantic import model_validator, BaseModel, ConfigDict, Field, field_validator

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


Frequency = Literal["off", "6h", "12h", "daily", "weekly"]


class OffsiteIn(BaseModel):
    """One off-site destination. Secrets left empty keep the stored value of the same id."""
    id: str = Field("", max_length=40)
    name: str = Field("", max_length=60)   # shown in the console and in the logs
    enabled: bool = True
    type: Literal["", "sftp", "s3"] = ""
    host: str = ""            # sftp
    port: int = 22
    user: str = ""
    password: str | None = None
    endpoint: str = ""        # s3, e.g. https://s3.eu-central-1.amazonaws.com
    bucket: str = ""
    region: str = ""
    access_key: str = ""
    secret_key: str | None = None
    path: str = "forgia-backups"


class ProjectUpdate(BaseModel):
    backup_frequency: Frequency | None = None
    backup_hour: int | None = Field(None, ge=0, le=23)
    backup_keep_days: int | None = Field(None, ge=1, le=3650)
    backup_staging: bool | None = None
    # any number of destinations; a single object (older consoles) is one destination
    offsite: list[OffsiteIn] | OffsiteIn | None = None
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
    offset: int = 0       # first line included in `log`
    total_lines: int = 0  # lines in the whole log, to ask for the next part with ?after=


class BranchOut(ORM):
    id: int
    project_id: int
    name: str
    stage: Stage
    refresh_from_prod: bool = False
    auto_build: bool = True
    url: str = ""
    container_status: str = ""
    last_build: BuildOut | None = None


class BranchCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    stage: Literal["staging", "dev"] = "dev"


class BranchRename(BaseModel):
    name: str = Field(min_length=1, max_length=120, pattern=r"^[A-Za-z0-9._][A-Za-z0-9._/-]*$")
    replace: bool = False  # a non-production branch that already has the new name is deleted first


class BranchUpdate(BaseModel):
    stage: Stage | None = None
    refresh_from_prod: bool | None = None
    auto_build: bool | None = None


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
    my_role: str = ""          # the caller's role in this project: admin | tester | developer
    backup_frequency: str = "daily"
    backup_hour: int = 3
    backup_keep_days: int = 14
    backup_staging: bool = False
    offsite: list[dict] = []
    created_at: datetime
    branches: list[BranchOut] = []

    @field_validator("offsite", mode="before")
    @classmethod
    def _offsite(cls, v):  # filled in by project_out (an older version stored a single dict)
        return v if isinstance(v, list) else []

    @model_validator(mode="before")
    @classmethod
    def _old_rows(cls, v):
        """Projects created before a column existed may hold NULL there: use the defaults."""
        if not isinstance(v, dict):
            v = {k: getattr(v, k) for k in cls.model_fields if hasattr(v, k)}
        optional = {k for k, f in cls.model_fields.items() if not f.is_required()}
        return {k: x for k, x in v.items() if x is not None or k not in optional}


class BackupOut(ORM):
    id: int
    project_id: int
    branch_name: str
    kind: str
    status: str
    size_bytes: int
    offsite_status: str | None = ""
    offsite_message: str | None = ""
    offsite_results: list[dict] = []   # one entry per destination
    created_at: datetime

    @field_validator("offsite_results", mode="before")
    @classmethod
    def _results(cls, v):
        return v if isinstance(v, list) else []


class BackupCreate(BaseModel):
    branch_id: int | None = None  # default: production


class RestoreIn(BaseModel):
    branch_id: int | None = None  # default: the branch the backup comes from
