"""Group parties into elevator trips without splitting a party.

Greedy, in order: board each party until the next one won't fit, then send
the elevator. Returns the number of people on each trip, or None if any
party is bigger than the elevator.
"""


def lift_manifest(parties, capacity):
    occupancy = 0
    manifest = []

    for party in parties:

        # Reject any party that cannot fit in an empty elevator.
        if party > capacity:
            return None

        # Dispatch the elevator if the next party won't fit.
        if occupancy + party > capacity:
            manifest.append(occupancy)
            occupancy = 0

        # Board the current party.
        occupancy += party

    # Dispatch any remaining passengers.
    if occupancy:
        manifest.append(occupancy)

    return manifest


if __name__ == "__main__":
    print(lift_manifest([3, 4, 2, 5, 1], capacity=8))  # [7, 7, 1]
    print(lift_manifest([2, 9], capacity=8))           # None
    print(lift_manifest([], capacity=8))               # []
