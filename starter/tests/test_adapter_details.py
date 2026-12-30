import unittest
from decimal import Decimal

from balance.balance import Balance
from transaction.external_income_transaction import ExternalFreelanceIncome
from transaction.transaction_adapter import TransactionAdapter
from transaction.transaction_category import TransactionCategory


def adapt(amount="99.95", invoice_id="INV-1", description="Website"):
    external = ExternalFreelanceIncome(amount, invoice_id, description)
    return TransactionAdapter(external).to_transaction()


class TestAdapterDetails(unittest.TestCase):

    def test_maps_every_field(self):
        transaction = adapt()
        self.assertEqual(transaction.amount, Decimal("99.95"))
        self.assertIs(transaction.category, TransactionCategory.INCOME)
        self.assertEqual(transaction.description, "Website (invoice INV-1)")
        self.assertEqual(transaction.transaction_id, "freelance-INV-1")
        self.assertEqual(
            dict(transaction.metadata),
            {
                "source": "freelance",
                "invoice_id": "INV-1",
                "project": "Website",
            },
        )

    def test_rejects_malformed_fields(self):
        cases = (
            {"amount": -1},
            {"amount": "abc"},
            {"invoice_id": ""},
            {"invoice_id": None},
            {"description": "  "},
        )
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                adapt(**case)

    def test_rejects_external_data_that_is_not_income(self):
        external = ExternalFreelanceIncome(10, "INV-1", "Website")
        external.typ = "expense"
        with self.assertRaises(ValueError):
            TransactionAdapter(external).to_transaction()

    def test_converting_does_not_change_the_balance(self):
        balance = Balance.get_instance()
        balance.reset()
        adapt()
        self.assertEqual(balance.get_balance(), 0)


if __name__ == "__main__":
    unittest.main()
