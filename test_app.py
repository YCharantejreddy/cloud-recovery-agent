import sqlite3
import unittest
from app import Recovery, run


class TestRecovery(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.agent = Recovery(self.db)

    def test_healthy(self):
        self.assertEqual(run("Healthy host")["operations"], 0)

    def test_pending(self):
        self.assertEqual(run("Approval pending")["operations"], 0)

    def test_resume_and_retry(self):
        result = run("Approved recovery")
        self.assertEqual(result["operations"], 3)
        self.assertTrue(result["same_on_retry"])
        self.assertEqual(result["trace"].count("Checked demo-03"), 1)

    def test_recent_backup(self):
        result = run("Recovery failed")
        self.assertNotIn("snapshot", result["trace"])
        self.assertEqual(result["state"], "escalated")

    def test_conflicting_retry(self):
        self.agent.handle("42", "demo-1")
        with self.assertRaises(ValueError):
            self.agent.handle("42", "demo-2", approved=True)

    def test_no_truthy_strings(self):
        with self.assertRaises(ValueError):
            self.agent.handle("42", "demo-1", approved="false")

    def test_restart(self):
        self.agent.handle("42", "demo-1")
        other = Recovery(self.db)
        self.assertEqual(other.handle("42", "demo-1", approved=True)["state"], "recovered")
