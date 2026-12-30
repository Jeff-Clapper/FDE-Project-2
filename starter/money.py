"""Helpers for exact monetary values held as ``Decimal``."""
from decimal import Decimal, InvalidOperation

CENT = Decimal("0.01")

MoneyInput = Decimal | int | float | str


def parse_money(value: MoneyInput) -> Decimal:
    """Convert ``value`` to a finite Decimal with no fractions of a cent.

    Floats are converted through ``str`` so that ``0.1`` means exactly 0.1.

    Raises:
        TypeError: If ``value`` is not a number or numeric string.
        ValueError: If it is not numeric, not finite, too large to hold
            exactly, or more precise than one cent.
    """
    if isinstance(value, bool) or not isinstance(
        value, (Decimal, int, float, str)
    ):
        raise TypeError(
            f"Amount must be a number, not {type(value).__name__}."
        )
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        raise ValueError("Amount is not a valid number.") from None
    if not amount.is_finite():
        raise ValueError("Amount must be finite.")
    try:
        whole_cents = amount.quantize(CENT)
    except InvalidOperation:
        raise ValueError("Amount is too large.") from None
    if whole_cents != amount:
        raise ValueError("Amount must not contain fractions of a cent.")
    return amount


def parse_non_negative_money(value: MoneyInput) -> Decimal:
    """Like :func:`parse_money`, but also reject negative amounts."""
    amount = parse_money(value)
    if amount < 0:
        raise ValueError("Amount must not be negative.")
    return amount


def format_money(amount: Decimal) -> str:
    """Format an amount for display, for example ``-$1,250.00``."""
    sign = "-" if amount < 0 else ""
    return f"{sign}${abs(amount):,.2f}"
