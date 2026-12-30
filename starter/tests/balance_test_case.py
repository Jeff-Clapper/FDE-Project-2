"""Shared base class that isolates tests from the Singleton's state."""
import unittest

from balance.balance import Balance
from transaction.transaction import Transaction
from transaction.transaction_category import TransactionCategory


def income(amount):
    return Transaction(amount, TransactionCategory.INCOME)


def expense(amount):
    return Transaction(amount, TransactionCategory.EXPENSE)


class BalanceTestCase(unittest.TestCase):

    def setUp(self):
        self.balance = Balance.get_instance()
        self._clean()
        self.addCleanup(self._clean)

    def _clean(self):
        self.balance.reset()
        self.balance.clear_observers()
