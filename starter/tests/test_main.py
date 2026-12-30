import io
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import main
from tests.balance_test_case import BalanceTestCase


class TestMain(BalanceTestCase):

    def test_demo_shows_every_feature_in_order(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main.main()
        text = output.getvalue()

        position = 0
        for expected in (
            "Balance updated: $100.00",
            "LOW BALANCE ALERT: $50.00 is below $75.00",
            "[INFO] Transaction demo-2 processed",
            "invoice INV-98765",
            "[WARNING] Transaction demo-5 failed: ValueError",
            "Undoing the last transaction...\nBalance updated: $175.00",
            "Redoing it...\nBalance updated: $1,375.00",
            "50/30/20 budget:\n  Needs: $687.50",
            "Zero-based budget:\n  Rent: $800.00",
            "Net balance: $1,375.00",
        ):
            found = text.find(expected, position)
            self.assertNotEqual(found, -1, f"Missing or misplaced: {expected}")
            position = found
        self.assertEqual(self.balance.get_balance(), 1375)

    def test_runs_as_a_script(self):
        script = Path(main.__file__)
        result = subprocess.run(
            [sys.executable, script.name],
            cwd=script.parent,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Net balance: $1,375.00", result.stdout)


if __name__ == "__main__":
    unittest.main()
