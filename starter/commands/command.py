"""Reversible operations on the balance."""
from abc import ABC, abstractmethod

from balance.balance import Balance
from transaction.transaction import Transaction


class Command(ABC):
    """An operation that can be executed and undone."""

    @abstractmethod
    def execute(self) -> None:
        """Perform the operation."""

    @abstractmethod
    def undo(self) -> None:
        """Reverse the operation."""


class ApplyTransactionCommand(Command):
    """Apply one transaction to a balance, at most once at a time."""

    def __init__(self, balance: Balance, transaction: Transaction) -> None:
        self._balance = balance
        self._transaction = transaction
        self._applied = False

    def execute(self) -> None:
        """Apply the transaction.

        Raises:
            RuntimeError: If it is already applied.
        """
        if self._applied:
            raise RuntimeError("Transaction is already applied.")
        self._balance.apply_transaction(self._transaction)
        self._applied = True

    def undo(self) -> None:
        """Apply the opposite transaction, which also notifies observers.

        Raises:
            RuntimeError: If the transaction is not currently applied.
        """
        if not self._applied:
            raise RuntimeError("Transaction is not applied.")
        self._balance.apply_transaction(self._transaction.reversal())
        self._applied = False
