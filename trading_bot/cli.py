#!/usr/bin/env python
import argparse
import os
import sys
from dotenv import load_dotenv

# Ensure the parent directory is in the path so we can import the bot module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.logging_config import setup_logging
from bot.client import BinanceFuturesClient
from bot import validators
from bot import orders

# Load environment variables
load_dotenv()

def print_banner():
    print("=" * 60)
    print("      BINANCE FUTURES TRADING BOT (USDT-M) - TESTNET")
    print("=" * 60)

def run_interactive_menu():
    """Guided prompt menu for entering order details interactively (Bonus UX)."""
    print("\n--- Interactive Order Placement Mode ---")
    
    # 1. Symbol
    while True:
        try:
            val = input("Enter symbol [Default: BTCUSDT]: ").strip()
            if not val:
                val = "BTCUSDT"
            symbol = validators.validate_symbol(val)
            break
        except ValueError as e:
            print(f"Error: {e}")

    # 2. Side
    while True:
        try:
            val = input("Enter side (BUY/SELL): ").strip()
            side = validators.validate_side(val)
            break
        except ValueError as e:
            print(f"Error: {e}")

    # 3. Order Type
    while True:
        try:
            val = input("Enter order type (MARKET/LIMIT/STOP_MARKET): ").strip()
            order_type = validators.validate_type(val)
            break
        except ValueError as e:
            print(f"Error: {e}")

    # 4. Quantity
    while True:
        try:
            val = input("Enter quantity: ").strip()
            quantity = validators.validate_quantity(val)
            break
        except ValueError as e:
            print(f"Error: {e}")

    # 5. Price (if LIMIT)
    price = 0.0
    if order_type == "LIMIT":
        while True:
            try:
                val = input("Enter limit price: ").strip()
                price = validators.validate_price(val, order_type)
                break
            except ValueError as e:
                print(f"Error: {e}")

    # 6. Stop Price (if STOP_MARKET)
    stop_price = 0.0
    if order_type == "STOP_MARKET":
        while True:
            try:
                val = input("Enter stop trigger price: ").strip()
                stop_price = validators.validate_stop_price(val, order_type)
                break
            except ValueError as e:
                print(f"Error: {e}")

    return {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price
    }

def main():
    print_banner()
    
    # Initialize logger
    logger = setup_logging()
    
    # Check credentials
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        logger.error("API credentials missing in environment (.env).")
        print("\n[ERROR] Binance API credentials are not set!")
        print("Please configure 'BINANCE_API_KEY' and 'BINANCE_API_SECRET' in a .env file.")
        sys.exit(1)

    # Argument Parser
    parser = argparse.ArgumentParser(description="Place orders on Binance Futures Testnet.")
    parser.add_argument("--symbol", help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", choices=["BUY", "SELL", "buy", "sell"], help="Order side (BUY/SELL)")
    parser.add_argument("--type", choices=["MARKET", "LIMIT", "STOP_MARKET", "market", "limit", "stop_market"], help="Order type")
    parser.add_argument("--quantity", help="Order quantity")
    parser.add_argument("--price", help="Limit price (required for LIMIT orders)")
    parser.add_argument("--stop-price", help="Stop trigger price (required for STOP_MARKET orders)")
    parser.add_argument("--interactive", action="store_true", help="Launch interactive prompt menu")

    args = parser.parse_args()

    # Determine if we should run in interactive mode
    is_interactive = args.interactive or not any([args.symbol, args.side, args.type, args.quantity])

    try:
        if is_interactive:
            order_params = run_interactive_menu()
        else:
            # Perform validation on raw CLI arguments
            symbol = validators.validate_symbol(args.symbol)
            side = validators.validate_side(args.side)
            order_type = validators.validate_type(args.type)
            quantity = validators.validate_quantity(args.quantity)
            price = validators.validate_price(args.price, order_type)
            stop_price = validators.validate_stop_price(args.stop_price, order_type)
            
            order_params = {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": quantity,
                "price": price,
                "stop_price": stop_price
            }

        # Print Order Request Summary
        print("\n" + "=" * 40)
        print("         ORDER REQUEST SUMMARY")
        print("=" * 40)
        print(f"Symbol:      {order_params['symbol']}")
        print(f"Side:        {order_params['side']}")
        print(f"Order Type:  {order_params['type']}")
        print(f"Quantity:    {order_params['quantity']}")
        if order_params["type"] == "LIMIT":
            print(f"Limit Price: {order_params['price']}")
        elif order_params["type"] == "STOP_MARKET":
            print(f"Stop Price:  {order_params['stop_price']}")
        print("=" * 40)

        # Initialize API client
        print("\nConnecting to Binance Futures Testnet...")
        client = BinanceFuturesClient(api_key, api_secret)
        
        # Place order based on type
        print("Placing order...")
        if order_params["type"] == "MARKET":
            res = orders.place_market_order(
                client, order_params["symbol"], order_params["side"], order_params["quantity"]
            )
        elif order_params["type"] == "LIMIT":
            res = orders.place_limit_order(
                client, order_params["symbol"], order_params["side"], order_params["quantity"], order_params["price"]
            )
        elif order_params["type"] == "STOP_MARKET":
            res = orders.place_stop_market_order(
                client, order_params["symbol"], order_params["side"], order_params["quantity"], order_params["stop_price"]
            )
        else:
            raise ValueError(f"Unsupported order type: {order_params['type']}")

        # Print Response details on success
        print("\n[SUCCESS] Order placed successfully!")
        print("-" * 40)
        print(f"Order ID:      {res.get('orderId')}")
        print(f"Status:        {res.get('status')}")
        print(f"Executed Qty:  {res.get('executedQty')}")
        print(f"Avg Price:     {res.get('avgPrice', 'N/A')}")
        print(f"Orig Qty:      {res.get('origQty')}")
        print(f"Time in Force: {res.get('timeInForce')}")
        print("-" * 40)
        
        logger.info(f"CLI success output displayed for Order ID: {res.get('orderId')}")
        sys.exit(0)

    except Exception as e:
        print(f"\n[FAILURE] Order placement failed!")
        print(f"Detail: {e}")
        logger.error(f"CLI failure output displayed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
