"""
Follow a chain of links until it loops back on itself or runs out.

Run it:
    python chains/trace_line.py

The idea
--------
`links` maps each node to the next one (here: port -> port the cable goes to).
Starting from `start`, keep hopping to the next node. Stop when either:

* you reach a node you've already seen (the chain is a cycle), or
* the node has no outgoing link (the chain just ends).

Key ideas to remember
---------------------
* A dict keeps insertion order (Python 3.7+), so `visited` doubles as an
  ordered set: fast `in` checks AND the path in the order it was walked.
* `start not in visited` is the cycle guard: without it a loop runs forever.
"""

from __future__ import annotations


def trace_line(links, start):
    # Some ports have no outgoing cable.
    visited = {}

    while start not in visited:
        print(start)
        visited[start] = start
        if start not in links:
            break
        start = links[start]
    return list(visited)


if __name__ == "__main__":
    # A -> B -> C -> A loops forever without the visited check.
    cycle = {"A": "B", "B": "C", "C": "A"}
    print("cycle:", trace_line(cycle, "A"))   # ['A', 'B', 'C']

    # P1 -> P2 -> P3, and P3 has no outgoing cable.
    dead_end = {"P1": "P2", "P2": "P3"}
    print("dead end:", trace_line(dead_end, "P1"))   # ['P1', 'P2', 'P3']

    # Tail leading into a loop: X -> Y -> Z -> Y
    tail_loop = {"X": "Y", "Y": "Z", "Z": "Y"}
    print("tail + loop:", trace_line(tail_loop, "X"))   # ['X', 'Y', 'Z']
