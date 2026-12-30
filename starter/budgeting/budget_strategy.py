"""Interchangeable ways to divide an available budget."""
from abc import ABC, abstractmethod
from collections.abc import Mapping
from decimal import ROUND_DOWN, Decimal

from money import (
    CENT,
    MoneyInput,
    format_money,
    parse_non_negative_money,
)


class BudgetStrategy(ABC):
    """A budgeting method."""

    @abstractmethod
    def allocate(self, available: MoneyInput) -> dict[str, Decimal]:
        """Divide ``available`` into named amounts that add up to it."""


class FiftyThirtyTwentyStrategy(BudgetStrategy):
    """50% needs, 30% wants, 20% savings.

    Needs and wants are rounded down to the cent. Savings receives the rest,
    so leftover cents go to savings and the total is always exact.
    """

    NEEDS_SHARE = Decimal("0.50")
    WANTS_SHARE = Decimal("0.30")

    def allocate(self, available: MoneyInput) -> dict[str, Decimal]:
        total = parse_non_negative_money(available)
        needs = (total * self.NEEDS_SHARE).quantize(CENT, ROUND_DOWN)
        wants = (total * self.WANTS_SHARE).quantize(CENT, ROUND_DOWN)
        return {
            "Needs": needs,
            "Wants": wants,
            "Savings": total - needs - wants,
        }


class ZeroBasedStrategy(BudgetStrategy):
    """Assign every cent using amounts chosen by the user."""

    def __init__(self, allocations: Mapping[str, MoneyInput]) -> None:
        self._allocations = {
            name: parse_non_negative_money(amount)
            for name, amount in allocations.items()
        }

    def allocate(self, available: MoneyInput) -> dict[str, Decimal]:
        """Return the chosen amounts.

        Raises:
            ValueError: If they do not add up to exactly ``available``.
        """
        total = parse_non_negative_money(available)
        assigned = sum(self._allocations.values(), Decimal("0"))
        if assigned != total:
            raise ValueError(
                f"Allocations total {format_money(assigned)}, but the "
                f"available budget is {format_money(total)}."
            )
        return dict(self._allocations)
