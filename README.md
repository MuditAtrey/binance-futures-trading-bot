# Binance Futures Trading Bot (USDT-M) - Testnet

A modular and highly robust Python application designed to place orders on the **Binance Futures Testnet (USDT-M)**. It features direct HTTP REST communications (without heavy dependencies), clock skew/offset synchronization, automated signature calculations, validation layers, structured logging, and an interactive CLI UX.

---

## Key Features

1. **Direct REST Implementation**: Connects directly to the Binance Futures Testnet via standard `requests` and handles HMAC-SHA256 request signature compilation.
2. **Clock Offset Synchronization**: Automatically queries Binance server time (`/fapi/v1/time`) on startup and calculates the clock skew offset, preventing timestamp out-of-bounds rejection errors.
3. **Core Orders**: Supports `MARKET` and `LIMIT` (Good 'Til Cancelled) order placement on both `BUY` and `SELL` sides.
4. **Bonus Features**:
   - **Stop-Market Orders**: Supports a third trigger-based order type (`STOP_MARKET`).
   - **Interactive CLI UX**: If run without arguments, it launches a guided prompt loop that collects and validates parameters in real-time.
5. **Robust Error Handling**: Gracefully handles network timeouts, invalid credentials (401), invalid quantity precisions, and boundary validation warnings.
6. **Detailed Structured Logging**: Logs all outgoing requests, payloads, signatures, HTTP response codes, and return JSON content into `trading_bot.log`.

---

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py          # REST API request wrapper and HMAC-SHA256 signature calculations
    orders.py          # Orders placement wrappers (Market, Limit, Stop-Market)
    validators.py      # Argument input validations (types, values, bounds)
    logging_config.py  # Structured file + stdout logging config
  cli.py               # CLI parser and interactive prompts fallback
.env                   # User API credentials
.env.example           # Credentials template
.gitignore
README.md
requirements.txt
sample_trading_bot.log # Execution logs from a MARKET and LIMIT order (Deliverable)
```

---

## Local Setup

### 1. Install Dependencies
Ensure you have Python 3.9+ installed. Run:
```bash
pip install -r requirements.txt
```

### 2. Configure Credentials
Create a `.env` file at the root of the project:
```bash
cp .env.example .env
```
Open `.env` and configure your keys:
```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

---

## Execution Guide

### Option 1: Direct CLI Command
You can place orders directly by specifying parameters:

**MARKET BUY Order:**
```bash
python trading_bot/cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**LIMIT SELL Order:**
```bash
python trading_bot/cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000
```

**STOP_MARKET Order (Bonus):**
```bash
python trading_bot/cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 97000
```

### Option 2: Interactive Prompt (Bonus UX)
Simply run the script with no arguments (or pass `--interactive`) to enter the guided input menu:
```bash
python trading_bot/cli.py
```
This will query you step-by-step for the symbol, side, order type, quantity, and limit/trigger price, checking your inputs in real-time.

---

## Assumptions
- The currency symbol provided is a valid, active USDT-M contract on the Binance Futures Testnet (e.g. `BTCUSDT`).
- Standard lot sizes and precision constraints of the testnet platform apply (e.g., minimum size for BTCUSDT is `0.001`).
- The API keys have been granted Order Placement permissions on the Testnet account.
