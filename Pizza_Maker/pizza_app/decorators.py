import time
from functools import wraps


def async_timed(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        started_at = time.perf_counter()

        try:
            return await func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - started_at
            print(
                f"Операция «{func.__name__}» выполнена за {elapsed:.2f} сек.")

    return wrapper