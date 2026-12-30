"""This module serves as the entry point for the program."""
import logging
import sys
from decimal import Decimal

from balance.balance import Balance
from balance.balance_observer import LowBalanceAlertObserver
from balance.balance_observer import PrintObserver
from budgeting.budget_planner import BudgetPlanner
from budgeting.budget_strategy import FiftyThirtyTwentyStrategy
from budgeting.budget_strategy import ZeroBasedStrategy
from commands.command_history import CommandHistory
from money import format_money
from processing.processor import CommandTransactionProcessor
from processing.processor import TransactionProcessor
from processing.processor_decorators import LoggingDecorator
from processing.processor_decorators import ValidationDecorator
from transaction.transaction import Transaction
from transaction.transaction_category import TransactionCategory
from transaction.transaction_adapter import TransactionAdapter
from transaction.external_income_transaction import ExternalFreelanceIncome

LOW_BALANCE_THRESHOLD = 75


def build_logger() -> logging.Logger:
    """Return a logger that writes to the console alongside the demo output."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
    logger = logging.getLogger("personal_finance_manager")
    logger.handlers = [handler]
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger


def build_processor(
    balance: Balance, history: CommandHistory, logger: logging.Logger
) -> TransactionProcessor:
    """Wrap the core processor: logging outside, validation inside."""
    core = CommandTransactionProcessor(balance, history)
    return LoggingDecorator(ValidationDecorator(core), logger)


def print_plan(title: str, plan: dict[str, Decimal]) -> None:
    """Print one budget plan."""
    print(title)
    for name, amount in plan.items():
        print(f"  {name}: {format_money(amount)}")


def main() -> None:
    print("Adding transactions...")

    balance = Balance.get_instance()
    balance.register_observer(PrintObserver())
    balance.register_observer(LowBalanceAlertObserver(LOW_BALANCE_THRESHOLD))

    history = CommandHistory()
    processor = build_processor(balance, history, build_logger())

    # Create standard transactions
    transactions = [
        Transaction(100, TransactionCategory.INCOME, "Gift", "demo-1"),
        Transaction(50, TransactionCategory.EXPENSE, "Groceries", "demo-2"),
        Transaction(200, TransactionCategory.INCOME, "Refund", "demo-3"),
        Transaction(75, TransactionCategory.EXPENSE, "Utilities", "demo-4"),
    ]

    # Create an external income transaction (via Adapter pattern)
    freelance_income = ExternalFreelanceIncome(
        1200, "INV-98765", "Mobile App Project"
    )
    adapter = TransactionAdapter(freelance_income)
    adapted_transaction = adapter.to_transaction()

    all_transactions = transactions + [adapted_transaction]

    for transaction in all_transactions:
        processor.process(transaction)

    print("\nRejecting an invalid transaction...")
    try:
        processor.process(Transaction(25, "Unknown", transaction_id="demo-5"))
    except ValueError as error:
        print(f"Rejected: {error}")
    print(balance.summary())

    print("\nUndoing the last transaction...")
    history.undo()
    print("Redoing it...")
    history.redo()

    print("\nPlanning a budget...")
    available = balance.get_balance()
    planner = BudgetPlanner(FiftyThirtyTwentyStrategy())
    print_plan("50/30/20 budget:", planner.plan(available))
    planner.set_strategy(
        ZeroBasedStrategy({"Rent": 800, "Food": 300, "Savings": 275})
    )
    print_plan("Zero-based budget:", planner.plan(available))

    print(f"\n{balance.summary()}")


if __name__ == "__main__":
    main()
