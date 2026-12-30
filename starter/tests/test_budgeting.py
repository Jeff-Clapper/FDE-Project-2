import unittest
from decimal import Decimal
from unittest.mock import Mock

from budgeting.budget_planner import BudgetPlanner
from budgeting.budget_strategy import (
    BudgetStrategy,
    FiftyThirtyTwentyStrategy,
    ZeroBasedStrategy,
)


class TestFiftyThirtyTwenty(unittest.TestCase):

    def setUp(self):
        self.strategy = FiftyThirtyTwentyStrategy()

    def test_splits_evenly(self):
        self.assertEqual(
            self.strategy.allocate(1000),
            {"Needs": 500, "Wants": 300, "Savings": 200},
        )

    def test_leftover_cents_go_to_savings(self):
        plan = self.strategy.allocate("0.99")
        self.assertEqual(
            plan,
            {
                "Needs": Decimal("0.49"),
                "Wants": Decimal("0.29"),
                "Savings": Decimal("0.21"),
            },
        )
        self.assertEqual(sum(plan.values()), Decimal("0.99"))

    def test_zero_budget(self):
        self.assertEqual(sum(self.strategy.allocate(0).values()), 0)

    def test_rejects_negative_budget(self):
        with self.assertRaises(ValueError):
            self.strategy.allocate(-1)


class TestZeroBased(unittest.TestCase):

    def test_returns_allocations_that_match_the_budget(self):
        strategy = ZeroBasedStrategy({"Rent": "700.50", "Food": "299.50"})
        self.assertEqual(
            strategy.allocate(1000),
            {"Rent": Decimal("700.50"), "Food": Decimal("299.50")},
        )

    def test_rejects_totals_above_or_below_the_budget(self):
        strategy = ZeroBasedStrategy({"Rent": 700})
        for available in ("699.99", "700.01"):
            with self.subTest(available=available):
                with self.assertRaises(ValueError):
                    strategy.allocate(available)

    def test_rejects_negative_allocation(self):
        with self.assertRaises(ValueError):
            ZeroBasedStrategy({"Rent": 110, "Food": -10})

    def test_rejects_negative_budget(self):
        with self.assertRaises(ValueError):
            ZeroBasedStrategy({}).allocate(-1)


class TestBudgetPlanner(unittest.TestCase):

    def test_delegates_to_injected_strategy(self):
        strategy = Mock(spec=BudgetStrategy)
        plan = BudgetPlanner(strategy).plan(100)
        strategy.allocate.assert_called_once_with(100)
        self.assertIs(plan, strategy.allocate.return_value)

    def test_switches_strategy_with_the_same_call(self):
        planner = BudgetPlanner(FiftyThirtyTwentyStrategy())
        self.assertEqual(planner.plan(100)["Needs"], 50)
        planner.set_strategy(ZeroBasedStrategy({"Rent": 100}))
        self.assertEqual(planner.plan(100), {"Rent": 100})


if __name__ == "__main__":
    unittest.main()
