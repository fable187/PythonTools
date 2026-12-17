"""
Exception-wrapper decorators, with colored terminal output (colorama).

Run it:
    python decorators/exception_wrappers.py

What's in here
--------------
1. log_exceptions      - log any exception in color, then re-raise (or swallow).
2. catch_and_default   - swallow chosen exceptions and return a fallback value.
3. translate_exceptions- turn low-level exceptions into your own custom exception.
4. retry               - retry a flaky call N times with a delay between tries.
5. A decorator that works on BOTH normal functions and async functions.

Key ideas to remember
---------------------
* A decorator is just a function that takes a function and returns a new one.
* A decorator WITH arguments is a function that returns a decorator
  (so there are three levels of nesting: factory -> decorator -> wrapper).
* Always use functools.wraps so the wrapped function keeps its name/docstring.
* Use `raise NewError(...) from exc` to keep the original traceback chained.
* EAFP ("easier to ask forgiveness than permission"): business code just does
  the work and assumes it succeeds. It has no try/except and no "is it safe?"
  pre-checks. All the try/except lives in these wrappers, so the error
  policy is declared once, on top of the function, as a decorator.
"""

from __future__ import annotations

import asyncio
import functools
import inspect
import time
from typing import Any, Callable, TypeVar

from colorama import Fore, Style, init

# autoreset=True puts the color back to normal after every print.
init(autoreset=True)

F = TypeVar("F", bound=Callable[..., Any])


# --------------------------------------------------------------------------- #
# Tiny color helpers
# --------------------------------------------------------------------------- #
def info(msg: str) -> None:
    print(f"{Fore.CYAN}[INFO]{Style.RESET_ALL} {msg}")


def ok(msg: str) -> None:
    print(f"{Fore.GREEN}[ OK ]{Style.RESET_ALL} {msg}")


def warn(msg: str) -> None:
    print(f"{Fore.YELLOW}[WARN]{Style.RESET_ALL} {msg}")


def error(msg: str) -> None:
    print(f"{Fore.RED}{Style.BRIGHT}[FAIL]{Style.RESET_ALL} {msg}")


# --------------------------------------------------------------------------- #
# 1. Simplest form: decorator with NO arguments
# --------------------------------------------------------------------------- #
def log_exceptions(func: F) -> F:
    """Print any exception in red, then re-raise it unchanged."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
        except Exception as exc:
            error(f"{func.__name__}() raised {type(exc).__name__}: {exc}")
            raise
        ok(f"{func.__name__}() returned {result!r}")
        return result

    return wrapper  # type: ignore[return-value]


# --------------------------------------------------------------------------- #
# 2. Decorator WITH arguments: swallow some exceptions, return a default
# --------------------------------------------------------------------------- #
def catch_and_default(
    default: Any = None,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> Callable[[F], F]:
    """If one of `exceptions` is raised, warn and return `default` instead.

    Works on both sync and async functions. This is the "forgiveness" half of
    EAFP: the caller never writes try/except, the decorator does.
    """

    def report(func: Callable, exc: BaseException) -> Any:
        cause = f" (cause: {exc.__cause__!r})" if exc.__cause__ else ""
        warn(
            f"{func.__name__}() handled {type(exc).__name__}: {exc}{cause} "
            f"-> returning {default!r}"
        )
        return default

    def decorator(func: F) -> F:
        if inspect.iscoroutinefunction(func):

            @functools.wraps(func)
            async def async_wrapper(*args, **kwargs):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:
                    return report(func, exc)

            return async_wrapper  # type: ignore[return-value]

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except exceptions as exc:
                return report(func, exc)

        return wrapper  # type: ignore[return-value]

    return decorator


# --------------------------------------------------------------------------- #
# 3. Translate exceptions into a custom exception
# --------------------------------------------------------------------------- #
class ConfigError(Exception):
    """Custom exception: callers only need to catch this one type."""

    def __init__(self, message: str, *, source: str | None = None) -> None:
        super().__init__(message)
        self.source = source


def translate_exceptions(
    to: type[Exception],
    catch: tuple[type[BaseException], ...] = (Exception,),
    message: str = "operation failed",
) -> Callable[[F], F]:
    """Re-raise anything in `catch` as `to`, chaining the original with `from`."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except to:
                raise  # already our custom type, don't double-wrap it
            except catch as exc:
                error(f"{func.__name__}(): {type(exc).__name__} -> {to.__name__}")
                raise to(f"{message}: {exc}") from exc

        return wrapper  # type: ignore[return-value]

    return decorator


# --------------------------------------------------------------------------- #
# 4. Retry decorator
# --------------------------------------------------------------------------- #
def retry(
    times: int = 3,
    delay: float = 0.1,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> Callable[[F], F]:
    """Call the function up to `times` times before giving up."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    if attempt == times:
                        error(f"{func.__name__}() gave up after {times} tries")
                        raise
                    warn(f"{func.__name__}() try {attempt}/{times} failed: {exc}")
                    time.sleep(delay)

        return wrapper  # type: ignore[return-value]

    return decorator


# --------------------------------------------------------------------------- #
# 5. One decorator for both sync and async functions
# --------------------------------------------------------------------------- #
def safe_call(func: F) -> F:
    """Log exceptions for sync OR async functions, then re-raise.

    An async function must be wrapped by an async wrapper (that awaits it),
    otherwise the try/except would only see the coroutine object, not the error.
    """

    if inspect.iscoroutinefunction(func):

        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as exc:
                error(f"async {func.__name__}() raised {type(exc).__name__}: {exc}")
                raise

        return async_wrapper  # type: ignore[return-value]

    @functools.wraps(func)
    def sync_wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as exc:
            error(f"{func.__name__}() raised {type(exc).__name__}: {exc}")
            raise

    return sync_wrapper  # type: ignore[return-value]


# --------------------------------------------------------------------------- #
# Demo
# --------------------------------------------------------------------------- #
@log_exceptions
def divide(a: float, b: float) -> float:
    return a / b


@catch_and_default(default=0, exceptions=(ValueError,))
def parse_int(text: str) -> int:
    return int(text)


@translate_exceptions(ConfigError, catch=(KeyError, ValueError), message="bad config")
def read_port(config: dict) -> int:
    return int(config["port"])


_calls = {"n": 0}


@retry(times=3, delay=0.05, exceptions=(ConnectionError,))
def flaky_service() -> str:
    _calls["n"] += 1
    if _calls["n"] < 3:
        raise ConnectionError("service not ready")
    return "connected"


@safe_call
async def async_boom() -> None:
    await asyncio.sleep(0)
    raise RuntimeError("something broke inside a coroutine")


# The demo steps below are EAFP: they just call things that may fail and let
# a decorator decide what happens. There is no try/except outside the wrappers.
@catch_and_default(default=None, exceptions=(ZeroDivisionError,))
def demo_divide_by_zero() -> float:
    return divide(1, 0)  # log_exceptions logs it, catch_and_default handles it


@catch_and_default(default=None, exceptions=(ConfigError,))
def demo_missing_port() -> int:
    return read_port({})  # KeyError -> ConfigError -> handled


@catch_and_default(default=None, exceptions=(RuntimeError,))
async def demo_async_boom() -> None:
    await async_boom()  # safe_call logs it, catch_and_default handles it


def section(title: str) -> None:
    print(f"\n{Style.BRIGHT}{Fore.MAGENTA}== {title} =={Style.RESET_ALL}")


def main() -> None:
    section("1. log_exceptions")
    divide(10, 2)
    demo_divide_by_zero()

    section("2. catch_and_default")
    info(f"parse_int('42') -> {parse_int('42')}")
    info(f"parse_int('abc') -> {parse_int('abc')}")

    section("3. translate_exceptions")
    info(f"read_port -> {read_port({'port': '8080'})}")
    demo_missing_port()

    section("4. retry")
    ok(f"flaky_service() -> {flaky_service()}")

    section("5. safe_call on async")
    asyncio.run(demo_async_boom())

    info(f"functools.wraps kept the name: divide.__name__ == {divide.__name__!r}")


if __name__ == "__main__":
    main()
