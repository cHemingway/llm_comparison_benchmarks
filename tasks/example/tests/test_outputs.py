"""Hidden tests for the interval-merging bug. The agent's /app is restored here."""

import subprocess
import sys

sys.path.insert(0, "/app")

from intervals import merge_intervals, total_covered  # noqa: E402


def test_nested_interval():
    assert merge_intervals([(60, 180), (90, 120)]) == [(60, 180)]


def test_nested_then_overlapping():
    assert merge_intervals([(0, 100), (10, 20), (50, 110)]) == [(0, 110)]


def test_touching_and_disjoint_unsorted():
    assert merge_intervals([(5, 7), (1, 3), (3, 4)]) == [(1, 4), (5, 7)]


def test_input_not_modified():
    data = [(5, 7), (1, 3)]
    merge_intervals(data)
    assert data == [(5, 7), (1, 3)]


def test_total_covered():
    assert total_covered([]) == 0
    assert total_covered([(60, 180), (90, 120), (200, 230)]) == 150


def test_report_cli():
    out = subprocess.run(
        [sys.executable, "report.py", "60-180", "90-120"],
        cwd="/app",
        capture_output=True,
        text=True,
        check=True,
    )
    assert out.stdout.strip() == "120"
