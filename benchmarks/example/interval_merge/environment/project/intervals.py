"""Helpers for working with half-open time intervals given as (start, end) pairs."""


def merge_intervals(intervals):
    """Merge overlapping or touching intervals.

    Returns a new list sorted by start. The input is not modified.
    """
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], end)
        else:
            merged.append((start, end))
    return merged


def total_covered(intervals):
    """Return the total length covered by the intervals, counting overlaps once."""
    return sum(end - start for start, end in merge_intervals(intervals))
