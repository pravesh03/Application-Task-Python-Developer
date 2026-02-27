import logging
from typing import Any, Dict

from .client import BinanceFuturesClient, BinanceClientError, BinanceAPIError
from .validators import OrderInput


logger = logging.getLogger("trading_bot.orders")


class OrderPlacementError(Exception):
    """High-level order placement error exposed to CLI."""


def place_order(
    client: BinanceFuturesClient,
    order_input: OrderInput,
) -> Dict[str, Any]:
    """
    Place an order using the BinanceFuturesClient and return API response.
    """
    try:
        # Internal mapping: STOP_LIMIT (app-level) -> STOP (Binance API type).
        binance_type = "STOP" if order_input.order_type == "STOP_LIMIT" else order_input.order_type

        response = client.place_order(
            symbol=order_input.symbol,
            side=order_input.side,
            order_type=binance_type,
            quantity=order_input.quantity,
            price=order_input.price,
            time_in_force="GTC" if order_input.order_type in {"LIMIT", "STOP_LIMIT"} else None,
            stop_price=order_input.stop_price,
        )
        return response
    except (BinanceClientError, BinanceAPIError) as exc:
        logger.exception("Failed to place order: %s", exc)
        raise OrderPlacementError(str(exc)) from exc

