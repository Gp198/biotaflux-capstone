from __future__ import annotations

import os
import threading
import time
from contextlib import contextmanager
from typing import Any, Iterator

import pg8000.dbapi
from databricks.sdk import WorkspaceClient


pg8000.dbapi.paramstyle = "format"


class DatabaseNotConfigured(RuntimeError):
    pass


_w = WorkspaceClient()
_token_lock = threading.Lock()
_cached_token: str | None = None
_token_refresh_at = 0.0


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise DatabaseNotConfigured(f"Missing required environment variable: {name}")
    return value


def pg_user() -> str:
    """Return the Postgres OAuth role for this app.

    Databricks Apps inject DATABRICKS_CLIENT_ID automatically. Lakebase OAuth
    roles for apps use that client ID as the Postgres username. PGUSER can be
    supplied explicitly for local testing.
    """
    return os.getenv("PGUSER") or _required("DATABRICKS_CLIENT_ID")


DEFAULT_ENDPOINT_NAME = "projects/biotaflux-lakebase/branches/production/endpoints/primary"

def endpoint_name() -> str:
    """Return the Lakebase endpoint used for OAuth credential generation.

    ENDPOINT_NAME can override this for portability. The default is the
    BiotaFlux production endpoint used by this capstone deployment.
    """
    return os.getenv("ENDPOINT_NAME") or DEFAULT_ENDPOINT_NAME


def _database_token(force_refresh: bool = False) -> str:
    """Generate/cache a temporary Lakebase database credential.

    Lakebase credentials are short-lived. Cache for 45 minutes so normal MCP
    traffic does not request a new credential for every SQL statement, while
    still refreshing well before expiry.
    """
    global _cached_token, _token_refresh_at

    now = time.monotonic()
    if not force_refresh and _cached_token and now < _token_refresh_at:
        return _cached_token

    with _token_lock:
        now = time.monotonic()
        if not force_refresh and _cached_token and now < _token_refresh_at:
            return _cached_token

        response = _w.api_client.do(
            method="POST",
            path="/api/2.0/postgres/credentials",
            body={"endpoint": endpoint_name()},
        )
        token = response.get("token")
        if not token:
            raise RuntimeError("Databricks did not return a Lakebase database credential.")

        _cached_token = token
        _token_refresh_at = time.monotonic() + (45 * 60)
        return token


def open_connection():
    """Open an SSL Lakebase connection using the app service principal.

    The timeout is intentionally bounded so a database/network problem returns
    an MCP error before the Playground tool-call deadline instead of hanging.
    """
    started = time.perf_counter()
    token_started = time.perf_counter()
    token = _database_token()
    token_ms = (time.perf_counter() - token_started) * 1000

    conn_started = time.perf_counter()
    conn = pg8000.dbapi.connect(
        host=_required("PGHOST"),
        port=int(os.getenv("PGPORT", "5432")),
        database=os.getenv("PGDATABASE", "databricks_postgres"),
        user=pg_user(),
        password=token,
        ssl_context=True,
        timeout=int(os.getenv("PGCONNECT_TIMEOUT", "15")),
    )
    connect_ms = (time.perf_counter() - conn_started) * 1000
    total_ms = (time.perf_counter() - started) * 1000
    print(
        f"[biotaflux-db] connection ready token_ms={token_ms:.0f} "
        f"connect_ms={connect_ms:.0f} total_ms={total_ms:.0f}",
        flush=True,
    )
    return conn


@contextmanager
def connection() -> Iterator[Any]:
    conn = open_connection()
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def cursor(*, commit: bool = False):
    """Yield (connection, cursor) and handle commit/rollback/close safely."""
    conn = open_connection()
    cur = conn.cursor()
    try:
        yield conn, cur
        if commit:
            conn.commit()
    except Exception:
        try:
            conn.rollback()
        finally:
            raise
    finally:
        try:
            cur.close()
        finally:
            conn.close()


def _columns(cur) -> list[str]:
    if not cur.description:
        return []
    return [column[0] for column in cur.description]


def fetchone_dict(cur) -> dict[str, Any] | None:
    row = cur.fetchone()
    if row is None:
        return None
    return dict(zip(_columns(cur), row))


def fetchall_dict(cur) -> list[dict[str, Any]]:
    rows = cur.fetchall()
    columns = _columns(cur)
    return [dict(zip(columns, row)) for row in rows]


def healthcheck() -> dict[str, Any]:
    """Validate OAuth + PostgreSQL connectivity without exposing credentials."""
    with cursor() as (_, cur):
        cur.execute(
            """
            SELECT
                current_database() AS database,
                current_user AS db_user,
                (SELECT COUNT(*) FROM biotaflux.surprise_signals) AS signals,
                (SELECT COUNT(*) FROM biotaflux.knowledge_documents WHERE embedding IS NOT NULL) AS embedded_documents
            """
        )
        row = fetchone_dict(cur) or {}
        return {"ok": True, **row}
