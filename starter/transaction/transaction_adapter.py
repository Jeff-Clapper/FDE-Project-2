"""Adapter from external freelance income to the internal model."""
from transaction.external_income_transaction import ExternalFreelanceIncome
from transaction.transaction import Transaction
from transaction.transaction_category import TransactionCategory


class TransactionAdapter:
    """Present an external freelance payment as a ``Transaction``."""

    def __init__(self, external_transaction: ExternalFreelanceIncome) -> None:
        self.external_transaction = external_transaction

    def to_transaction(self) -> Transaction:
        """Convert an external transaction to a standard Transaction.

        This only converts; applying the result is the caller's decision.

        Raises:
            TypeError: If the external amount is not a number.
            ValueError: If any external field is missing or invalid.
        """
        external = self.external_transaction
        if external.typ != "income":
            raise ValueError("External transaction must be income.")
        invoice_id = self._required_text(external.invoice_id, "invoice ID")
        project = self._required_text(external.description, "description")
        return Transaction(
            external.amount,
            TransactionCategory.INCOME,
            description=f"{project} (invoice {invoice_id})",
            transaction_id=f"freelance-{invoice_id}",
            metadata={
                "source": "freelance",
                "invoice_id": invoice_id,
                "project": project,
            },
        )

    @staticmethod
    def _required_text(value: object, name: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"External {name} must be non-blank text.")
        return value.strip()
