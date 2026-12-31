"""Unit tests for the deterministic generator clock (app/generator/clock.py)."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.generator.clock import get_rng, time_window

START = datetime(2026, 8, 30, 12, 0, 0, tzinfo=timezone.utc)


class TestGetRng:
    def test_existing_random_instance_is_returned_unchanged(self):
        rng = Random(7)
        assert get_rng(rng) is rng

    def test_same_seed_produces_same_sequence(self):
        assert get_rng(42).random() == get_rng(42).random()


class TestTimeWindow:
    def test_zero_jitter_is_exactly_periodic(self):
        stamps = time_window(START, 1, seed=1, interval_seconds=10.0, jitter_ratio=0.0)
        assert stamps == [START + timedelta(seconds=10 * i) for i in range(6)]

    def test_same_seed_is_deterministic_and_ascending(self):
        a = time_window(START, 5, seed=42)
        b = time_window(START, 5, seed=42)
        assert a == b
        assert a[0] == START
        assert all(x < y for x, y in zip(a, a[1:]))
        assert all(START <= t < START + timedelta(minutes=5) for t in a)

    def test_different_seeds_jitter_differently(self):
        assert time_window(START, 5, seed=1) != time_window(START, 5, seed=2)

    def test_naive_start_is_treated_as_utc(self):
        stamps = time_window(datetime(2026, 8, 30, 12, 0, 0), 1, seed=1)
        assert stamps
        assert all(t.tzinfo == timezone.utc for t in stamps)

    def test_zero_duration_is_empty(self):
        assert time_window(START, 0, seed=1) == []
