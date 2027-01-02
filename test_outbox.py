"""Run with python -m unittest -v test_outbox. No broker or station.db needed."""

import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from outbox import (
    acknowledge_reading,
    enqueue_reading,
    get_oldest_reading,
    initialise_database,
)


def example(event_id, minute, flow):
    return {
        "event_id": event_id,
        "station_id": "PS-01",
        "observed_at": f"2026-12-01T09:{minute:02d}:00+00:00",
        "flow_lps": flow,
    }


class TestOutbox(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.db"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)
        initialise_database(self.db)

    def test_empty(self):
        self.assertIsNone(get_oldest_reading(self.db))
        self.assertFalse(acknowledge_reading(self.db, "unknown"))

    def test_peeking_twice_keeps_the_same_event(self):
        first = example("A", 4, 0.0)
        enqueue_reading(self.db, first)
        self.assertEqual(get_oldest_reading(self.db), first)
        self.assertEqual(get_oldest_reading(self.db), first)

    def test_fifo_uses_insertion_order_even_when_times_arrive_out_of_order(self):
        first = example("B", 9, None)
        second = example("A", 4, 0.0)
        enqueue_reading(self.db, first)
        enqueue_reading(self.db, second)
        self.assertEqual(get_oldest_reading(self.db), first)
        self.assertTrue(acknowledge_reading(self.db, "B"))
        self.assertEqual(get_oldest_reading(self.db), second)

    def test_wrong_and_repeated_ack_cannot_delete_another_reading(self):
        first = example("A", 4, 0.0)
        second = example("B", 9, None)
        enqueue_reading(self.db, first)
        enqueue_reading(self.db, second)
        self.assertFalse(acknowledge_reading(self.db, "B"))
        self.assertEqual(get_oldest_reading(self.db), first)
        self.assertTrue(acknowledge_reading(self.db, "A"))
        self.assertFalse(acknowledge_reading(self.db, "A"))
        self.assertEqual(get_oldest_reading(self.db), second)

    def test_duplicate_pending_id_preserves_original(self):
        original = example("A", 4, 0.0)
        enqueue_reading(self.db, original)
        with self.assertRaises(sqlite3.IntegrityError):
            enqueue_reading(self.db, example("A", 4, 19.8))
        self.assertEqual(get_oldest_reading(self.db), original)

    def test_close_reopen_and_acknowledge(self):
        original = example("A", 9, None)
        enqueue_reading(self.db, original)
        self.db.close()
        reopened = sqlite3.connect(self.path)
        self.addCleanup(reopened.close)
        initialise_database(reopened)
        self.assertEqual(get_oldest_reading(reopened), original)
        self.assertTrue(acknowledge_reading(reopened, "A"))
        reopened.close()
        final = sqlite3.connect(self.path)
        self.addCleanup(final.close)
        self.assertIsNone(get_oldest_reading(final))

    def test_committed_event_survives_abrupt_publisher_exit(self):
        # Only the child process exits abruptly. The parent checks the result.
        code = """
import os, sqlite3, sys
from outbox import enqueue_reading
db = sqlite3.connect(sys.argv[1])
enqueue_reading(db, {"event_id": "C", "station_id": "PS-01",
                     "observed_at": "2026-12-01T09:09:00+00:00", "flow_lps": None})
os._exit(17)
"""
        child = subprocess.run(
            [sys.executable, "-B", "-c", code, str(self.path)],
            cwd=Path(__file__).resolve().parent,
            timeout=10,
        )
        self.assertEqual(child.returncode, 17)
        self.assertEqual(get_oldest_reading(self.db), example("C", 9, None))

    def test_rename_keeps_existing_reading(self):
        original = example("A", 4, 0.0)
        enqueue_reading(self.db, original)
        self.db.execute("ALTER TABLE outbox RENAME COLUMN created_at TO create_at")
        with self.assertRaisesRegex(RuntimeError, "create_at"):
            initialise_database(self.db)
        self.db.execute("ALTER TABLE outbox RENAME COLUMN create_at TO created_at")
        initialise_database(self.db)
        self.assertEqual(get_oldest_reading(self.db), original)


if __name__ == "__main__":
    unittest.main()
