import unittest
from dataclasses import FrozenInstanceError
from decimal import Decimal

from transaction.transaction import Transaction
from transaction.transaction_category import (
    TransactionCategory,
    TransactionType,
)


class TestTransactionModel(unittest.TestCase):

    def test_spec_name_is_an_alias(self):
        self.assertIs(TransactionType, TransactionCategory)

    def test_amount_is_stored_as_decimal(self):
        transaction = Transaction(0.1, TransactionCategory.INCOME)
        self.assertIsInstance(transaction.amount, Decimal)
        self.assertEqual(transaction.amount, Decimal("0.1"))

    def test_sign_comes_from_category(self):
        income = Transaction(10, TransactionCategory.INCOME)
        expense = Transaction(10, TransactionCategory.EXPENSE)
        self.assertEqual(income.signed_amount, 10)
        self.assertEqual(expense.signed_amount, -10)

    def test_rejects_invalid_amounts(self):
        for amount in (0, -5, "NaN", "10.005"):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                Transaction(amount, TransactionCategory.INCOME)
        with self.assertRaises(TypeError):
            Transaction(None, TransactionCategory.INCOME)

    def test_rejects_invalid_id_and_description(self):
        with self.assertRaises(ValueError):
            Transaction(1, TransactionCategory.INCOME, transaction_id=" ")
        with self.assertRaises(TypeError):
            Transaction(1, TransactionCategory.INCOME, transaction_id=7)
        with self.assertRaises(TypeError):
            Transaction(1, TransactionCategory.INCOME, description=None)

    def test_generated_ids_are_unique_but_do_not_affect_equality(self):
        first = Transaction(10, TransactionCategory.INCOME, "A")
        second = Transaction(10, TransactionCategory.INCOME, "B")
        self.assertNotEqual(first.transaction_id, second.transaction_id)
        self.assertEqual(first, second)

    def test_is_immutable(self):
        source = {"key": "value"}
        transaction = Transaction(
            10, TransactionCategory.INCOME, metadata=source
        )
        source["key"] = "changed"
        self.assertEqual(transaction.metadata["key"], "value")
        with self.assertRaises(FrozenInstanceError):
            transaction.amount = Decimal("20")
        with self.assertRaises(TypeError):
            transaction.metadata["key"] = "changed"

    def test_reversal_cancels_the_original(self):
        for category in TransactionCategory:
            with self.subTest(category=category):
                original = Transaction(10, category)
                reversal = original.reversal()
                self.assertEqual(
                    original.signed_amount + reversal.signed_amount, 0
                )
                self.assertEqual(
                    reversal.metadata["reverses"], original.transaction_id
                )


if __name__ == "__main__":
    unittest.main()
