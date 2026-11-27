"""Synthetic model of source-scoped conversation catalog reconciliation.

This module never opens a product database. All data is created in memory.
"""

import sqlite3


def sample_db() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.executescript(
        """
        CREATE TABLE catalog(host_id TEXT NOT NULL, thread_id TEXT NOT NULL,
                             last_seen INTEGER NOT NULL,
                             PRIMARY KEY(host_id, thread_id));
        CREATE TABLE sync_state(host_id TEXT PRIMARY KEY, revision INTEGER NOT NULL);
        INSERT INTO catalog VALUES ('chatgpt', 'old-deleted', 1);
        INSERT INTO catalog VALUES ('chatgpt', 'recent-valid', 100);
        INSERT INTO catalog VALUES ('other-source', 'unrelated', 1);
        INSERT INTO sync_state VALUES ('chatgpt', 7);
        INSERT INTO sync_state VALUES ('other-source', 3);
        """
    )
    return db


def reconcile(db: sqlite3.Connection, host_id: str, remote_ids: set[str],
              oldest_scanned: int) -> int:
    """Remove only confirmed-absent rows within the scanned time range."""
    rows = db.execute(
        "SELECT thread_id FROM catalog WHERE host_id=? AND last_seen>=?",
        (host_id, oldest_scanned),
    ).fetchall()
    missing = [thread_id for (thread_id,) in rows if thread_id not in remote_ids]
    with db:
        db.executemany(
            "DELETE FROM catalog WHERE host_id=? AND thread_id=?",
            [(host_id, thread_id) for thread_id in missing],
        )
        db.execute(
            "UPDATE sync_state SET revision=revision+1 WHERE host_id=?",
            (host_id,),
        )
    return len(missing)


if __name__ == "__main__":
    connection = sample_db()
    reconcile(connection, "chatgpt", {"recent-valid"}, oldest_scanned=50)
    print("After recent scan:", connection.execute("SELECT * FROM catalog").fetchall())
    reconcile(connection, "chatgpt", {"recent-valid"}, oldest_scanned=0)
    print("After full scan:", connection.execute("SELECT * FROM catalog").fetchall())
    print("Integrity:", connection.execute("PRAGMA quick_check").fetchone()[0])
