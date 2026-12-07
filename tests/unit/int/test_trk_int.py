"""Unit-тесты для IntTracker."""

import pytest

from cpython_internals_inspector.trackers.trk_int import IntTracker


@pytest.fixture
def patched_get_structure(monkeypatch):
    monkeypatch.setattr(
        "cpython_internals_inspector.trackers.trk_base.get_structure",
        lambda obj: {"type": "PyLongObject *", "ndigits": 0},
    )


class TestIntTrackerBasics:
    def test_get_object(self, patched_get_structure):
        tracker = IntTracker(42)
        assert tracker.get_object() == 42

    def test_get_state_exists(self, patched_get_structure):
        tracker = IntTracker(42)
        assert hasattr(tracker, "get_state")
        assert tracker.get_state() is not None

    def test_inspect_exists(self, patched_get_structure, monkeypatch):
        tracker = IntTracker(42)
        assert hasattr(tracker, "inspect")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.inspect",
            lambda obj: "report",
        )
        assert isinstance(tracker.inspect(), str)

    def test_show_exists(self, patched_get_structure, monkeypatch):
        tracker = IntTracker(42)
        assert hasattr(tracker, "show")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.show",
            lambda obj: None,
        )
        tracker.show()


class TestIntTrackerImmutability:
    def test_no_mutating_methods(self, patched_get_structure):
        """int неизменяем, поэтому у трекера нет мутирующих методов."""
        tracker = IntTracker(42)
        for name in ("append", "extend", "insert", "remove", "pop", "clear", "add"):
            assert not hasattr(tracker, name), (
                f"IntTracker не должен иметь метод {name!r}"
            )
