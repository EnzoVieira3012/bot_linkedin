import datetime
import logging

def setup_logger(name: str) -> logging.Logger:
    """
    Set up a logger that writes to stdout with a standard format.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

def timestamp() -> str:
    """
    Return a string timestamp for file naming.
    """
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
