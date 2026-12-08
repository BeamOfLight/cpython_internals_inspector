"""Unit-тесты для trackers/diff.py."""

import pytest

from cpython_internals_inspector.trackers.diff import (
    compare_states,
    format_changed_row,
    format_dict_item,
    format_diff,
    format_diff_value,
    format_plain_item,
    get_stripped_key,
)


# ---------------------------------------------------------------------------
# get_stripped_key
# ---------------------------------------------------------------------------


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
def test_get_stripped_key(raw, expected):
    assert get_stripped_key(raw) == expected


def test_get_stripped_key_does_not_modify_original():
    raw = "root['a']['b']"
    get_stripped_key(raw)
    assert raw == "root['a']['b']"


# ---------------------------------------------------------------------------
# format_diff_value
# ---------------------------------------------------------------------------


def test_format_diff_value_none():
    assert format_diff_value("ma_used", None) == "NULL"


def test_format_diff_value_ptr_suffix():
    assert format_diff_value("ma_values_ptr", 0x5000) == "0x5000"


def test_format_diff_value_hash_suffix():
    assert format_diff_value("hash", 0xDEADBEEF) == "0xdeadbeef"


def test_format_diff_value_me_value_suffix():
    assert format_diff_value("dk_entries[0].me_value", 0x1000) == "0x1000"


def test_format_diff_value_plain():
    assert format_diff_value("ma_used", 42) == "42"


def test_format_diff_value_str():
    assert format_diff_value("dk_kind", "UNICODE") == "UNICODE"


# ---------------------------------------------------------------------------
# format_changed_row
# ---------------------------------------------------------------------------


def test_format_changed_row():
    key = "root['ma_used']"
    data = {"old_value": 1, "new_value": 2}
    row = format_changed_row(key, data)
    assert "ma_used" in row
    assert "1" in row
    assert "2" in row
    assert "=>" in row


def test_format_changed_row_none():
    key = "root['ma_values_ptr']"
    data = {"old_value": None, "new_value": 0x5000}
    row = format_changed_row(key, data)
    assert "NULL" in row
    assert "0x5000" in row


def test_format_changed_row_ptr_suffix():
    key = "root['ma_keys']['dk_entries'][0]['me_value']"
    data = {"old_value": 0x1000, "new_value": 0x2000}
    row = format_changed_row(key, data)
    assert "0x1000" in row
    assert "0x2000" in row


# ---------------------------------------------------------------------------
# format_dict_item
# ---------------------------------------------------------------------------


def test_format_dict_item():
    key = "root['dk_entries'][0]"
    data = {"key": "a"}
    row = format_dict_item(key, data)
    assert "dk_entries[0]" in row
    assert "key" in row


def test_format_dict_item_str():
    key = "root['dk_entries'][0]"
    row = format_dict_item(key, "some data")
    assert "dk_entries[0]" in row
    assert "some data" in row


# ---------------------------------------------------------------------------
# format_plain_item
# ---------------------------------------------------------------------------


def test_format_plain_item():
    row = format_plain_item("root['new_field']")
    assert "new_field" in row


def test_format_plain_item_nested():
    row = format_plain_item("root['ma_keys']['new_field']")
    assert "ma_keys.new_field" in row


# ---------------------------------------------------------------------------
# format_diff
# ---------------------------------------------------------------------------


def test_format_diff_empty():
    assert format_diff({}) == ""


def test_format_diff_values_changed():
    diff = {
        "values_changed": {
            "root['ma_used']": {"old_value": 1, "new_value": 2},
        },
    }
    result = format_diff(diff)
    assert "Values changed:" in result
    assert "ma_used" in result


def test_format_diff_type_changes():
    diff = {
        "type_changes": {
            "root['dk_kind']": {"old_value": 1, "new_value": "u"},
        },
    }
    result = format_diff(diff)
    assert "Values changed:" in result
    assert "dk_kind" in result


def test_format_diff_values_changed_and_type_changes():
    diff = {
        "values_changed": {
            "root['ma_used']": {"old_value": 1, "new_value": 2},
        },
        "type_changes": {
            "root['dk_kind']": {"old_value": 1, "new_value": "u"},
        },
    }
    result = format_diff(diff)
    assert "Values changed:" in result
    assert "ma_used" in result
    assert "dk_kind" in result


def test_format_diff_iterable_item_added():
    diff = {
        "iterable_item_added": {
            "root['dk_entries'][0]": {"key": "a"},
        },
    }
    result = format_diff(diff)
    assert "Iterable item added:" in result
    assert "dk_entries[0]" in result


def test_format_diff_iterable_item_removed():
    diff = {
        "iterable_item_removed": {
            "root['dk_entries'][1]": {"key": "b"},
        },
    }
    result = format_diff(diff)
    assert "Iterable item removed:" in result
    assert "dk_entries[1]" in result


def test_format_diff_dictionary_item_added():
    diff = {
        "dictionary_item_added": ["root['new_field']"],
    }
    result = format_diff(diff)
    assert "Dictionary item added:" in result
    assert "new_field" in result


def test_format_diff_multiple_sections():
    diff = {
        "values_changed": {
            "root['ma_used']": {"old_value": 1, "new_value": 2},
        },
        "dictionary_item_added": ["root['new']"],
        "iterable_item_added": {"root['dk_entries'][0]": {"key": "a"}},
    }
    result = format_diff(diff)
    assert "Values changed:" in result
    assert "Dictionary item added:" in result
    assert "Iterable item added:" in result


def test_format_diff_section_order():
    """Секции идут в фиксированном порядке: values, iterable added, dict added, iterable removed."""
    diff = {
        "iterable_item_removed": {"root['x']": {}},
        "dictionary_item_added": ["root['y']"],
        "iterable_item_added": {"root['z']": {}},
        "values_changed": {"root['a']": {"old_value": 1, "new_value": 2}},
    }
    result = format_diff(diff)
    pos_values = result.index("Values changed:")
    pos_iter_added = result.index("Iterable item added:")
    pos_dict_added = result.index("Dictionary item added:")
    pos_iter_removed = result.index("Iterable item removed:")
    assert pos_values < pos_iter_added < pos_dict_added < pos_iter_removed


# ---------------------------------------------------------------------------
# compare_states
# ---------------------------------------------------------------------------


def test_compare_states_identical():
    formatted, raw = compare_states({"a": 1}, {"a": 1})
    assert formatted == ""
    assert raw == {}


def test_compare_states_changed():
    formatted, raw = compare_states({"a": 1}, {"a": 2})
    assert "Values changed:" in formatted
    assert "values_changed" in raw


def test_compare_states_added():
    formatted, raw = compare_states({"a": 1}, {"a": 1, "b": 2})
    assert "Dictionary item added:" in formatted
    assert "dictionary_item_added" in raw


def test_compare_states_removed():
    formatted, raw = compare_states({"a": 1, "b": 2}, {"a": 1})
    assert "Dictionary item removed:" in formatted or "dictionary_item_removed" in raw


def test_compare_states_returns_tuple():
    result = compare_states({"a": 1}, {"a": 2})
    assert isinstance(result, tuple)
    assert len(result) == 2
    assert isinstance(result[0], str)
    assert isinstance(result[1], dict)
