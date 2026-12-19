import importlib.util
import json
import unittest
from pathlib import Path
from review import RefundLedger, run, valid


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.ledger = RefundLedger()
        self.addCleanup(self.ledger.db.close)

    def test_traces(self):
        for case in json.loads(Path("cases.json").read_text()):
            self.assertEqual(valid(case["trace"]["events"]), case["expected"], case["id"])

    def test_replay(self):
        request = {"request_id": "demo", "cents": 2500, "decision": "approve"}
        self.assertEqual(self.ledger.apply(request)["status"], "recorded")
        self.assertEqual(self.ledger.apply(request)["status"], "replayed")
        with self.assertRaises(ValueError):
            self.ledger.apply(dict(request, cents=1))

    def test_reject(self):
        self.assertEqual(self.ledger.apply({"decision": "reject"})["status"], "rejected")
        self.assertEqual(self.ledger.db.execute("SELECT COUNT(*) FROM refunds").fetchone(), (0,))

    @unittest.skipUnless(importlib.util.find_spec("langgraph"), "Install langgraph to run the graph")
    def test_interrupt_and_resume(self):
        for key, action, outcome in [("a","approve","recorded"), ("a","approve","replayed"),
                                     ("b","reject","rejected")]:
            self.assertEqual(run(self.ledger, key, 900, lambda prompt: action), outcome)
