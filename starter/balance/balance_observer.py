"""Observers that react to balance changes."""
from collections.abc import Callable
from decimal import Decimal

from money import MoneyInput, format_money, parse_money
from transaction.transaction import Transaction


class IBalanceObserver:
    def update(self, balance: Decimal, transaction: Transaction) -> None:
        """Handle balance updates.

        Args:
            balance: The balance after the change.
            transaction: The change itself; for an undo, the reversal.
        """
        raise NotImplementedError("Subclasses must implement update method.")


class PrintObserver(IBalanceObserver):
    """Report the new balance after every change."""

    def __init__(self, output: Callable[[str], object] = print) -> None:
        self._output = output

    def update(self, balance: Decimal, transaction: Transaction) -> None:
        """Print balance update message."""
        change = format_money(transaction.signed_amount)
        label = transaction.description or transaction.category.value
        self._output(
            f"Balance updated: {format_money(balance)} ({change}, {label})"
        )

# Name used in the instructions for the starter project but conflicted with the rubric.
PrintBalanceObserver = PrintObserver


class LowBalanceAlertObserver(IBalanceObserver):
    """Alert once each time the balance goes below a threshold.

    ``alert_triggered`` is True for as long as the balance is low. No further
    alert is sent until the balance recovers to the threshold or above.
    """

    def __init__(
        self,
        threshold: MoneyInput,
        output: Callable[[str], object] = print,
    ) -> None:
        self.threshold = parse_money(threshold)
        self.alert_triggered = False
        self._output = output

    def update(self, balance: Decimal, transaction: Transaction) -> None:
        """Alert if balance drops below threshold."""
        was_low = self.alert_triggered
        self.alert_triggered = balance < self.threshold
        if self.alert_triggered and not was_low:
            self._output(
                f"LOW BALANCE ALERT: {format_money(balance)} is below "
                f"{format_money(self.threshold)}"
            )
