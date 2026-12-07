from contextlib import asynccontextmanager
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI

from app.core.errors import register_exception_handlers
from app.infra.db import get_conn, pool
from app.modules.documents.router import documents_router
from app.modules.traces.router import traces_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    pool.open()
    try:
        yield
    finally:
        pool.close()


app = FastAPI(title="Claims Assistant", lifespan=lifespan)
register_exception_handlers(app)


@app.get("/health")
def health(conn: Annotated[psycopg.Connection, Depends(get_conn)]) -> dict[str, str]:
    conn.execute("SELECT 1").fetchone()
    return {"status": "ok", "db": "up"}


app.include_router(traces_router)
app.include_router(documents_router)
