"""Unit-тесты для DictTracker."""

import pytest

from cpython_internals_inspector.trackers.trk_dict import DictTracker


@pytest.fixture
def patched_get_structure(monkeypatch):
    monkeypatch.setattr(
        "cpython_internals_inspector.trackers.trk_base.get_structure",
        lambda obj: {
            "_info_ptr": 130656814365824,
            "_info_ptr__ma_keys": 11188160,
            "_info_ptr__ma_values": None,
            "_info_repr": "{}",
            "_info_type": "PyDictObject *",
            "_info_type__ma_keys": "PyDictKeysObject *",
            "_info_type__ma_used": "Py_ssize_t",
            "_info_type__ma_values": "PyDictValues *",
            "_info_type_py": "dict",
            "ma_keys": {
                "_info__dk_indices": ["EMPTY"],
                "_info__dk_indices_elem_size": 8,
                "_info__dk_indices_elem_type": "int64_t",
                "_info__dk_kind": "UNICODE",
                "_info_ptr__dk_indices": 11188192,
                "_info_type__dk_indices": "char[]",
                "_info_type__dk_kind": "uint8_t",
                "_info_type__dk_log2_index_bytes": "uint8_t",
                "_info_type__dk_log2_size": "uint8_t",
                "_info_type__dk_nentries": "Py_ssize_t",
                "_info_type__dk_refcnt": "Py_ssize_t",
                "_info_type__dk_usable": "Py_ssize_t",
                "_info_type__dk_version": "uint32_t",
                "_info_values__dk_entries": [],
                "dk_entries": [],
                "dk_indices": [-1],
                "dk_kind": 1,
                "dk_log2_index_bytes": 3,
                "dk_log2_size": 0,
                "dk_nentries": 0,
                "dk_refcnt": -9223372036854775808,
                "dk_usable": 0,
                "dk_version": 1,
                "_info_item_struct__dk_entries": {
                    "_info_type": "PyDictKeyEntry",
                    "_info_tsize": 24,
                    "_info_type_me_hash": "Py_hash_t",
                    "_info_tsize__me_hash": 8,
                    "_info_type__me_key": "PyObject *",
                    "_info_tsize__me_key": 8,
                    "_info_type__me_value": "PyObject *",
                    "_info_tsize__me_value": 8,
                },
            },
            "ma_used": 0,
            "ma_values": None,
        },
    )


class TestDictTrackerOperations:
    def test_getitem(self, patched_get_structure):
        tracker = DictTracker({"a": 1})
        assert tracker["a"] == 1

    def test_getitem_missing_key(self, patched_get_structure):
        tracker = DictTracker({"a": 1})
        assert tracker["b"] is None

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

    def test_pop_returns_default_value(self, patched_get_structure):
        tracker = DictTracker({"a": 1, "b": 2})
        assert tracker.pop("c", "default") == "default"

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
        assert hasattr(tracker, "state")
        assert tracker.state is not None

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


# ---------------------------------------------------------------------------
# setdefault
# ---------------------------------------------------------------------------


class TestDictTrackerSetdefault:
    def test_setdefault_new_key_inserts(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        assert tracker.setdefault("b", 2) == 2
        assert d == {"a": 1, "b": 2}

    def test_setdefault_new_key_without_default(self, patched_get_structure):
        d = {}
        tracker = DictTracker(d)
        assert tracker.setdefault("a") is None
        assert d == {"a": None}

    def test_setdefault_existing_key_returns_old(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        assert tracker.setdefault("a", 99) == 1
        assert d == {"a": 1}

    def test_setdefault_existing_key_does_not_change_value(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        tracker.setdefault("a", 99)
        assert d["a"] == 1

    def test_setdefault_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = DictTracker({"a": 1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.setdefault("b", 2)
        assert calls == [1]

    def test_setdefault_existing_key_calls_show_diff(
        self, patched_get_structure, monkeypatch
    ):
        tracker = DictTracker({"a": 1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.setdefault("a", 99)
        assert calls == [1]

    def test_setdefault_with_none_default(self, patched_get_structure):
        d = {}
        tracker = DictTracker(d)
        assert tracker.setdefault("a", None) is None
        assert d == {"a": None}

    def test_setdefault_returns_existing_none(self, patched_get_structure):
        d = {"a": None}
        tracker = DictTracker(d)
        assert tracker.setdefault("a", 42) is None
        assert d == {"a": None}


# ---------------------------------------------------------------------------
# update
# ---------------------------------------------------------------------------


class TestDictTrackerUpdate:
    def test_update_with_dict(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        tracker.update({"b": 2, "c": 3})
        assert d == {"a": 1, "b": 2, "c": 3}

    def test_update_with_kwargs(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        tracker.update(b=2, c=3)
        assert d == {"a": 1, "b": 2, "c": 3}

    def test_update_with_dict_and_kwargs(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        tracker.update({"b": 2}, c=3)
        assert d == {"a": 1, "b": 2, "c": 3}

    def test_update_with_iterable_of_pairs(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        tracker.update([("b", 2), ("c", 3)])
        assert d == {"a": 1, "b": 2, "c": 3}

    def test_update_overwrites_existing(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        tracker.update({"a": 10})
        assert d == {"a": 10}

    def test_update_empty(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        tracker.update({})
        assert d == {"a": 1}

    def test_update_no_args(self, patched_get_structure):
        d = {"a": 1}
        tracker = DictTracker(d)
        tracker.update()
        assert d == {"a": 1}

    def test_update_calls_show_diff(self, patched_get_structure, monkeypatch):
        tracker = DictTracker({"a": 1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.update({"b": 2})
        assert calls == [1]

    def test_update_empty_still_calls_show_diff(
        self, patched_get_structure, monkeypatch
    ):
        tracker = DictTracker({"a": 1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.update({})
        assert calls == [1]

    def test_update_with_kwargs_calls_show_diff(
        self, patched_get_structure, monkeypatch
    ):
        tracker = DictTracker({"a": 1})
        calls = []
        monkeypatch.setattr(tracker, "_show_diff", lambda: calls.append(1))
        tracker.update(b=2, c=3)
        assert calls == [1]
