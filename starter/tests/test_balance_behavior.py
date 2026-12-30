import unittest
from decimal import Decimal
from unittest.mock import Mock, call

from balance.balance import Balance
from balance.balance_observer import (
    IBalanceObserver,
    LowBalanceAlertObserver,
    PrintBalanceObserver,
    PrintObserver,
)
from tests.balance_test_case import BalanceTestCase, expense, income
from transaction.transaction import Transaction


class TestBalanceSingleton(BalanceTestCase):

    def test_constructor_returns_the_instance_without_resetting_it(self):
        self.balance.add_income(10)
        self.assertIs(Balance(), self.balance)
        self.assertEqual(Balance().get_balance(), 10)

    def test_decimal_arithmetic_is_exact(self):
        self.balance.add_income(0.1)
        self.balance.add_income(0.2)
        self.assertEqual(self.balance.get_balance(), Decimal("0.3"))

    def test_invalid_amount_leaves_balance_unchanged(self):
        with self.assertRaises(ValueError):
            self.balance.add_income(-5)
        self.assertEqual(self.balance.get_balance(), 0)

    def test_summary(self):
        self.balance.add_expense("12.50")
        self.assertEqual(self.balance.summary(), "Net balance: -$12.50")


class TestObserverRegistration(BalanceTestCase):

    def test_observer_receives_new_balance_and_transaction(self):
        observer = Mock(spec=IBalanceObserver)
        self.balance.register_observer(observer)
        transaction = income(10)
        self.balance.apply_transaction(transaction)
        observer.update.assert_called_once_with(Decimal("10"), transaction)

    def test_add_income_and_add_expense_notify(self):
        observer = Mock(spec=IBalanceObserver)
        self.balance.register_observer(observer)
        self.balance.add_income(10)
        self.balance.add_expense(4)
        self.assertEqual(
            observer.update.call_args_list,
            [call(10, income(10)), call(6, expense(4))],
        )

    def test_duplicate_registration_notifies_once(self):
        observer = Mock(spec=IBalanceObserver)
        self.balance.register_observer(observer)
        self.balance.register_observer(observer)
        self.balance.add_income(10)
        observer.update.assert_called_once()

    def test_unregistered_observer_is_not_notified(self):
        observer = Mock(spec=IBalanceObserver)
        self.balance.register_observer(observer)
        self.balance.unregister_observer(observer)
        self.balance.unregister_observer(observer)
        self.balance.add_income(10)
        observer.update.assert_not_called()

    def test_rejected_transaction_does_not_notify(self):
        observer = Mock(spec=IBalanceObserver)
        self.balance.register_observer(observer)
        with self.assertRaises(ValueError):
            self.balance.apply_transaction(Transaction(10, "bad"))
        observer.update.assert_not_called()
        self.assertEqual(self.balance.get_balance(), 0)

    def test_reset_keeps_observers_and_does_not_notify(self):
        observer = Mock(spec=IBalanceObserver)
        self.balance.register_observer(observer)
        self.balance.reset()
        observer.update.assert_not_called()
        self.balance.add_income(10)
        observer.update.assert_called_once()

    def test_failing_observer_does_not_block_change_or_other_observers(self):
        failing = Mock(spec=IBalanceObserver)
        failing.update.side_effect = RuntimeError("broken")
        healthy = Mock(spec=IBalanceObserver)
        self.balance.register_observer(failing)
        self.balance.register_observer(healthy)
        with self.assertLogs("balance.balance", "ERROR"):
            self.balance.add_income(10)
        self.assertEqual(self.balance.get_balance(), 10)
        healthy.update.assert_called_once()


class TestPrintObserver(BalanceTestCase):

    def test_spec_name_is_an_alias(self):
        self.assertIs(PrintBalanceObserver, PrintObserver)

    def test_outputs_each_updated_balance(self):
        output = Mock()
        self.balance.register_observer(PrintObserver(output))
        self.balance.add_income(100)
        self.balance.add_expense(30)
        self.assertEqual(
            output.call_args_list,
            [
                call("Balance updated: $100.00 ($100.00, Income)"),
                call("Balance updated: $70.00 (-$30.00, Expense)"),
            ],
        )


class TestLowBalanceAlert(BalanceTestCase):

    def setUp(self):
        super().setUp()
        self.output = Mock()
        self.observer = LowBalanceAlertObserver(50, self.output)
        self.balance.register_observer(self.observer)

    def test_threshold_itself_is_not_low(self):
        self.balance.add_income(50)
        self.output.assert_not_called()
        self.balance.add_expense("0.01")
        self.output.assert_called_once_with(
            "LOW BALANCE ALERT: $49.99 is below $50.00"
        )

    def test_alerts_once_while_low_then_rearms_after_recovery(self):
        self.balance.add_income(60)
        self.balance.add_expense(20)
        self.balance.add_expense(20)
        self.output.assert_called_once()
        self.assertTrue(self.observer.alert_triggered)

        self.balance.add_income(100)
        self.assertFalse(self.observer.alert_triggered)
        self.balance.add_expense(100)
        self.assertEqual(self.output.call_count, 2)


if __name__ == "__main__":
    unittest.main()
