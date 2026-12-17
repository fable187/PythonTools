"""Async exception wrapper for the job client.

`handle_job_errors` wraps an async method and turns every httpx / parsing
error into one of our custom exceptions from exceptions.py, logging each
step in color with colorama.
"""

from __future__ import annotations

import functools
import time
from typing import Any, Awaitable, Callable, TypeVar

import httpx
from colorama import Fore, Style, init

from .exceptions import JobDataError, JobNotFoundError, JobTimeoutError

init(autoreset=True)

T = TypeVar("T")


def handle_job_errors(
    func: Callable[..., Awaitable[T]],
) -> Callable[..., Awaitable[T]]:
    """Decorator for async methods shaped like `async def m(self, job_id, ...)`."""

    @functools.wraps(func)
    async def wrapper(self: Any, job_id: int | str, *args, **kwargs) -> T:
        name = f"{type(self).__name__}.{func.__name__}"
        print(f"{Fore.CYAN}[START]{Style.RESET_ALL} {name}(job_id={job_id})")
        started = time.perf_counter()
        try:
            result = await func(self, job_id, *args, **kwargs)

        except JobDataError:
            raise  # already ours, pass it through untouched

        except httpx.TimeoutException as exc:
            _fail(name, job_id, "timed out")
            raise JobTimeoutError(
                "request timed out", job_id=job_id, url=str(exc.request.url)
            ) from exc

        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            url = str(exc.request.url)
            if status == 404:
                _fail(name, job_id, "404 not found")
                raise JobNotFoundError(
                    "job not found", job_id=job_id, status_code=status, url=url
                ) from exc
            _fail(name, job_id, f"HTTP {status}")
            raise JobDataError(
                "bad response from server", job_id=job_id, status_code=status, url=url
            ) from exc

        except httpx.RequestError as exc:  # DNS, connection refused, etc.
            _fail(name, job_id, f"network error: {exc!r}")
            raise JobDataError(
                f"network error: {exc}", job_id=job_id, url=str(exc.request.url)
            ) from exc

        except (ValueError, KeyError) as exc:  # bad JSON / missing fields
            _fail(name, job_id, f"bad payload: {exc!r}")
            raise JobDataError(f"invalid job payload: {exc}", job_id=job_id) from exc

        elapsed_ms = (time.perf_counter() - started) * 1000
        print(
            f"{Fore.GREEN}[ OK  ]{Style.RESET_ALL} {name}(job_id={job_id}) "
            f"in {elapsed_ms:.0f} ms"
        )
        return result

    return wrapper


def _fail(name: str, job_id: int | str, reason: str) -> None:
    print(
        f"{Fore.RED}{Style.BRIGHT}[FAIL ]{Style.RESET_ALL} "
        f"{name}(job_id={job_id}): {reason}"
    )
