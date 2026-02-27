from dataclasses import dataclass
from typing import Optional


class ValidationError(Exception):
    """Raised when user input is invalid."""


ALLOWED_SIDES = {"BUY", "SELL"}
ALLOWED_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


@dataclass
class OrderInput:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None


def _ensure_positive(value: float, name: str) -> None:
    if value <= 0:
        raise ValidationError(f"{name} must be positive, got {value}.")


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
    stop_price: Optional[float],
) -> OrderInput:
    """
    Validate and normalize user input for an order.
    """
    cleaned_symbol = symbol.strip().upper()
    if not cleaned_symbol.isalnum():
        raise ValidationError("Symbol must be alphanumeric (e.g., BTCUSDT).")

    cleaned_side = side.strip().upper()
    if cleaned_side not in ALLOWED_SIDES:
        raise ValidationError(f"Side must be one of {sorted(ALLOWED_SIDES)}, got '{side}'.")

    cleaned_order_type = order_type.strip().upper()
    if cleaned_order_type not in ALLOWED_ORDER_TYPES:
        raise ValidationError(
            f"Order type must be one of {sorted(ALLOWED_ORDER_TYPES)}, got '{order_type}'."
        )

    _ensure_positive(quantity, "Quantity")

    cleaned_price: Optional[float] = None
    cleaned_stop_price: Optional[float] = None
    if cleaned_order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        _ensure_positive(price, "Price")
        cleaned_price = price
    elif cleaned_order_type == "STOP_LIMIT":
        if price is None or stop_price is None:
            raise ValidationError("Both price and stop_price are required for STOP_LIMIT orders.")
        _ensure_positive(price, "Price")
        _ensure_positive(stop_price, "Stop price")
        cleaned_price = price
        cleaned_stop_price = stop_price

    return OrderInput(
        symbol=cleaned_symbol,
        side=cleaned_side,
        order_type=cleaned_order_type,
        quantity=quantity,
        price=cleaned_price,
        stop_price=cleaned_stop_price,
    )

