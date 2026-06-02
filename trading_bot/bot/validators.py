def validate_symbol(symbol: str) -> str:
    """Validates and cleans the symbol input."""
    if not symbol:
        raise ValueError("Symbol cannot be empty.")
    
    clean_sym = symbol.strip().upper()
    if not clean_sym.isalnum():
        raise ValueError(f"Invalid symbol '{symbol}': must be alphanumeric (e.g. BTCUSDT).")
    
    return clean_sym

def validate_side(side: str) -> str:
    """Validates the order side."""
    if not side:
        raise ValueError("Side cannot be empty.")
    
    clean_side = side.strip().upper()
    if clean_side not in ["BUY", "SELL"]:
        raise ValueError(f"Invalid side '{side}': must be BUY or SELL.")
    
    return clean_side

def validate_type(order_type: str) -> str:
    """Validates the order type."""
    if not order_type:
        raise ValueError("Order type cannot be empty.")
    
    clean_type = order_type.strip().upper()
    valid_types = ["MARKET", "LIMIT", "STOP_MARKET"]
    if clean_type not in valid_types:
        raise ValueError(f"Invalid order type '{order_type}': must be one of {', '.join(valid_types)}.")
    
    return clean_type

def validate_quantity(quantity: str) -> float:
    """Validates that quantity is a positive float."""
    try:
        qty_val = float(quantity)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid quantity '{quantity}': must be a valid number.")
    
    if qty_val <= 0:
        raise ValueError(f"Invalid quantity '{quantity}': must be greater than 0.")
    
    return qty_val

def validate_price(price: str, order_type: str) -> float:
    """Validates that price is a positive float if type is LIMIT."""
    if order_type == "LIMIT":
        if not price:
            raise ValueError("Price is required for LIMIT orders.")
        try:
            price_val = float(price)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid price '{price}': must be a valid number.")
        
        if price_val <= 0:
            raise ValueError(f"Invalid price '{price}': must be greater than 0.")
        
        return price_val
    return 0.0

def validate_stop_price(stop_price: str, order_type: str) -> float:
    """Validates that stop_price is a positive float if type is STOP_MARKET."""
    if order_type == "STOP_MARKET":
        if not stop_price:
            raise ValueError("Stop price is required for STOP_MARKET orders.")
        try:
            stop_val = float(stop_price)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid stop_price '{stop_price}': must be a valid number.")
        
        if stop_val <= 0:
            raise ValueError(f"Invalid stop_price '{stop_price}': must be greater than 0.")
        
        return stop_val
    return 0.0
