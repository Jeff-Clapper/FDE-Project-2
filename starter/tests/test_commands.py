import unittest
from unittest.mock import Mock, call

from balance.balance_observer import IBalanceObserver
from commands.command import ApplyTransactionCommand, Command
from commands.command_history import CommandHistory, EmptyHistoryError
from tests.balance_test_case import BalanceTestCase, expense, income
from transaction.transaction import Transaction


class TestTransactionCommands(BalanceTestCase):

    def setUp(self):
        super().setUp()
        self.history = CommandHistory()

    def apply(self, transaction):
        self.history.execute(
            ApplyTransactionCommand(self.balance, transaction)
        )

    def test_undo_and_redo_income_and_expense(self):
        for transaction, expected in ((income(40), 40), (expense(40), -40)):
            with self.subTest(transaction=transaction):
                self.balance.reset()
                self.apply(transaction)
                self.assertEqual(self.balance.get_balance(), expected)
                self.history.undo()
                self.assertEqual(self.balance.get_balance(), 0)
                self.history.redo()
                self.assertEqual(self.balance.get_balance(), expected)

    def test_observers_are_notified_on_undo_and_redo(self):
        observer = Mock(spec=IBalanceObserver)
        self.balance.register_observer(observer)
        self.apply(income(40))
        self.history.undo()
        self.history.redo()
        self.assertEqual(
            observer.update.call_args_list,
            [call(40, income(40)), call(0, expense(40)), call(40, income(40))],
        )

    def test_rejected_transaction_does_not_enter_history(self):
        with self.assertRaises(ValueError):
            self.apply(Transaction(10, "bad"))
        self.assertFalse(self.history.can_undo)
        self.assertEqual(self.balance.get_balance(), 0)

    def test_command_cannot_be_applied_or_undone_twice(self):
        command = ApplyTransactionCommand(self.balance, income(10))
        with self.assertRaises(RuntimeError):
            command.undo()
        command.execute()
        with self.assertRaises(RuntimeError):
            command.execute()
        self.assertEqual(self.balance.get_balance(), 10)
        command.undo()
        with self.assertRaises(RuntimeError):
            command.undo()
        self.assertEqual(self.balance.get_balance(), 0)


class TestCommandHistory(unittest.TestCase):

    def setUp(self):
        self.history = CommandHistory()
        self.calls = Mock()
        self.first = Mock(spec=Command)
        self.second = Mock(spec=Command)
        self.calls.attach_mock(self.first, "first")
        self.calls.attach_mock(self.second, "second")

    def test_undo_is_last_in_first_out_and_redo_reverses_it(self):
        self.history.execute(self.first)
        self.history.execute(self.second)
        self.calls.reset_mock()
        self.history.undo()
        self.history.undo()
        self.history.redo()
        self.history.redo()
        self.assertEqual(
            self.calls.mock_calls,
            [
                call.second.undo(),
                call.first.undo(),
                call.first.execute(),
                call.second.execute(),
            ],
        )

    def test_empty_history_raises(self):
        with self.assertRaises(EmptyHistoryError):
            self.history.undo()
        with self.assertRaises(EmptyHistoryError):
            self.history.redo()

    def test_new_command_clears_redo(self):
        self.history.execute(self.first)
        self.history.undo()
        self.history.execute(self.second)
        self.assertFalse(self.history.can_redo)

    def test_failed_new_command_keeps_redo(self):
        self.history.execute(self.first)
        self.history.undo()
        self.second.execute.side_effect = ValueError
        with self.assertRaises(ValueError):
            self.history.execute(self.second)
        self.assertTrue(self.history.can_redo)
        self.assertFalse(self.history.can_undo)

    def test_failed_undo_and_redo_leave_history_unchanged(self):
        self.history.execute(self.first)
        self.first.undo.side_effect = RuntimeError
        with self.assertRaises(RuntimeError):
            self.history.undo()
        self.assertTrue(self.history.can_undo)
        self.assertFalse(self.history.can_redo)

        self.first.undo.side_effect = None
        self.history.undo()
        self.first.execute.side_effect = RuntimeError
        with self.assertRaises(RuntimeError):
            self.history.redo()
        self.assertTrue(self.history.can_redo)
        self.assertFalse(self.history.can_undo)


if __name__ == "__main__":
    unittest.main()
