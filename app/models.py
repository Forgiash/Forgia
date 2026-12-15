from datetime import datetime, timezone

from sqlalchemy import JSON, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


STAGES = ("prod", "staging", "dev")
BUILD_STATUSES = ("queued", "running", "success", "warning", "failed")


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(40), unique=True)
    repo: Mapped[str | None] = mapped_column(String(200))           # "owner/name" on GitHub
    git_token: Mapped[str | None] = mapped_column(String(200))      # for private repos
    webhook_secret: Mapped[str] = mapped_column(String(80))
    odoo_version: Mapped[str] = mapped_column(String(10), default="18.0")
    edition: Mapped[str] = mapped_column(String(20), default="community")
    addons_subdir: Mapped[str] = mapped_column(String(200), default="")
    auto_branches: Mapped[bool] = mapped_column(default=True)      # new pushed branch -> dev branch
    run_tests: Mapped[bool] = mapped_column(default=True)          # tests on dev builds
    # backup schedule: off | 6h | 12h | daily | weekly
    backup_frequency: Mapped[str] = mapped_column(String(10), default="daily")
    backup_hour: Mapped[int] = mapped_column(default=3)            # local hour for daily/weekly
    backup_keep_days: Mapped[int] = mapped_column(default=14)      # automatic backups kept this long
    backup_staging: Mapped[bool] = mapped_column(default=False)    # also back up staging branches
    # off-site copy: {"type": "sftp"|"s3", ...}; secrets never leave the API
    offsite: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    branches: Mapped[list["Branch"]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="Branch.id")
    backups: Mapped[list["Backup"]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="Backup.created_at.desc()")


class Branch(Base):
    __tablename__ = "branches"
    __table_args__ = (UniqueConstraint("project_id", "name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(120))
    stage: Mapped[str] = mapped_column(String(10), default="dev")
    # staging: next build refreshes the database from production
    refresh_from_prod: Mapped[bool] = mapped_column(default=True)
    # a GitHub push builds this branch; off = the webhook is received and ignored here
    auto_build: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    project: Mapped[Project] = relationship(back_populates="branches")
    builds: Mapped[list["Build"]] = relationship(
        back_populates="branch", cascade="all, delete-orphan", order_by="Build.id.desc()")


class Build(Base):
    __tablename__ = "builds"

    id: Mapped[int] = mapped_column(primary_key=True)
    branch_id: Mapped[int] = mapped_column(ForeignKey("branches.id", ondelete="CASCADE"))
    commit: Mapped[str | None] = mapped_column(String(64))
    message: Mapped[str] = mapped_column(String(300), default="")
    author: Mapped[str] = mapped_column(String(120), default="")
    trigger: Mapped[str] = mapped_column(String(20), default="manual")  # manual|push|create|restore
    status: Mapped[str] = mapped_column(String(10), default="queued")
    log: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    started_at: Mapped[datetime | None]
    finished_at: Mapped[datetime | None]

    branch: Mapped[Branch] = relationship(back_populates="builds")


class Backup(Base):
    __tablename__ = "backups"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    branch_name: Mapped[str] = mapped_column(String(120))
    kind: Mapped[str] = mapped_column(String(20), default="manual")  # manual|scheduled|daily|pre-deploy
    status: Mapped[str] = mapped_column(String(10), default="running")  # running|done|failed
    rel_path: Mapped[str] = mapped_column(String(300))  # under data_dir/backups, without extension
    size_bytes: Mapped[int] = mapped_column(default=0)
    offsite_status: Mapped[str] = mapped_column(String(10), default="")  # "" | ok | failed
    offsite_message: Mapped[str] = mapped_column(String(300), default="")
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    project: Mapped[Project] = relationship(back_populates="backups")


class MetricSample(Base):
    """CPU and memory, one row per minute and target ("host" = the whole server, "b:<id>" = a branch)."""
    __tablename__ = "metric_samples"
    id: Mapped[int] = mapped_column(primary_key=True)
    ts: Mapped[datetime] = mapped_column(index=True)
    target: Mapped[str] = mapped_column(String(120), index=True)  # host | b:<branch id> | c:<container>
    grp: Mapped[str] = mapped_column(String(80), default="")      # compose project of a container
    cpu: Mapped[float] = mapped_column(default=0.0)        # percent of the whole server
    mem: Mapped[float] = mapped_column(default=0.0)        # MB
    mem_limit: Mapped[float] = mapped_column(default=0.0)  # MB


class MetricHourly(Base):
    """Hourly averages and peaks, kept much longer than the per-minute samples."""
    __tablename__ = "metric_hourly"
    __table_args__ = (UniqueConstraint("target", "hour"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    hour: Mapped[datetime] = mapped_column(index=True)
    target: Mapped[str] = mapped_column(String(120), index=True)
    grp: Mapped[str] = mapped_column(String(80), default="")
    cpu_avg: Mapped[float] = mapped_column(default=0.0)
    cpu_max: Mapped[float] = mapped_column(default=0.0)
    mem_avg: Mapped[float] = mapped_column(default=0.0)
    mem_max: Mapped[float] = mapped_column(default=0.0)
    mem_limit: Mapped[float] = mapped_column(default=0.0)
    n: Mapped[int] = mapped_column(default=0)
