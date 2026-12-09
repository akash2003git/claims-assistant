from collections.abc import Iterator

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.core.config import settings

pool = ConnectionPool(
    conninfo=settings.database_url,
    open=False,
    check=ConnectionPool.check_connection,
    kwargs={"row_factory": dict_row},
)


def get_conn() -> Iterator[psycopg.Connection]:
    with pool.connection() as conn:
        yield conn  # checks out a conn, runs the route, returns it to pool after
