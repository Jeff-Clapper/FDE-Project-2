"""The internal transaction model."""
from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from types import MappingProxyType
from uuid import uuid4

from money import parse_money
from transaction.transaction_category import TransactionCategory


@dataclass(frozen=True)
class Transaction:
    """An immutable income or expense with a positive amount.

    Two transactions are equal when their amount and category match. The ID,
    description and metadata describe a transaction but do not affect equality.

    The category is checked when the transaction is applied, not here, so
    that an invalid one is rejected by the processing layer.
    """

    amount: Decimal
    category: TransactionCategory
    description: str = field(default="", compare=False)
    transaction_id: str = field(
        default_factory=lambda: uuid4().hex, compare=False
    )
    metadata: Mapping[str, str] = field(default_factory=dict, compare=False)

    def __post_init__(self) -> None:
        amount = parse_money(self.amount)
        if amount <= 0:
            raise ValueError("Transaction amount must be positive.")
        if not isinstance(self.description, str):
            raise TypeError("Transaction description must be a string.")
        if not isinstance(self.transaction_id, str):
            raise TypeError("Transaction ID must be a string.")
        if not self.transaction_id.strip():
            raise ValueError("Transaction ID must not be blank.")
        # The dataclass is frozen, so normalized values are set this way.
        object.__setattr__(self, "amount", amount)
        object.__setattr__(
            self, "metadata", MappingProxyType(dict(self.metadata))
        )

    @property
    def signed_amount(self) -> Decimal:
        """The effect on a balance: positive income, negative expense."""
        if self.category is TransactionCategory.INCOME:
            return self.amount
        if self.category is TransactionCategory.EXPENSE:
            return -self.amount
        raise ValueError("Transaction category must be INCOME or EXPENSE.")

    def reversal(self) -> "Transaction":
        """Return the transaction that exactly cancels this one."""
        opposite = (
            TransactionCategory.EXPENSE
            if self.signed_amount > 0
            else TransactionCategory.INCOME
        )
        return Transaction(
            self.amount,
            opposite,
            description=f"Undo: {self.description or self.category.value}",
            metadata={"reverses": self.transaction_id},
        )

    def __str__(self) -> str:
        return f"Transaction(${self.amount:f}, category='{self.category}')"
