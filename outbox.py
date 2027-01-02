import json
import sqlite3


def initialise_database(db: sqlite3.Connection) -> None:
    with db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS outbox (
                id INTEGER PRIMARY KEY,
                event_id TEXT NOT NULL UNIQUE,
                station_id TEXT NOT NULL,
                observed_at TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


def enqueue_reading(db: sqlite3.Connection, reading: dict) -> None:
    measurement = json.dumps(reading, allow_nan=False)
    with db:
        db.execute(
            """
            INSERT INTO outbox (event_id, station_id, observed_at, payload)
            VALUES (?, ?, ?, ?)
            """,
            (
                reading["event_id"],
                reading["station_id"],
                reading["observed_at"],
                measurement,
            ),
        )


def get_oldest_reading(db: sqlite3.Connection) -> dict | None:

    row = db.execute(
        """
        SELECT payload FROM OUTBOX ORDER BY id ASC LIMIT 1
        """
    ).fetchone()

    if row is None:
        return None
    return json.loads(row[0])


def acknowledge_reading(db: sqlite3.Connection, event_id: str) -> bool:
    with db:
        result = db.execute(
            """
            DELETE FROM OUTBOX WHERE event_id = ?
            AND id = (SELECT MIN(id) FROM OUTBOX) """,
            (event_id,),
        )
    return result.rowcount == 1
