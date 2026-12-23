# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
from collections.abc import Iterator

from sqlalchemy import create_engine, event
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker

from .config import settings

# how long a query waits for another one to finish (the default is 5). Not more: builds and async
# endpoints write from the event loop, which stands still meanwhile
SQLITE_WAIT_S = 15
_sqlite = settings.database_url.startswith("sqlite")
_args = {"check_same_thread": False, "timeout": SQLITE_WAIT_S} if _sqlite else {}
engine = create_engine(settings.database_url, connect_args=_args, pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


@event.listens_for(engine, "checkin")
def _no_open_transaction(dbapi_conn, _record) -> None:
    """After a COMMIT refused with "database is locked" SQLAlchemy considers the transaction closed, but
    SQLite keeps it open with its lock: back in the pool, that connection would block everyone else."""
    if _sqlite and dbapi_conn is not None and dbapi_conn.in_transaction:
        dbapi_conn.rollback()


def is_locked(e: OperationalError) -> bool:
    return _sqlite and "database is locked" in str(e.orig)


def get_session() -> Iterator[Session]:
    with SessionLocal() as s:
        yield s


def add_missing_columns(base) -> list[str]:
    """Tiny migration: add columns that exist in the models but not yet in the database."""
    from sqlalchemy import JSON, inspect, text

    added = []
    insp = inspect(engine)
    with engine.begin() as conn:
        for table in base.metadata.sorted_tables:
            if not insp.has_table(table.name):
                continue
            have = {c["name"] for c in insp.get_columns(table.name)}
            for col in table.columns:
                if col.name in have:
                    continue
                ddl = col.type.compile(dialect=engine.dialect)
                default = col.default.arg if col.default is not None and not callable(col.default.arg) else None
                sql = f'ALTER TABLE "{table.name}" ADD COLUMN "{col.name}" {ddl}'
                if isinstance(default, bool):
                    sql += f" DEFAULT {'1' if default and engine.dialect.name == 'sqlite' else 'true' if default else '0' if engine.dialect.name == 'sqlite' else 'false'}"
                elif isinstance(default, (int, float)):
                    sql += f" DEFAULT {default}"
                elif isinstance(default, str):
                    sql += " DEFAULT '" + default.replace("'", "''") + "'"
                conn.execute(text(sql))
                if isinstance(col.type, JSON):  # e.g. default=dict: fill existing rows with an empty object
                    conn.execute(text(f'UPDATE "{table.name}" SET "{col.name}" = \'{{}}\' WHERE "{col.name}" IS NULL'))
                added.append(f"{table.name}.{col.name}")
    return added
