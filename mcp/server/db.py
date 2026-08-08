from __future__ import annotations

import os
from contextlib import contextmanager
from functools import lru_cache
from typing import Iterator

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool


class DatabaseNotConfigured(RuntimeError):
    pass


class OAuthConnection(psycopg.Connection):
    @classmethod
    def connect(cls, conninfo: str = "", **kwargs):
        endpoint_name = os.getenv("ENDPOINT_NAME")
        if endpoint_name:
            from databricks.sdk import WorkspaceClient
            credential = WorkspaceClient().postgres.generate_database_credential(endpoint=endpoint_name)
            kwargs["password"] = credential.token
        return super().connect(conninfo, **kwargs)


def _conninfo() -> str:
    explicit = os.getenv("BIOTAFLUX_DATABASE_URL")
    if explicit:
        return explicit
    if not all(os.getenv(k) for k in ["PGHOST", "PGDATABASE", "PGUSER"]):
        raise DatabaseNotConfigured("Set BIOTAFLUX_DATABASE_URL or PGHOST/PGDATABASE/PGUSER.")
    return (
        f"host={os.environ['PGHOST']} dbname={os.environ['PGDATABASE']} user={os.environ['PGUSER']} "
        f"port={os.getenv('PGPORT','5432')} sslmode={os.getenv('PGSSLMODE','require')}"
    )


@lru_cache(maxsize=1)
def pool() -> ConnectionPool:
    cls = OAuthConnection if os.getenv("ENDPOINT_NAME") else psycopg.Connection
    return ConnectionPool(
        conninfo=_conninfo(),
        connection_class=cls,
        min_size=1,
        max_size=8,
        open=True,
        kwargs={"row_factory": dict_row},
    )


@contextmanager
def connection() -> Iterator[psycopg.Connection]:
    with pool().connection() as conn:
        yield conn
