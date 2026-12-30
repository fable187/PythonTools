"""A read-only sequence built from just three dunder methods.

Python's data model lets a class behave like a built-in sequence without
inheriting from ``list``. Define ``__len__`` and ``__getitem__`` and you get
indexing, slicing, iteration, ``in`` and truthiness for free.

The one catch: ``obj[1:3]`` calls ``__getitem__`` with a ``slice`` object, not
an int. If you just forward it to the inner list you get a plain ``list`` back,
not your own type. Check for ``slice`` and wrap the result.
"""


class Timeline:
    """A read-only sequence of events.

    >>> t = Timeline(["wake", "eat", "code", "sleep"])
    >>> len(t)
    4
    >>> t[0], t[-1]
    ('wake', 'sleep')
    >>> t[1:3]
    Timeline(['eat', 'code'])
    >>> list(t)
    ['wake', 'eat', 'code', 'sleep']
    >>> "eat" in t
    True
    >>> bool(Timeline([]))
    False
    """

    def __init__(self, events):
        """Store the events.

        ``list(events)`` takes a copy, so changing the caller's list later
        does not change this Timeline, and any iterable (tuple, generator)
        is accepted.
        """
        self.events = list(events)

    def __len__(self):
        """Return the number of events.

        Used by ``len(t)``. ``bool(t)`` also falls back to it when there is
        no ``__bool__``: a length of 0 means False.
        """
        return len(self.events)

    def __getitem__(self, index):
        """Return one event for an int index, or a new Timeline for a slice.

        ``t[0]`` and ``t[-1]`` pass an int, so the event itself is returned.
        ``t[1:3]`` passes ``slice(1, 3, None)``. Slicing the inner list gives a
        plain ``list``, so we wrap it to keep the result a Timeline.
        ``type(self)`` (instead of hard-coding ``Timeline``) means a subclass
        gets its own type back when sliced.

        This method also powers iteration and ``in``. With no ``__iter__`` or
        ``__contains__``, Python calls ``__getitem__`` with 0, 1, 2, ... until
        it raises IndexError, which the inner list does for us.
        """
        if isinstance(index, slice):
            return type(self)(self.events[index])
        return self.events[index]

    def __repr__(self):
        """Show the events, so a slice is easy to read in the REPL."""
        return f"{type(self).__name__}({self.events!r})"


if __name__ == "__main__":
    import doctest

    t = Timeline(["wake", "eat", "code", "sleep"])
    print("t          ->", t)
    print("t[1:3]     ->", t[1:3], type(t[1:3]).__name__)
    print("t[::-1]    ->", t[::-1])
    print("'eat' in t ->", "eat" in t)
    print("doctests   ->", doctest.testmod())
