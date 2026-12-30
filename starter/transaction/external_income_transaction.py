"""Income data in the shape a third-party freelance platform supplies it."""
from money import MoneyInput


class ExternalFreelanceIncome:
    """
    Represents income from a third-party freelance platform.
    """

    def __init__(
        self, amount: MoneyInput, invoice_id: str, description: str
    ) -> None:
        self.amount = amount
        self.invoice_id = invoice_id
        self.description = description
        self.typ = "income"  # fixed, since it's always income
