# PythonTools

Reference snippets for coding techniques, system designs and handy tools.

```bash
pip install -r requirements.txt
```

## Error-handling style: EAFP

These examples follow "easier to ask forgiveness than permission". Normal code
just does the work, with no try/except and no up-front safety checks. Every
try/except lives inside a decorator, so how errors are handled is declared once,
on top of the function.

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
| `decorators.py` | All the try/except: `handle_job_errors` maps httpx errors to custom exceptions, `skip_failed_jobs` handles them per job, `exit_on_interrupt` handles Ctrl+C |
| `exceptions.py` | `JobDataError` and its subclasses `JobNotFoundError`, `JobTimeoutError` |

```bash
python -m async_httpx_jobs.main          # real public test API (jsonplaceholder)
python -m async_httpx_jobs.main --mock   # offline, uses httpx.MockTransport
```

## chains/

`trace_line.py`: walk a chain of links (port -> port) from a start node until it
loops back to a node already seen or reaches a node with no outgoing link. A dict
is used as an ordered set, so it both guards against cycles and keeps the path.

```bash
python chains/trace_line.py
```

## data_model/

`timeline_sequence.py`: a read-only `Timeline` sequence built from only
`__init__`, `__len__` and `__getitem__`. Shows how `t[1:3]` arrives as a
`slice` object, and how to wrap the result so a slice stays a `Timeline` instead
of a plain list. Iteration, `in` and `bool()` come for free from the data model.

`case_insensitive_headers.py`: a read-only `Headers` mapping whose names ignore
case. Subclasses `collections.abc.Mapping` and writes only `__init__`,
`__getitem__`, `__iter__` and `__len__`; Mapping supplies `get`, `items`, `in`
and `==`. Names are lower-cased once on the way in and again on each lookup.

```bash
python data_model/timeline_sequence.py
python data_model/case_insensitive_headers.py
```
