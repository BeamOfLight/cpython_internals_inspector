import pytest

from typing import Any

from cpython_internals_inspector import utils


@pytest.mark.parametrize(
    "text, expected_result",
    [
        ('a', 'a'),
        ('abcde', 'abcde'),
        ('abcdef', 'ab...'),
    ],
)
def test_cut_long_str(text: str, expected_result: str):
    assert expected_result == utils._cut_long_str(text, max_length=5)


@pytest.mark.parametrize(
    "ptr, expected_result",
    [
        (None, 'NULL'),
        (1, '0x1'),
        ('0xffff',"'0xffff'"),
    ],
)
def test_ptr_format(ptr: Any, expected_result: str):
    assert expected_result == utils._ptr_format(ptr)
