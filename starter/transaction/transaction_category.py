"""Categories that decide whether a transaction adds or removes money."""
from enum import Enum


class TransactionCategory(Enum):
    INCOME = "Income"
    EXPENSE = "Expense"


# Name used in the instructions for the starter project but conflicted with the rubric.
TransactionType = TransactionCategory
