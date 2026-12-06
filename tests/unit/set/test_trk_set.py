"""Unit-тесты для SetTracker."""

import pytest

from cpython_internals_inspector.trackers.trk_set import SetTracker


@pytest.fixture
def patched_get_structure(monkeypatch):
    monkeypatch.setattr(
        "cpython_internals_inspector.trackers.trk_base.get_structure",
        lambda obj: {"type": "PySetObject *", "used": 0},
    )


class TestSetTrackerOperations:
    def test_add_updates_set(self, patched_get_structure):
        s = {1, 2}
        tracker = SetTracker(s)
        tracker.add(3)
        assert s == {1, 2, 3}

    def test_add_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.add(2)
        assert calls == [1]

    def test_pop_returns_element(self, patched_get_structure):
        tracker = SetTracker({1})
        assert tracker.pop() == 1

    def test_pop_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.pop()
        assert calls == [1]

    def test_remove(self, patched_get_structure):
        s = {1, 2}
        tracker = SetTracker(s)
        tracker.remove(1)
        assert s == {2}

    def test_remove_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.remove(1)
        assert calls == [1]

    def test_clear(self, patched_get_structure):
        s = {1, 2}
        tracker = SetTracker(s)
        tracker.clear()
        assert s == set()

    def test_clear_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.clear()
        assert calls == [1]


class TestSetTrackerDelegation:
    def test_get_state_exists(self, patched_get_structure):
        tracker = SetTracker({1})
        assert hasattr(tracker, "get_state")
        assert tracker.get_state() is not None

    def test_inspect_exists(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        assert hasattr(tracker, "inspect")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.inspect",
            lambda obj: "report",
        )
        assert isinstance(tracker.inspect(), str)

    def test_show_exists(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        assert hasattr(tracker, "show")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.show",
            lambda obj: None,
        )
        tracker.show()
