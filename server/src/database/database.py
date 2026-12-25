from contextlib import contextmanager
import os
from pathlib import Path
from psycopg import rows
from psycopg_pool import ConnectionPool
_pool: ConnectionPool | None = None

def create_db_pool(uri: str, min_size: int = 2, max_size: int = 10) -> None:
    global _pool
    _pool = ConnectionPool(
        conninfo=uri,
        min_size=min_size,
        max_size=max_size,
        open=True,
    )

def close_db_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None

def _get_db():
    if _pool is None:
        raise RuntimeError("Database pool is not initialised.")
    return _pool.connection()

@contextmanager
def get_db_access():
    with _get_db() as conn:
        yield conn

def read_many_query(query, params=None):
    with get_db_access() as conn:
        cur = conn.cursor(row_factory=rows.dict_row)
        cur.execute(query, params)
        return cur.fetchall()

def read_single_query(query, params=None):
    with get_db_access() as conn:
        cur = conn.cursor(row_factory=rows.dict_row)
        cur.execute(query, params)
        return cur.fetchone()

def write_query(query, params=None):
    with get_db_access() as conn:
        cur = conn.cursor(row_factory=rows.dict_row)
        cur.execute(query, params)

def run_sql_file(filename: str):
    with _get_db() as conn:
        cursor = conn.cursor()
        run_sql_file_from_cursor(filename=filename, cursor=cursor)

def run_sql_file_from_cursor(filename: str, cursor):
    path = Path(__file__).resolve().parent / "sql" / f"{filename}.sql"
    with open(path, "r", encoding="utf-8") as f:
        cursor.execute(f.read())