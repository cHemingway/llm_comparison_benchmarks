"""How answers to a checklist become a score. What a fatal fault does to it is each benchmark's own rule."""

POINTS = {"yes": 1.0, "partial": 0.5, "no": 0.0}
NO_POINTS = ("n/a", "unclear")  # allowed answers that leave the item out of the score


def weighted_mean(items: list[tuple[float, float]]) -> float | None:
    """The share of the marks earned, from each item's weight and points. None if no item counts."""
    earned = possible = 0.0
    for weight, points in items:
        earned += weight * points
        possible += weight
    return earned / possible if possible else None


def mark(ends: tuple[float, float], value: float) -> float:
    """From 0 to 1, on a straight line between the value that gets full marks and the one that gets none."""
    full, none = ends
    return round(min(1.0, max(0.0, (value - none) / (full - none))), 3)


def combine(weights: dict[str, float], marks: dict[str, float | None]) -> float | None:
    """The weighted score, or None until every mark is known."""
    return None if None in marks.values() else round(weighted_mean([(weights[k], v) for k, v in marks.items()]), 3)
