"""The transaction processing interface and its core implementation."""
from abc import ABC, abstractmethod

from balance.balance import Balance
from commands.command import ApplyTransactionCommand
from commands.command_history import CommandHistory
from transaction.transaction import Transaction


class TransactionProcessor(ABC):
    """Anything that can process a transaction."""

    @abstractmethod
    def process(self, transaction: Transaction) -> None:
        """Process one transaction, raising if it cannot be applied."""


class CommandTransactionProcessor(TransactionProcessor):
    """Apply transactions as commands so that they can be undone."""

    def __init__(self, balance: Balance, history: CommandHistory) -> None:
        self._balance = balance
        self._history = history

    def process(self, transaction: Transaction) -> None:
        self._history.execute(
            ApplyTransactionCommand(self._balance, transaction)
        )
