"""Entry point: sets up the event loop and fetches several jobs concurrently.

Run from the repo root:
    python -m async_httpx_jobs.main            # hits the real public test API
    python -m async_httpx_jobs.main --mock     # offline, uses httpx.MockTransport
"""

from __future__ import annotations

import argparse
import asyncio
import sys

import httpx
from colorama import Fore, Style, init

from .exceptions import JobDataError, JobNotFoundError
from .job_client import AsyncJobClient, Job

init(autoreset=True)

# 1-3 exist, 99999 -> 404, 4 is broken JSON in --mock mode.
JOB_IDS = [1, 2, 3, 99999, 4]


def mock_transport() -> httpx.MockTransport:
    """Fake server so the demo runs without the internet."""

    def handler(request: httpx.Request) -> httpx.Response:
        job_id = int(request.url.path.rsplit("/", 1)[-1])
        if job_id in (1, 2, 3):
            return httpx.Response(
                200,
                json={"id": job_id, "title": f"mock job {job_id}",
                      "completed": job_id % 2 == 0, "userId": 7},
            )
        if job_id == 4:
            return httpx.Response(200, json={"id": 4})  # missing fields
        return httpx.Response(404, json={})

    return httpx.MockTransport(handler)


async def fetch_one(client: AsyncJobClient, job_id: int) -> Job | None:
    """Handle the custom exceptions per job so one failure doesn't stop the rest."""
    try:
        return await client.get_job_data(job_id)
    except JobNotFoundError as exc:
        print(f"{Fore.YELLOW}  skip:{Style.RESET_ALL} {exc}")
    except JobDataError as exc:
        print(f"{Fore.RED}  error:{Style.RESET_ALL} {exc} (cause: {exc.__cause__!r})")
    return None


async def main(use_mock: bool) -> int:
    transport = mock_transport() if use_mock else None
    async with AsyncJobClient(transport=transport) as client:
        # gather runs all the requests concurrently on the one event loop.
        results = await asyncio.gather(*(fetch_one(client, j) for j in JOB_IDS))

    jobs = [job for job in results if job is not None]
    print(f"\n{Style.BRIGHT}Fetched {len(jobs)}/{len(JOB_IDS)} jobs:{Style.RESET_ALL}")
    for job in jobs:
        mark = f"{Fore.GREEN}done{Style.RESET_ALL}" if job.completed else f"{Fore.YELLOW}open{Style.RESET_ALL}"
        print(f"  #{job.id:<3} [{mark}] {job.title}")
    return 0 if len(jobs) == len(JOB_IDS) else 1


def cli() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mock", action="store_true", help="run offline")
    args = parser.parse_args()

    # asyncio.run creates the event loop, runs main() to completion,
    # then cancels leftover tasks and closes the loop.
    try:
        exit_code = asyncio.run(main(args.mock))
    except KeyboardInterrupt:
        exit_code = 130
    sys.exit(exit_code)


if __name__ == "__main__":
    cli()
