import sqlite3
import atexit

from pathlib import Path
from functools import lru_cache

from sqlalchemy.engine import make_url

from langgraph.checkpoint.sqlite import SqliteSaver

from app.core.config import settings


@lru_cache(maxsize=1)
def get_multi_agent_checkpointer():

    # Production checkpoint storage
    if settings.CHECKPOINT_BACKEND == "postgres":

        from psycopg.rows import dict_row
        from psycopg_pool import ConnectionPool

        from langgraph.checkpoint.postgres import (
            PostgresSaver
        )

        database_url = make_url(
            settings.DATABASE_URL
        ).set(
            drivername="postgresql"
        ).render_as_string(
            hide_password=False
        )

        pool = ConnectionPool(

            conninfo=database_url,

            min_size=1,

            max_size=2,

            kwargs={
                "autocommit": True,
                "prepare_threshold": 0,
                "row_factory": dict_row
            },

            open=False
        )

        pool.open(wait=True)

        atexit.register(pool.close)

        return PostgresSaver(pool)

    if settings.CHECKPOINT_BACKEND != "sqlite":

        raise ValueError(
            "Unsupported checkpoint backend."
        )

    # Local checkpoint storage
    checkpoint_path = Path(
        "storage/checkpoints/multi_agent.db"
    )

    checkpoint_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(

        str(checkpoint_path),

        check_same_thread=False,

        timeout=30
    )

    connection.execute(
        "PRAGMA journal_mode=WAL;"
    )

    atexit.register(connection.close)

    return SqliteSaver(connection)