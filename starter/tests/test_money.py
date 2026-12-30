import unittest
from decimal import Decimal

from money import format_money, parse_money, parse_non_negative_money


class TestMoney(unittest.TestCase):

    def test_accepts_numbers_and_numeric_strings(self):
        for value in (10, 10.0, "10", Decimal("10.00")):
            with self.subTest(value=value):
                self.assertEqual(parse_money(value), Decimal("10"))

    def test_float_keeps_its_written_value(self):
        self.assertEqual(parse_money(0.1), Decimal("0.1"))

    def test_trailing_zeros_are_not_fractions_of_a_cent(self):
        self.assertEqual(parse_money("10.500"), Decimal("10.50"))

    def test_rejects_invalid_values(self):
        for value in ("10.005", 10.005, "abc", "NaN", "Infinity", "1e40"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_money(value)

    def test_rejects_wrong_types(self):
        for value in (None, True, [1]):
            with self.subTest(value=value), self.assertRaises(TypeError):
                parse_money(value)

    def test_non_negative_accepts_zero_but_not_less(self):
        self.assertEqual(parse_non_negative_money(0), 0)
        with self.assertRaises(ValueError):
            parse_non_negative_money("-0.01")

    def test_format(self):
        self.assertEqual(format_money(Decimal("1250")), "$1,250.00")
        self.assertEqual(format_money(Decimal("-40")), "-$40.00")


if __name__ == "__main__":
    unittest.main()
