# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from .config import settings

_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=_args, pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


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
