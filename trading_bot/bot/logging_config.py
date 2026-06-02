import logging
import os

def setup_logging(log_filename="trading_bot.log"):
    """
    Configures structured logging for the trading bot.
    Logs are written to both the console and a local log file.
    """
    # Create the log file directory if it doesn't exist
    log_dir = os.path.dirname(os.path.abspath(log_filename))
    if not os.path.exists(log_dir) and log_dir:
        os.makedirs(log_dir)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.INFO)

    # Prevent duplicating handlers if setup_logging is called multiple times
    if logger.handlers:
        return logger

    # Log format: time [level] message
    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] (%(filename)s:%(lineno)d) - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # File handler
    file_handler = logging.FileHandler(log_filename)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console handler (stdout)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    logger.info("Structured logging initialized.")
    return logger
