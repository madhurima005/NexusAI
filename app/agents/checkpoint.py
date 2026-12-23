import sqlite3

from pathlib import Path

from functools import lru_cache

from langgraph.checkpoint.sqlite import (
    SqliteSaver
)


@lru_cache(maxsize=1)
def get_checkpointer():

    database_path = Path(
        "storage/checkpoints/nexusai.db"
    )

    database_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        str(database_path),
        check_same_thread=False,
        timeout=30
    )

    connection.execute(
        "PRAGMA journal_mode=WAL"
    )

    return SqliteSaver(connection)