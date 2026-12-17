"""Async job client built on httpx.AsyncClient."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from .decorators import handle_job_errors

# Free public test API. A "todo" stands in for a "job" here; point base_url at
# your real service and adjust Job.from_json to match its payload.
DEFAULT_BASE_URL = "https://jsonplaceholder.typicode.com"


@dataclass(frozen=True)
class Job:
    id: int
    title: str
    completed: bool
    owner_id: int

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "Job":
        # KeyError / ValueError here is turned into JobDataError by the decorator.
        return cls(
            id=int(data["id"]),
            title=str(data["title"]),
            completed=bool(data["completed"]),
            owner_id=int(data["userId"]),
        )


class AsyncJobClient:
    """Fetches job data concurrently over one shared HTTP connection pool.

    Use it as an async context manager so the connection pool is closed:

        async with AsyncJobClient() as client:
            job = await client.get_job_data(1)
    """

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 10.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._client = httpx.AsyncClient(
            base_url=base_url,
            timeout=timeout,
            transport=transport,  # lets tests swap in httpx.MockTransport
            headers={"Accept": "application/json"},
        )

    async def __aenter__(self) -> "AsyncJobClient":
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._client.aclose()

    @handle_job_errors
    async def get_job_data(self, job_id: int) -> Job:
        """GET /todos/{job_id} and return it as a Job.

        Raises JobNotFoundError, JobTimeoutError or JobDataError (all from
        exceptions.py) instead of raw httpx errors.
        """
        response = await self._client.get(f"/todos/{job_id}")
        response.raise_for_status()  # 4xx/5xx -> httpx.HTTPStatusError
        return Job.from_json(response.json())
