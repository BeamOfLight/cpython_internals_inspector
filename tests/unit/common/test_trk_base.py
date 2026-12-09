"""Unit-тесты для BaseTracker."""

import pytest

from cpython_internals_inspector.trackers.trk_base import BaseTracker


@pytest.fixture
def patched_get_structure(monkeypatch):
    monkeypatch.setattr(
        "cpython_internals_inspector.trackers.trk_base.get_structure",
        lambda obj: {"_info_type": "PyDictObject *", "ma_used": 0},
    )


class TestBaseTrackerInit:
    def test_wrong_type_raises(self, patched_get_structure):
        with pytest.raises(TypeError):
            BaseTracker([1, 2, 3])  # BaseTracker ожидает dict

    def test_correct_type_ok(self, patched_get_structure):
        tracker = BaseTracker({"a": 1})
        assert tracker.object == {"a": 1}

    def test_get_structure_called_once(self, patched_get_structure, monkeypatch):
        calls = []

        def fake_get_structure(obj):
            calls.append(obj)
            return {"_info_type": "PyDictObject *"}

        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.get_structure",
            fake_get_structure,
        )
        BaseTracker({"a": 1})
        assert len(calls) == 1


class TestBaseTrackerProperties:
    def test_object_returns_wrapped(self, patched_get_structure):
        d = {"a": 1}
        tracker = BaseTracker(d)
        assert tracker.object is d

    def test_state_returns_structure(self, patched_get_structure):
        tracker = BaseTracker({"a": 1})
        assert tracker.state == {"_info_type": "PyDictObject *", "ma_used": 0}


class TestBaseTrackerDelegation:
    def test_inspect_exists(self, patched_get_structure, monkeypatch):
        tracker = BaseTracker({"a": 1})
        assert hasattr(tracker, "inspect")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.inspect",
            lambda obj: "report",
        )
        assert isinstance(tracker.inspect(), str)

    def test_show_exists(self, patched_get_structure, monkeypatch):
        tracker = BaseTracker({"a": 1})
        assert hasattr(tracker, "show")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.show",
            lambda obj: None,
        )
        tracker.show()


class TestBaseTrackerShowDiff:
    def test_show_diff_updates_state(self, patched_get_structure, monkeypatch):
        new_state = {"_info_type": "PyDictObject *", "ma_used": 1}
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.get_structure",
            lambda obj: new_state,
        )
        tracker = BaseTracker({"a": 1})
        tracker._state = {"_info_type": "PyDictObject *", "ma_used": 0}
        tracker._show_diff()
        assert tracker.state == new_state

    def test_show_diff_sets_last_diff(self, patched_get_structure, monkeypatch):
        new_state = {"_info_type": "PyDictObject *", "ma_used": 1}
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.get_structure",
            lambda obj: new_state,
        )
        tracker = BaseTracker({"a": 1})
        tracker._state = {"_info_type": "PyDictObject *", "ma_used": 0}
        tracker._show_diff()
        assert isinstance(tracker._last_diff, dict)
        assert "values_changed" in tracker._last_diff

    def test_show_diff_prints(self, patched_get_structure, monkeypatch, capsys):
        new_state = {"_info_type": "PyDictObject *", "ma_used": 1}
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.get_structure",
            lambda obj: new_state,
        )
        tracker = BaseTracker({"a": 1})
        tracker._state = {"_info_type": "PyDictObject *", "ma_used": 0}
        tracker._show_diff()
        captured = capsys.readouterr()
        assert "Values changed:" in captured.out

    def test_show_diff_uses_compare_states(self, patched_get_structure, monkeypatch):
        calls = []

        def fake_compare_states(old, new, show_info=False):
            calls.append((old, new))
            return ("formatted", {"raw": True})

        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.compare_states",
            fake_compare_states,
        )
        new_state = {"_info_type": "PyDictObject *", "ma_used": 1}
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.get_structure",
            lambda obj: new_state,
        )
        tracker = BaseTracker({"a": 1})
        tracker._state = {"_info_type": "PyDictObject *", "ma_used": 0}
        tracker._show_diff()
        assert len(calls) == 1
        assert tracker._last_diff == {"raw": True}
