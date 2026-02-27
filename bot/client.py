import hashlib
import hmac
import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests
from requests import Response


logger = logging.getLogger("trading_bot.client")


# Default to the URL requested in the task description; callers
# can override this via the CLI's --base-url option when using
# Binance's USDT-M demo endpoint (https://demo-fapi.binance.com).
BINANCE_FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Client-side error (validation, configuration, etc.)."""


class BinanceAPIError(Exception):
    """Error returned by Binance API."""


@dataclass
class BinanceCredentials:
    api_key: str
    api_secret: str


class BinanceFuturesClient:
    """
    Minimal Binance USDT-M Futures Testnet REST client.

    Uses signed HTTP requests against the /fapi endpoints on the given base URL.
    """

    def __init__(
        self,
        credentials: BinanceCredentials,
        base_url: str = BINANCE_FUTURES_TESTNET_BASE_URL,
        recv_window: int = 5_000,
        timeout: float = 10.0,
    ) -> None:
        if not credentials.api_key or not credentials.api_secret:
            raise BinanceClientError("API key and secret must be provided.")

        self._creds = credentials
        self._base_url = base_url.rstrip("/")
        self._recv_window = recv_window
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({"X-MBX-APIKEY": self._creds.api_key})

    def _sign_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        params = dict(params)
        params.setdefault("timestamp", int(time.time() * 1000))
        params.setdefault("recvWindow", self._recv_window)

        # Build query string exactly as sent over the wire
        query = urlencode(params, doseq=True)
        signature = hmac.new(
            self._creds.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _post(
        self,
        path: str,
        params: Dict[str, Any],
        signed: bool = True,
    ) -> Dict[str, Any]:
        url = f"{self._base_url}{path}"
        final_params = self._sign_params(params) if signed else params

        logger.info("POST %s params=%s", url, {k: v for k, v in final_params.items() if k != "signature"})

        try:
            resp: Response = self._session.post(url, params=final_params, timeout=self._timeout)
        except requests.RequestException as exc:
            logger.exception("Network error during POST %s", url)
            raise BinanceClientError(f"Network error while calling {url}: {exc}") from exc

        logger.info("Response %s status=%s body=%s", url, resp.status_code, resp.text)

        if not resp.ok:
            try:
                data = resp.json()
            except ValueError:
                data = {"msg": resp.text}
            raise BinanceAPIError(f"Binance API error {resp.status_code}: {data}")

        try:
            return resp.json()
        except ValueError as exc:
            logger.exception("Failed to decode JSON response from %s", url)
            raise BinanceClientError(f"Failed to parse JSON response from {url}") from exc

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: Optional[str] = None,
        stop_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Place an order on Binance USDT-M Futures Testnet.

        For LIMIT orders, price and time_in_force (e.g. 'GTC') must be provided.
        """
        path = "/fapi/v1/order"

        params: Dict[str, Any] = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity,
        }

        if order_type.upper() == "LIMIT":
            if price is None or time_in_force is None:
                raise BinanceClientError("LIMIT orders require price and time_in_force.")
            params["price"] = price
            params["timeInForce"] = time_in_force

        if stop_price is not None:
            params["stopPrice"] = stop_price

        return self._post(path, params, signed=True)

