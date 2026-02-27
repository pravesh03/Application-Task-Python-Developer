import argparse
import logging
import os
from typing import Any, Dict

from dotenv import load_dotenv

from bot.client import (
    BinanceCredentials,
    BinanceFuturesClient,
    BINANCE_FUTURES_TESTNET_BASE_URL,
)
from bot.logging_config import configure_logging
from bot.orders import OrderPlacementError, place_order
from bot.validators import ValidationError, validate_order_input


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Simple Binance Futures Testnet trading bot (USDT-M).",
    )
    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair symbol, e.g. BTCUSDT.",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL.",
    )
    parser.add_argument(
        "--order-type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
        help="Order type: MARKET, LIMIT, or STOP_LIMIT (stop-limit).",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        help="Order quantity.",
    )
    parser.add_argument(
        "--price",
        type=float,
        help="Order price (required for LIMIT and STOP_LIMIT orders).",
    )
    parser.add_argument(
        "--stop-price",
        type=float,
        help="Stop trigger price (required for STOP_LIMIT orders).",
    )
    parser.add_argument(
        "--api-key",
        help="Binance API key (falls back to BINANCE_API_KEY env var).",
    )
    parser.add_argument(
        "--api-secret",
        help="Binance API secret (falls back to BINANCE_API_SECRET env var).",
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help=(
            "Override Binance Futures Testnet base URL. "
            "Defaults to https://testnet.binancefuture.com."
        ),
    )
    return parser.parse_args()


def load_credentials(args: argparse.Namespace) -> BinanceCredentials:
    # Load from .env if present
    load_dotenv()

    api_key = args.api_key or os.getenv("BINANCE_API_KEY")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        raise SystemExit(
            "API credentials are required. Provide via --api-key/--api-secret "
            "or BINANCE_API_KEY / BINANCE_API_SECRET environment variables."
        )

    return BinanceCredentials(api_key=api_key, api_secret=api_secret)


def summarize_order_request(args: argparse.Namespace) -> str:
    return (
        f"Order request -> symbol={args.symbol.upper()} "
        f"side={args.side.upper()} type={args.order_type.upper()} "
        f"quantity={args.quantity} price={args.price} stop_price={getattr(args, 'stop_price', None)}"
    )


def print_order_response(response: Dict[str, Any]) -> None:
    order_id = response.get("orderId")
    status = response.get("status")
    executed_qty = response.get("executedQty")
    avg_price = response.get("avgPrice") or response.get("price")

    print("\nOrder response:")
    print(f"  orderId     : {order_id}")
    print(f"  status      : {status}")
    print(f"  executedQty : {executed_qty}")
    print(f"  avgPrice    : {avg_price}")


def main() -> None:
    logger = configure_logging(logging.INFO)
    args = parse_args()

    logger.info("Starting order placement.")
    logger.info(summarize_order_request(args))

    try:
        order_input = validate_order_input(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"Invalid input: {exc}")
        raise SystemExit(1)

    try:
        creds = load_credentials(args)
    except SystemExit as exc:
        logger.error("Credential error: %s", exc)
        raise

    client = BinanceFuturesClient(
        credentials=creds,
        base_url=args.base_url or BINANCE_FUTURES_TESTNET_BASE_URL,
    )

    try:
        response = place_order(client, order_input)
    except OrderPlacementError as exc:
        logger.error("Order placement failed: %s", exc)
        print(f"Order placement failed: {exc}")
        raise SystemExit(1)

    print("\nOrder placed successfully.")
    print_order_response(response)


if __name__ == "__main__":
    main()

