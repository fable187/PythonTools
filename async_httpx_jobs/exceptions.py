"""Custom exceptions for the job client.

Callers only ever need to catch JobDataError; the subclasses let them be
more specific when they care (e.g. treat "not found" differently).
"""

from __future__ import annotations


class JobDataError(Exception):
    """Raised when job data can't be fetched or parsed."""

    def __init__(
        self,
        message: str,
        *,
        job_id: int | str | None = None,
        status_code: int | None = None,
        url: str | None = None,
    ) -> None:
        super().__init__(message)
        self.job_id = job_id
        self.status_code = status_code
        self.url = url

    def __str__(self) -> str:
        parts = [super().__str__()]
        if self.job_id is not None:
            parts.append(f"job_id={self.job_id}")
        if self.status_code is not None:
            parts.append(f"status={self.status_code}")
        return " | ".join(parts)


class JobNotFoundError(JobDataError):
    """The server answered 404 for this job."""


class JobTimeoutError(JobDataError):
    """The request timed out."""
