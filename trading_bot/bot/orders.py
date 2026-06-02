import logging
from .client import BinanceFuturesClient

logger = logging.getLogger("trading_bot")

def place_market_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: float) -> dict:
    """Places a MARKET order on Binance Futures Testnet."""
    logger.info(f"Preparing MARKET order: {side} {quantity} {symbol}")
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": str(quantity)
    }
    return client.request("POST", "/fapi/v1/order", params=params, signed=True)

def place_limit_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: float, price: float) -> dict:
    """Places a LIMIT order on Binance Futures Testnet."""
    logger.info(f"Preparing LIMIT order: {side} {quantity} {symbol} @ {price}")
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": str(quantity),
        "price": str(price),
        "timeInForce": "GTC" # Good 'Til Cancelled (required for limit)
    }
    return client.request("POST", "/fapi/v1/order", params=params, signed=True)

def place_stop_market_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: float, stop_price: float) -> dict:
    """Places a STOP_MARKET order (bonus order type) on Binance Futures Testnet."""
    logger.info(f"Preparing STOP_MARKET order: {side} {quantity} {symbol} Trigger @ {stop_price}")
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": str(quantity),
        "stopPrice": str(stop_price),
        "workingType": "CONTRACT_PRICE" # Triggers based on contract price
    }
    return client.request("POST", "/fapi/v1/order", params=params, signed=True)
