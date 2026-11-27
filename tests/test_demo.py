import unittest

from demo import reconcile, sample_db


class ReconciliationTests(unittest.TestCase):
    def test_full_scan_removes_old_stale_row_and_preserves_other_source(self):
        db = sample_db()
        self.assertEqual(reconcile(db, "chatgpt", {"recent-valid"}, 50), 0)
        self.assertIn(("chatgpt", "old-deleted"), db.execute(
            "SELECT host_id, thread_id FROM catalog"
        ).fetchall())
        self.assertEqual(reconcile(db, "chatgpt", {"recent-valid"}, 0), 1)
        self.assertEqual(db.execute("SELECT host_id, thread_id FROM catalog ORDER BY host_id, thread_id").fetchall(),
                         [("chatgpt", "recent-valid"), ("other-source", "unrelated")])
        self.assertEqual(db.execute("SELECT revision FROM sync_state WHERE host_id='other-source'").fetchone()[0], 3)
        self.assertEqual(db.execute("PRAGMA quick_check").fetchone()[0], "ok")


if __name__ == "__main__":
    unittest.main()
