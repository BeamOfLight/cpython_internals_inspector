"""Unit-тесты для BaseTracker."""

import pytest

from cpython_internals_inspector.trackers.trk_base import BaseTracker


@pytest.fixture
def fake_structure():
    return {"type": "PyDictObject *", "ma_used": 0, "ma_keys": {}}


@pytest.fixture
def patched_get_structure(monkeypatch, fake_structure):
    monkeypatch.setattr(
        "cpython_internals_inspector.trackers.trk_base.get_structure",
        lambda obj: fake_structure,
    )


# ---------------------------------------------------------------------------
# Базовые методы: только наличие и тип результата
# ---------------------------------------------------------------------------


class TestBaseTrackerMethods:
    def test_get_object_returns_same_object(self, patched_get_structure):
        d = {"a": 1}
        tracker = BaseTracker(d)
        assert tracker.object is d

    def test_get_state_exists(self, patched_get_structure):
        tracker = BaseTracker({"a": 1})
        assert hasattr(tracker, "state")
        assert tracker.state is not None

    def test_get_object_exists(self, patched_get_structure):
        tracker = BaseTracker({"a": 1})
        assert hasattr(tracker, "object")
        assert tracker.object is not None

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

    def test_tracker_incorrect_type(self, patched_get_structure):
        with pytest.raises(TypeError):
            BaseTracker(1)


# ---------------------------------------------------------------------------
# _get_stripped_key
# ---------------------------------------------------------------------------


class TestGetStrippedKey:
    @pytest.mark.parametrize(
        "raw,expected",
        [
            ("root['ma_used']", "ma_used"),
            ("root['ma_keys']['dk_kind']", "ma_keys.dk_kind"),
            (
                "root['ma_keys']['dk_entries'][0]['me_value']",
                "ma_keys.dk_entries[0].me_value",
            ),
            ("root['ma_keys']['dk_indices'][5]", "ma_keys.dk_indices[5]"),
            ("root['ma_values']['values'][2]['ptr']", "ma_values.values[2].ptr"),
            ("root['a']", "a"),
            ("root['a']['b']['c']", "a.b.c"),
        ],
    )
    def test_strip_key(self, raw, expected):
        assert BaseTracker._get_stripped_key(raw) == expected


# ---------------------------------------------------------------------------
# _parse_last_diff
# ---------------------------------------------------------------------------


class TestParseLastDiff:
    def _tracker(self, patched_get_structure):
        return BaseTracker({"a": 1})

    def test_empty_diff(self, patched_get_structure):
        t = self._tracker(patched_get_structure)
        t._last_diff = {}
        assert t._parse_last_diff() == ""

    def test_values_changed(self, patched_get_structure):
        t = self._tracker(patched_get_structure)
        t._last_diff = {
            "values_changed": {
                "root['ma_used']": {"old_value": 1, "new_value": 2},
            },
        }
        result = t._parse_last_diff()
        assert "Values changed:" in result
        assert "ma_used" in result

    def test_type_changes(self, patched_get_structure):
        t = self._tracker(patched_get_structure)
        t._last_diff = {
            "type_changes": {
                "root['dk_kind']": {"old_value": 1, "new_value": "u"},
            },
        }
        assert "Values changed:" in t._parse_last_diff()

    def test_ptr_formatted_as_hex(self, patched_get_structure):
        t = self._tracker(patched_get_structure)
        t._last_diff = {
            "values_changed": {
                "root['ma_keys']['dk_entries'][0]['me_value']": {
                    "old_value": 0x1000,
                    "new_value": 0x2000,
                },
            },
        }
        result = t._parse_last_diff()
        assert "0x1000" in result
        assert "0x2000" in result

    def test_hash_formatted_as_hex(self, patched_get_structure):
        t = self._tracker(patched_get_structure)
        t._last_diff = {
            "values_changed": {
                "root['hash']": {"old_value": 0xDEADBEEF, "new_value": 0xCAFE},
            },
        }
        result = t._parse_last_diff()
        assert "0xdeadbeef" in result
        assert "0xcafe" in result

    def test_none_formatted_as_null(self, patched_get_structure):
        t = self._tracker(patched_get_structure)
        t._last_diff = {
            "values_changed": {
                "root['ma_values_ptr']": {"old_value": None, "new_value": 0x5000},
            },
        }
        assert "NULL" in t._parse_last_diff()

    def test_iterable_item_added(self, patched_get_structure):
        t = self._tracker(patched_get_structure)
        t._last_diff = {
            "iterable_item_added": {
                "root['dk_entries'][0]": {"key": "a"},
            },
        }
        assert "Iterable item added:" in t._parse_last_diff()

    def test_dictionary_item_added(self, patched_get_structure):
        t = self._tracker(patched_get_structure)
        t._last_diff = {"dictionary_item_added": ["root['new']"]}
        result = t._parse_last_diff()
        assert "Dictionary item added:" in result
        assert "new" in result

    def test_iterable_item_removed(self, patched_get_structure):
        t = self._tracker(patched_get_structure)
        t._last_diff = {
            "iterable_item_removed": {
                "root['dk_entries'][1]": {"key": "b"},
            },
        }
        assert "Iterable item removed:" in t._parse_last_diff()
