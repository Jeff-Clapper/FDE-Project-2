"""The budget planner, which delegates to an injected strategy."""
from decimal import Decimal

from budgeting.budget_strategy import BudgetStrategy
from money import MoneyInput


class BudgetPlanner:
    """Plan budgets with a strategy that can be swapped at runtime.

    Planning only calculates; it never reads or changes the balance.
    """

    def __init__(self, strategy: BudgetStrategy) -> None:
        self._strategy = strategy

    def set_strategy(self, strategy: BudgetStrategy) -> None:
        """Use a different strategy for later plans."""
        self._strategy = strategy

    def plan(self, available: MoneyInput) -> dict[str, Decimal]:
        """Divide ``available`` using the current strategy."""
        return self._strategy.allocate(available)
