import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from dotenv import load_dotenv


load_dotenv()

DEFAULT_DATABASE_PATH = Path("app/fastretail.db")


def get_database_path() -> Path:
    configured_database = os.getenv("DATABASE_URL")
    if configured_database:
        database_path = Path(configured_database)
    else:
        database_path = DEFAULT_DATABASE_PATH

    if not database_path.is_absolute():
        database_path = Path.cwd() / database_path

    database_path.parent.mkdir(parents=True, exist_ok=True)
    return database_path


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(get_database_path())
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def initialize_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS product_analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_filename TEXT NOT NULL,
                content_type TEXT NOT NULL,
                s3_bucket TEXT NOT NULL,
                s3_key TEXT NOT NULL,
                s3_url TEXT NOT NULL,
                category TEXT NOT NULL,
                labels_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def save_product_analysis(
    *,
    original_filename: str,
    content_type: str,
    s3_bucket: str,
    s3_key: str,
    s3_url: str,
    category: str,
    labels: list[dict[str, Any]],
) -> int:
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO product_analyses (
                original_filename,
                content_type,
                s3_bucket,
                s3_key,
                s3_url,
                category,
                labels_json,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                original_filename,
                content_type,
                s3_bucket,
                s3_key,
                s3_url,
                category,
                json.dumps(labels),
                created_at,
            ),
        )
        return int(cursor.lastrowid)


def list_product_analyses(limit: int = 100) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                original_filename,
                content_type,
                s3_bucket,
                s3_key,
                s3_url,
                category,
                labels_json,
                created_at
            FROM product_analyses
            ORDER BY datetime(created_at) DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    analyses: list[dict[str, Any]] = []
    for row in rows:
        analysis = dict(row)
        analysis["labels"] = json.loads(analysis.pop("labels_json"))
        analyses.append(analysis)

    return analyses
