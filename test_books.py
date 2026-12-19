import unittest
from books import cents, display, post, statements

ROW = ["2025-01-02", "Lease", "Rent", "0.10", "Cash", "0.10"]


class Books(unittest.TestCase):
    def test_loss(self):
        balances, totals = statements(post([ROW] * 3))
        self.assertEqual(balances["Cash"], -30)
        self.assertEqual(totals["income"], -30)
        self.assertEqual(display(totals["closing equity"]), "-0.30")

    def test_reject(self):
        for index, value in [(3, "0.11"), (2, "Cash"), (2, "Missing"), (0, "bad")]:
            row = ROW.copy()
            row[index] = value
            with self.assertRaises(ValueError):
                post([row])

    def test_tampering(self):
        ledger = post([ROW])
        ledger["Cash"].clear()
        with self.assertRaises(ValueError):
            statements(ledger)

    def test_precision(self):
        for value in ["NaN", "-1", "0.001"]:
            with self.assertRaises(ValueError):
                cents(value)

    def test_credit_purchase(self):
        _, totals = statements(post([["2025-02-01", "Lens", "Equipment", "55", "Payables", "55"]]))
        self.assertEqual(totals["liabilities"], 5500)
        self.assertEqual(totals["income"], 0)
