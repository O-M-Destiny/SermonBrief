from collections.abc import Callable
from functools import wraps
import logging
import time
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

_LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def get_logger(name: str) -> logging.Logger:
    if not logging.getLogger().handlers:
        logging.basicConfig(level=logging.INFO, format=_LOG_FORMAT)
    return logging.getLogger(name)


def log_call(func: Callable[P, R]) -> Callable[P, R]:
    logger = get_logger(func.__module__)

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        logger.info("Starting %s", func.__name__)
        start = time.perf_counter()
        try:
            result = func(*args, **kwargs)
        except Exception as exc:
            elapsed = time.perf_counter() - start
            logger.error(
                "Failed %s after %.2fs (%s: %s)",
                func.__name__,
                elapsed,
                type(exc).__name__,
                exc,
            )
            raise
        elapsed = time.perf_counter() - start
        logger.info("Finished %s in %.2fs", func.__name__, elapsed)
        return result

    return wrapper


if __name__ == "__main__":
    @log_call
    def add(a: int, b: int) -> int:
        time.sleep(0.1)
        return a + b

    print("Result:", add(2, 3))

# docker compose run --rm api python -m app.core.logging
