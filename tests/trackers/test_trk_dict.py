"""Unit-тесты для DictTracker."""

import pytest

from cpython_internals_inspector.trackers.trk_dict import DictTracker


@pytest.fixture
def patched_get_structure(monkeypatch):
    monkeypatch.setattr(
        "cpython_internals_inspector.trackers.trk_base.get_structure",
        lambda obj: {"type_c": "PyDictObject *", "ma_used": 0},
    )


class TestDictTrackerOperations:
    def test_getitem(self, patched_get_structure):
        tracker = DictTracker({"a": 1})
        assert tracker["a"] == 1

    def test_setitem_updates_dict(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        tracker["b"] = 2
        assert d == {"a": 1, "b": 2}

    def test_setitem_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = DictTracker({"a": 1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker["b"] = 2
        assert calls == [1]

    def test_delitem_updates_dict(self, patched_get_structure):
        d = {"a": 1, "b": 2}
        tracker = DictTracker(d)
        del tracker["a"]
        assert d == {"b": 2}

    def test_delitem_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = DictTracker({"a": 1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        del tracker["a"]
        assert calls == [1]

    def test_pop_returns_value(self, patched_get_structure):
        tracker = DictTracker({"a": 1, "b": 2})
        assert tracker.pop("a") == 1

    def test_pop_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = DictTracker({"a": 1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.pop("a")
        assert calls == [1]

    def test_popitem_returns_pair(self, patched_get_structure):
        tracker = DictTracker({"a": 1})
        assert tracker.popitem() == ("a", 1)

    def test_popitem_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = DictTracker({"a": 1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.popitem()
        assert calls == [1]

    def test_clear(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        tracker.clear()
        assert d == {}

    def test_clear_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = DictTracker({"a": 1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.clear()
        assert calls == [1]


class TestDictTrackerDelegation:
    def test_get_state_exists(self, patched_get_structure):
        tracker = DictTracker({"a": 1})
        assert hasattr(tracker, "get_state")
        assert tracker.get_state() is not None

    def test_inspect_exists(self, patched_get_structure, monkeypatch):
        tracker = DictTracker({"a": 1})
        assert hasattr(tracker, "inspect")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.inspect",
            lambda obj: "report",
        )
        assert isinstance(tracker.inspect(), str)

    def test_show_exists(self, patched_get_structure, monkeypatch):
        tracker = DictTracker({"a": 1})
        assert hasattr(tracker, "show")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.show",
            lambda obj: None,
        )
        tracker.show()
