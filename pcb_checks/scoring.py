"""How answers to a checklist become a score, and what a fatal fault does to it."""

POINTS = {"yes": 1.0, "partial": 0.5, "no": 0.0}
NO_POINTS = ("n/a", "unclear")  # allowed answers that leave the item out of the score
FATAL_CAP = 0.5


def weighted_mean(items: list[tuple[float, float]]) -> float | None:
    """The share of the marks earned, from each item's weight and points. None if no item counts."""
    earned = possible = 0.0
    for weight, points in items:
        earned += weight * points
        possible += weight
    return earned / possible if possible else None


def cap(score: float | None, fatal) -> float | None:
    """A board with a fatal fault can't score more than FATAL_CAP."""
    return min(score, FATAL_CAP) if fatal and score is not None else score
