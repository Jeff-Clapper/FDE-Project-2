"""Decorators that add behavior around any transaction processor."""
import logging

from processing.processor import TransactionProcessor
from transaction.transaction import Transaction
from transaction.transaction_category import TransactionCategory


class TransactionProcessorDecorator(TransactionProcessor):
    """Base decorator: is a processor, and wraps another one."""

    def __init__(self, wrapped: TransactionProcessor) -> None:
        self._wrapped = wrapped

    def process(self, transaction: Transaction) -> None:
        self._wrapped.process(transaction)


class ValidationDecorator(TransactionProcessorDecorator):
    """Stop invalid transactions before they reach the wrapped processor.

    Amounts need no check here: ``Transaction`` cannot hold an invalid one.
    """

    def process(self, transaction: Transaction) -> None:
        if not isinstance(transaction, Transaction):
            raise TypeError("Only Transaction objects can be processed.")
        if not isinstance(transaction.category, TransactionCategory):
            raise ValueError(
                "Transaction category must be INCOME or EXPENSE."
            )
        super().process(transaction)


class LoggingDecorator(TransactionProcessorDecorator):
    """Log the outcome of each attempt once, then re-raise any failure.

    Only the ID, and on failure the exception type, are logged. Amounts and
    descriptions are left out because they are personal financial data.
    """

    def __init__(
        self, wrapped: TransactionProcessor, logger: logging.Logger
    ) -> None:
        super().__init__(wrapped)
        self._logger = logger

    def process(self, transaction: Transaction) -> None:
        transaction_id = getattr(transaction, "transaction_id", "unknown")
        try:
            super().process(transaction)
        except Exception as error:
            self._logger.warning(
                "Transaction %s failed: %s",
                transaction_id,
                type(error).__name__,
            )
            raise
        self._logger.info("Transaction %s processed", transaction_id)
