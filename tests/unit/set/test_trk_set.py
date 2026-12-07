"""Unit-тесты для SetTracker."""

import pytest

from cpython_internals_inspector.trackers.trk_set import SetTracker


@pytest.fixture
def patched_get_structure(monkeypatch):
    monkeypatch.setattr(
        "cpython_internals_inspector.trackers.trk_base.get_structure",
        lambda obj: {"type": "PySetObject *", "used": 0},
    )


# ---------------------------------------------------------------------------
# add
# ---------------------------------------------------------------------------


class TestSetTrackerAdd:
    def test_add_updates_set(self, patched_get_structure):
        s = {1, 2}
        tracker = SetTracker(s)
        tracker.add(3)
        assert s == {1, 2, 3}

    def test_add_existing_does_not_change_set(self, patched_get_structure):
        s = {1, 2}
        tracker = SetTracker(s)
        tracker.add(1)
        assert s == {1, 2}

    def test_add_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.add(2)
        assert calls == [1]


# ---------------------------------------------------------------------------
# remove
# ---------------------------------------------------------------------------


class TestSetTrackerRemove:
    def test_remove_updates_set(self, patched_get_structure):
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

    def test_remove_missing_raises(self, patched_get_structure):
        tracker = SetTracker({1})
        with pytest.raises(KeyError):
            tracker.remove(99)


# ---------------------------------------------------------------------------
# discard
# ---------------------------------------------------------------------------


class TestSetTrackerDiscard:
    def test_discard_existing_removes(self, patched_get_structure):
        s = {1, 2}
        tracker = SetTracker(s)
        tracker.discard(1)
        assert s == {2}

    def test_discard_missing_does_not_raise(self, patched_get_structure):
        s = {1}
        tracker = SetTracker(s)
        tracker.discard(99)
        assert s == {1}

    def test_discard_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.discard(1)
        assert calls == [1]

    def test_discard_missing_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.discard(99)
        assert calls == [1]


# ---------------------------------------------------------------------------
# pop
# ---------------------------------------------------------------------------


class TestSetTrackerPop:
    def test_pop_returns_element(self, patched_get_structure):
        tracker = SetTracker({1})
        assert tracker.pop() == 1
        assert tracker.get_object() == set()

    def test_pop_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.pop()
        assert calls == [1]

    def test_pop_empty_raises(self, patched_get_structure):
        tracker = SetTracker(set())
        with pytest.raises(KeyError):
            tracker.pop()


# ---------------------------------------------------------------------------
# clear
# ---------------------------------------------------------------------------


class TestSetTrackerClear:
    def test_clear_updates_set(self, patched_get_structure):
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


# ---------------------------------------------------------------------------
# update
# ---------------------------------------------------------------------------


class TestSetTrackerUpdate:
    def test_update_with_iterable(self, patched_get_structure):
        s = {1}
        tracker = SetTracker(s)
        tracker.update([2, 3])
        assert s == {1, 2, 3}

    def test_update_with_multiple_iterables(self, patched_get_structure):
        s = {1}
        tracker = SetTracker(s)
        tracker.update([2], [3], (4,))
        assert s == {1, 2, 3, 4}

    def test_update_no_args(self, patched_get_structure):
        s = {1}
        tracker = SetTracker(s)
        tracker.update()
        assert s == {1}

    def test_update_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = SetTracker({1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.update([2])
        assert calls == [1]


# ---------------------------------------------------------------------------
# intersection_update
# ---------------------------------------------------------------------------


class TestSetTrackerIntersectionUpdate:
    def test_intersection_update_single(self, patched_get_structure):
        s = {1, 2, 3}
        tracker = SetTracker(s)
        tracker.intersection_update({2, 3, 4})
        assert s == {2, 3}

    def test_intersection_update_multiple(self, patched_get_structure):
        s = {1, 2, 3, 4}
        tracker = SetTracker(s)
        tracker.intersection_update({1, 2, 3}, {2, 3})
        assert s == {2, 3}

    def test_intersection_update_calls_show_diff(
        self, patched_get_structure, monkeypatch
    ):
        tracker = SetTracker({1, 2})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.intersection_update({2})
        assert calls == [1]


# ---------------------------------------------------------------------------
# difference_update
# ---------------------------------------------------------------------------


class TestSetTrackerDifferenceUpdate:
    def test_difference_update_single(self, patched_get_structure):
        s = {1, 2, 3}
        tracker = SetTracker(s)
        tracker.difference_update({2})
        assert s == {1, 3}

    def test_difference_update_multiple(self, patched_get_structure):
        s = {1, 2, 3, 4}
        tracker = SetTracker(s)
        tracker.difference_update({1}, {3})
        assert s == {2, 4}

    def test_difference_update_calls_show_diff(
        self, patched_get_structure, monkeypatch
    ):
        tracker = SetTracker({1, 2})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.difference_update({1})
        assert calls == [1]


# ---------------------------------------------------------------------------
# symmetric_difference_update
# ---------------------------------------------------------------------------


class TestSetTrackerSymmetricDifferenceUpdate:
    def test_symmetric_difference_update(self, patched_get_structure):
        s = {1, 2, 3}
        tracker = SetTracker(s)
        tracker.symmetric_difference_update({2, 3, 4})
        assert s == {1, 4}

    def test_symmetric_difference_update_disjoint(self, patched_get_structure):
        s = {1, 2}
        tracker = SetTracker(s)
        tracker.symmetric_difference_update({3, 4})
        assert s == {1, 2, 3, 4}

    def test_symmetric_difference_update_empty(self, patched_get_structure):
        s = {1, 2}
        tracker = SetTracker(s)
        tracker.symmetric_difference_update(set())
        assert s == {1, 2}

    def test_symmetric_difference_update_calls_show_diff(
        self, patched_get_structure, monkeypatch
    ):
        tracker = SetTracker({1, 2})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.symmetric_difference_update({2})
        assert calls == [1]


# ---------------------------------------------------------------------------
# Делегирование
# ---------------------------------------------------------------------------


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
