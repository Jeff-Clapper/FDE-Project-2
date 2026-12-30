import logging
import unittest
from unittest.mock import Mock

from commands.command_history import CommandHistory
from processing.processor import (
    CommandTransactionProcessor,
    TransactionProcessor,
)
from processing.processor_decorators import (
    LoggingDecorator,
    ValidationDecorator,
)
from tests.balance_test_case import BalanceTestCase, income
from transaction.transaction import Transaction
from transaction.transaction_category import TransactionCategory


class TestValidationDecorator(unittest.TestCase):

    def setUp(self):
        self.wrapped = Mock(spec=TransactionProcessor)
        self.processor = ValidationDecorator(self.wrapped)

    def test_passes_valid_transaction_through_once(self):
        transaction = income(10)
        self.processor.process(transaction)
        self.wrapped.process.assert_called_once_with(transaction)

    def test_invalid_input_never_reaches_wrapped_processor(self):
        with self.assertRaises(TypeError):
            self.processor.process("not a transaction")
        with self.assertRaises(ValueError):
            self.processor.process(Transaction(10, "bad"))
        self.wrapped.process.assert_not_called()


class TestLoggingDecorator(unittest.TestCase):

    def setUp(self):
        self.wrapped = Mock(spec=TransactionProcessor)
        self.logger = logging.getLogger("tests.processing")
        self.processor = LoggingDecorator(self.wrapped, self.logger)
        self.transaction = Transaction(
            987, TransactionCategory.INCOME, "Private", "id-1"
        )

    def test_logs_success_once_without_financial_details(self):
        with self.assertLogs(self.logger, "INFO") as logs:
            self.processor.process(self.transaction)
        self.assertEqual(
            logs.output,
            ["INFO:tests.processing:Transaction id-1 processed"],
        )
        self.wrapped.process.assert_called_once_with(self.transaction)

    def test_logs_failure_once_and_reraises_the_same_error(self):
        error = ValueError("Private 987")
        self.wrapped.process.side_effect = error
        with self.assertLogs(self.logger, "INFO") as logs:
            with self.assertRaises(ValueError) as raised:
                self.processor.process(self.transaction)
        self.assertIs(raised.exception, error)
        self.assertEqual(
            logs.output,
            ["WARNING:tests.processing:Transaction id-1 failed: ValueError"],
        )


class TestDecoratedProcessor(BalanceTestCase):

    def setUp(self):
        super().setUp()
        self.history = CommandHistory()
        self.logger = logging.getLogger("tests.processing")
        core = CommandTransactionProcessor(self.balance, self.history)
        self.processor = LoggingDecorator(
            ValidationDecorator(core), self.logger
        )

    def test_applies_and_logs_exactly_once(self):
        with self.assertLogs(self.logger, "INFO") as logs:
            self.processor.process(income(10))
        self.assertEqual(self.balance.get_balance(), 10)
        self.assertEqual(len(logs.records), 1)
        self.history.undo()
        self.assertFalse(self.history.can_undo)

    def test_outer_logging_sees_inner_validation_failure(self):
        with self.assertLogs(self.logger, "INFO") as logs:
            with self.assertRaises(ValueError):
                self.processor.process(Transaction(10, "bad"))
        self.assertEqual(len(logs.records), 1)
        self.assertEqual(self.balance.get_balance(), 0)
        self.assertFalse(self.history.can_undo)

    def test_logging_placed_inside_misses_validation_failure(self):
        core = Mock(spec=TransactionProcessor)
        processor = ValidationDecorator(LoggingDecorator(core, self.logger))
        with self.assertNoLogs(self.logger, "INFO"):
            with self.assertRaises(ValueError):
                processor.process(Transaction(10, "bad"))


if __name__ == "__main__":
    unittest.main()
