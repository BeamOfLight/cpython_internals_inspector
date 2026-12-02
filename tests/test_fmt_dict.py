import pytest

from typing import Any

from cpython_internals_inspector import fmt_dict


def test_entries_field_names_with_incorrect_value():
    with pytest.raises(RuntimeError):
        fmt_dict._entries_field_names("IncorrectValue")


def test_entry_row_with_incorrect_value():
    with pytest.raises(RuntimeError):
        fmt_dict._entry_row(1, {}, "IncorrectValue")
