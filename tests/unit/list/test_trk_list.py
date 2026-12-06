"""Unit-тесты для ListTracker."""

import pytest

from cpython_internals_inspector.trackers.trk_list import ListTracker


@pytest.fixture
def patched_get_structure(monkeypatch):
    monkeypatch.setattr(
        "cpython_internals_inspector.trackers.trk_base.get_structure",
        lambda obj: {"type": "PyListObject *", "ob_size": 0},
    )


class TestListTrackerOperations:
    def test_append_updates_list(self, patched_get_structure):
        lst = [1, 2]
        tracker = ListTracker(lst)
        tracker.append(3)
        assert lst == [1, 2, 3]

    def test_append_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1])
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.append(2)
        assert calls == [1]

    def test_extend_updates_list(self, patched_get_structure):
        lst = [1]
        tracker = ListTracker(lst)
        tracker.extend([2, 3])
        assert lst == [1, 2, 3]

    def test_extend_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1])
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.extend([2, 3])
        assert calls == [1]

    def test_insert_updates_list(self, patched_get_structure):
        lst = [1, 3]
        tracker = ListTracker(lst)
        tracker.insert(1, 2)
        assert lst == [1, 2, 3]

    def test_insert_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1, 3])
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.insert(1, 2)
        assert calls == [1]

    def test_remove_updates_list(self, patched_get_structure):
        lst = [1, 2, 3]
        tracker = ListTracker(lst)
        tracker.remove(2)
        assert lst == [1, 3]

    def test_remove_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1, 2])
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.remove(1)
        assert calls == [1]

    def test_pop_returns_element(self, patched_get_structure):
        tracker = ListTracker([1, 2, 3])
        assert tracker.pop() == 3
        assert tracker.get_object() == [1, 2]

    def test_pop_with_index(self, patched_get_structure):
        tracker = ListTracker([1, 2, 3])
        assert tracker.pop(0) == 1

    def test_pop_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1, 2])
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.pop()
        assert calls == [1]

    def test_clear_updates_list(self, patched_get_structure):
        lst = [1, 2]
        tracker = ListTracker(lst)
        tracker.clear()
        assert lst == []

    def test_clear_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1, 2])
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.clear()
        assert calls == [1]

    def test_setitem_updates_list(self, patched_get_structure):
        lst = [1, 2, 3]
        tracker = ListTracker(lst)
        tracker[1] = 20
        assert lst == [1, 20, 3]

    def test_setitem_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1, 2, 3])
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker[1] = 20
        assert calls == [1]

    def test_setitem_slice_updates_list(self, patched_get_structure):
        lst = [1, 2, 3, 4]
        tracker = ListTracker(lst)
        tracker[1:3] = [20, 30]
        assert lst == [1, 20, 30, 4]

    def test_delitem_updates_list(self, patched_get_structure):
        lst = [1, 2, 3]
        tracker = ListTracker(lst)
        del tracker[1]
        assert lst == [1, 3]

    def test_delitem_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1, 2, 3])
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        del tracker[1]
        assert calls == [1]

    def test_delitem_slice_updates_list(self, patched_get_structure):
        lst = [1, 2, 3, 4]
        tracker = ListTracker(lst)
        del tracker[1:3]
        assert lst == [1, 4]

    def test_sort_updates_list(self, patched_get_structure):
        lst = [3, 1, 2]
        tracker = ListTracker(lst)
        tracker.sort()
        assert lst == [1, 2, 3]

    def test_sort_with_key(self, patched_get_structure):
        lst = ["bbb", "a", "cc"]
        tracker = ListTracker(lst)
        tracker.sort(key=len)
        assert lst == ["a", "cc", "bbb"]

    def test_sort_with_reverse(self, patched_get_structure):
        lst = [1, 3, 2]
        tracker = ListTracker(lst)
        tracker.sort(reverse=True)
        assert lst == [3, 2, 1]

    def test_sort_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([3, 1, 2])
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.sort()
        assert calls == [1]

    def test_reverse_updates_list(self, patched_get_structure):
        lst = [1, 2, 3]
        tracker = ListTracker(lst)
        tracker.reverse()
        assert lst == [3, 2, 1]

    def test_reverse_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1, 2, 3])
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.reverse()
        assert calls == [1]


class TestListTrackerDelegation:
    def test_get_state_exists(self, patched_get_structure):
        tracker = ListTracker([1])
        assert hasattr(tracker, "get_state")
        assert tracker.get_state() is not None

    def test_inspect_exists(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1])
        assert hasattr(tracker, "inspect")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.inspect",
            lambda obj: "report",
        )
        assert isinstance(tracker.inspect(), str)

    def test_show_exists(self, patched_get_structure, monkeypatch):
        tracker = ListTracker([1])
        assert hasattr(tracker, "show")
        monkeypatch.setattr(
            "cpython_internals_inspector.trackers.trk_base.show",
            lambda obj: None,
        )
        tracker.show()
