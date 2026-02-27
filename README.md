## Simplified Binance Futures Testnet Trading Bot

This project is a small Python application that places BUY/SELL MARKET and LIMIT orders
on the **Binance Futures Testnet (USDT-M)** using the REST API.

The focus is on clean structure, validation, logging, and error handling.

### Features

- **Order types**: MARKET, LIMIT, and STOP_LIMIT (bonus)
- **Sides**: BUY and SELL
- **CLI input** (via `argparse`):
  - `--symbol` (e.g. `BTCUSDT`)
  - `--side` (`BUY` / `SELL`)
  - `--order-type` (`MARKET` / `LIMIT` / `STOP_LIMIT`)
  - `--quantity`
  - `--price` (required for LIMIT)
- **Logging**:
  - Requests, responses, and errors logged to `logs/trading_bot.log`
  - Console output plus rotating file handler
- **Validation**:
  - Basic checks for symbol, side, type, quantity, and price

### Project Structure

- `bot/`
  - `client.py` – minimal Binance Futures Testnet REST client (signed requests)
  - `orders.py` – high-level order placement logic
  - `validators.py` – user input validation and normalization
  - `logging_config.py` – logging configuration (file + console)
- `cli.py` – CLI entry point
- `requirements.txt` – Python dependencies
- `logs/` – directory where log files are written (created automatically)

### Prerequisites

- Python **3.9+** recommended
- A Binance **Futures Testnet** account with **API key and secret**:
  - Make sure Futures Testnet is enabled for your account.
  - Generate an API key and secret for the testnet.

### Installation

```bash
cd oa_task  # or the project root directory
python -m venv .venv
source .venv/bin/activate  # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Configuration (API Credentials)

You can pass credentials via CLI flags or environment variables.

**Option 1 – Environment variables (recommended)**

Set:

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

Or create a `.env` file in the project root:

```bash
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

**Option 2 – CLI flags**

Use `--api-key` and `--api-secret` when running the CLI.

### How to Run – Examples

Make sure your virtual environment is activated and dependencies are installed.

**1. MARKET BUY order (default testnet base URL)**

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --order-type MARKET \
  --quantity 0.001
```

**2. MARKET SELL order**

```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --order-type MARKET \
  --quantity 0.001
```

**3. LIMIT BUY order**

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --order-type LIMIT \
  --quantity 0.001 \
  --price 50000
```

**4. LIMIT SELL order**

```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --order-type LIMIT \
  --quantity 0.001 \
  --price 60000
```

If you are using Binance's **USDT-M demo endpoint** (`https://demo-fapi.binance.com`),
override the base URL via the CLI:

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --order-type MARKET \
  --quantity 0.002 \
  --base-url https://demo-fapi.binance.com
```

### Logs

- All API requests, responses, and error messages are logged to:
  - `logs/trading_bot.log`
- The log directory is created automatically on first run.
- For the application task submission, run at least:
  - one **MARKET** order
  - one **LIMIT** order
  and include the resulting log file(s) in your submission.

### Assumptions

- The Binance Futures Testnet base URL is
  `https://testnet.binancefuture.com` and USDT-M Futures endpoints are accessed
  under `/fapi` (e.g. `/fapi/v1/order`).
- Symbol formatting follows Binance convention (e.g., `BTCUSDT`).
- Only basic input validation is implemented; production systems should add
  more thorough checks (e.g. quantity/price step sizes, leverage, margin mode).

### Notes

- Network errors, HTTP errors, and Binance API errors are all surfaced
  with clear messages in both the console and the log file.
- The structure is intentionally simple and easy to extend with additional
  order types or richer CLI UX.

