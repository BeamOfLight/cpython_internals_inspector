"""Unit-тесты для TupleTracker."""

import pytest

from cpython_internals_inspector.trackers.trk_tuple import TupleTracker


@pytest.fixture
def patched_get_structure(monkeypatch):
    monkeypatch.setattr(
        "cpython_internals_inspector.trackers.trk_base.get_structure",
        lambda obj: {"type": "PyTupleObject *", "ob_size": 0},
    )


class TestTupleTrackerBasics:
    def test_get_object(self, patched_get_structure):
        t = (1, 2, 3)
        tracker = TupleTracker(t)
        assert tracker.get_object() is t

    def test_get_state_exists(self, patched_get_structure):
        tracker = TupleTracker((1,))
        assert hasattr(tracker, "get_state")
        assert tracker.get_state() is not None

    def test_inspect_exists(self, patched_get_structure, monkeypatch):
        tracker = TupleTracker((1,))
        assert hasattr(tracker, "inspect")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.inspect",
            lambda obj: "report",
        )
        assert isinstance(tracker.inspect(), str)

    def test_show_exists(self, patched_get_structure, monkeypatch):
        tracker = TupleTracker((1,))
        assert hasattr(tracker, "show")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.show",
            lambda obj: None,
        )
        tracker.show()


class TestTupleTrackerImmutability:
    def test_no_mutating_methods(self, patched_get_structure):
        """tuple неизменяем, поэтому у трекера нет мутирующих методов."""
        tracker = TupleTracker((1, 2))
        for name in ("append", "extend", "insert", "remove", "pop", "clear"):
            assert not hasattr(tracker, name), (
                f"TupleTracker не должен иметь метод {name!r}"
            )
