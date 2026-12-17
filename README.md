# PythonTools

Reference snippets for coding techniques, system designs and handy tools.

```bash
pip install -r requirements.txt
```

## decorators/

`exception_wrappers.py`: decorators that wrap exceptions, with colored output from colorama.

- `log_exceptions`: log and re-raise (decorator without arguments)
- `catch_and_default`: swallow chosen exceptions and return a fallback (decorator with arguments)
- `translate_exceptions`: re-raise low-level errors as a custom exception, chained with `from`
- `retry`: retry a flaky call
- `safe_call`: one decorator that handles both sync and async functions

```bash
python decorators/exception_wrappers.py
```

## async_httpx_jobs/

An asyncio + httpx client that fetches job data concurrently.

| File | What it shows |
| --- | --- |
| `main.py` | Sets up the event loop with `asyncio.run`, fetches jobs with `asyncio.gather` |
| `job_client.py` | `AsyncJobClient` (async context manager around `httpx.AsyncClient`) with `get_job_data()` |
| `decorators.py` | `handle_job_errors`: async exception wrapper that maps httpx errors to custom exceptions |
| `exceptions.py` | `JobDataError` and its subclasses `JobNotFoundError`, `JobTimeoutError` |

```bash
python -m async_httpx_jobs.main          # real public test API (jsonplaceholder)
python -m async_httpx_jobs.main --mock   # offline, uses httpx.MockTransport
```
