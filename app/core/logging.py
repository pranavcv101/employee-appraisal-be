import logging
import sys

from app.core.config import settings


def setup_logging() -> logging.Logger:
    """Configure structured stdout logging for the backend."""
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    logger = logging.getLogger("backend")
    logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
    logger.addHandler(handler)
    logger.propagate = False

    return logger


logger = setup_logging()
