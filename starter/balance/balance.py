"""The application's single running balance."""
import logging
from decimal import Decimal

from balance.balance_observer import IBalanceObserver
from money import MoneyInput, format_money
from transaction.transaction import Transaction
from transaction.transaction_category import TransactionCategory

logger = logging.getLogger(__name__)


class Balance:
    """Singleton to track the balance.

    ``Balance()`` and ``Balance.get_instance()`` return the same object. State
    is created once, in ``__new__``, so later calls never reinitialize it.
    """

    _instance: "Balance | None" = None

    _amount: Decimal
    _observers: list[IBalanceObserver]

    def __new__(cls) -> "Balance":
        if cls._instance is None:
            instance = super().__new__(cls)
            instance._amount = Decimal("0")
            instance._observers = []
            cls._instance = instance
        return cls._instance

    @classmethod
    def get_instance(cls) -> "Balance":
        """Return the one shared balance."""
        return cls()

    def reset(self) -> None:
        """Reset the net balance to zero.

        This is an administrative operation, not a transaction: observers stay
        registered and are not notified.
        """
        self._amount = Decimal("0")

    def register_observer(self, observer: IBalanceObserver) -> None:
        """Notify ``observer`` of future changes; repeats are ignored."""
        if observer not in self._observers:
            self._observers.append(observer)

    def unregister_observer(self, observer: IBalanceObserver) -> None:
        """Stop notifying ``observer``; unknown observers are ignored."""
        if observer in self._observers:
            self._observers.remove(observer)

    def clear_observers(self) -> None:
        """Remove every observer, mainly to isolate tests."""
        self._observers.clear()

    def add_income(self, amount: MoneyInput) -> None:
        """Add income to the balance."""
        self.apply_transaction(Transaction(amount, TransactionCategory.INCOME))

    def add_expense(self, amount: MoneyInput) -> None:
        """Subtract expense from the balance."""
        self.apply_transaction(
            Transaction(amount, TransactionCategory.EXPENSE)
        )

    def apply_transaction(self, transaction: Transaction) -> None:
        """
        Apply a Transaction object to update the balance.

        Every balance change goes through here, so observers never miss one.

        Args:
            transaction (Transaction): The transaction to apply.

        Raises:
            ValueError: If the category is invalid; the balance is unchanged.
        """
        self._amount += transaction.signed_amount
        self._notify_observers(transaction)

    def get_balance(self) -> Decimal:
        """Get the current net balance."""
        return self._amount

    def summary(self) -> str:
        """Return a summary string of the net balance."""
        return f"Net balance: {format_money(self._amount)}"

    def _notify_observers(self, transaction: Transaction) -> None:
        """Tell each observer about a change that has already happened.

        A failing observer is logged and skipped. Letting it raise would make
        a completed change look failed and leave it out of the undo history.
        """
        for observer in tuple(self._observers):
            try:
                observer.update(self._amount, transaction)
            except Exception:
                logger.exception(
                    "Balance observer %s failed", type(observer).__name__
                )
