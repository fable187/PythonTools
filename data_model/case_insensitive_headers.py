"""A read-only, case-insensitive mapping built on ``collections.abc.Mapping``.

Subclass ``Mapping`` and write four methods: ``__init__``, ``__getitem__``,
``__iter__`` and ``__len__``. Mapping then fills in ``get``, ``keys``,
``items``, ``values``, ``in`` and ``==`` for you, all built on those methods.

The case-insensitive trick: normalise every name to lower case once, when the
object is built, and lowercase the name again on every lookup. Both sides of
the comparison then always agree.
"""

from collections.abc import Mapping


class Headers(Mapping):
    """HTTP headers: a read-only mapping whose names ignore case.

    >>> h = Headers({"Content-Type": "json", "X-Id": "7"})
    >>> h["content-type"], h["CONTENT-TYPE"]
    ('json', 'json')
    >>> h["nope"]
    Traceback (most recent call last):
        ...
    KeyError: 'nope'
    >>> list(h)
    ['content-type', 'x-id']
    >>> len(h)
    2

    These come free from Mapping:

    >>> h.get("X-ID"), h.get("nope", "default")
    ('7', 'default')
    >>> "Content-Type" in h
    True
    >>> h == Headers({"content-type": "json", "x-id": "7"})
    True
    >>> dict(h.items())
    {'content-type': 'json', 'x-id': '7'}
    """

    def __init__(self, data):
        """Copy ``data`` into a private dict with every name in lower case.

        Building a new dict (instead of keeping ``data``) means the caller
        can't change the headers afterwards, and the leading underscore marks
        ``_data`` as internal. If two names differ only in case, the later
        one wins.
        """
        self._data = {name.lower(): value for name, value in data.items()}

    def __getitem__(self, name):
        """Return the value for ``name``, whatever its case.

        A missing name raises KeyError straight from the inner dict, which is
        exactly what Mapping expects: ``get`` and ``in`` catch that KeyError
        to return a default or False. No slice check is needed here, because
        mappings are looked up by key and can't be sliced.
        """
        return self._data[name.lower()]

    def __iter__(self):
        """Iterate over the stored (lower-case) names.

        Mapping builds ``keys()``, ``items()``, ``values()`` and ``==`` on
        top of this and ``__getitem__``.
        """
        return iter(self._data)

    def __len__(self):
        """Return the number of headers."""
        return len(self._data)

    def __repr__(self):
        """Show the normalised headers, for the REPL and debugging."""
        return f"{type(self).__name__}({self._data!r})"

    # Deliberately NOT defined:
    #   __eq__   Mapping already compares any two mappings by their items.
    #            (If you ever write one, it must `return NotImplemented`,
    #            not `raise NotImplemented`.)
    #   __hash__ Mapping leaves it unset on purpose. The values may be
    #            mutable, so a hash could go stale. hash(dict) raises
    #            TypeError for the same reason.


if __name__ == "__main__":
    import doctest

    h = Headers({"Content-Type": "json", "X-Id": "7"})
    print("h                  ->", h)
    print("h['CONTENT-TYPE']  ->", h["CONTENT-TYPE"])
    print("h.get('x-ID')      ->", h.get("x-ID"))
    print("doctests           ->", doctest.testmod())
