"""Общие интеграционные тесты."""

import pytest
from cpython_internals_inspector import inspect


def test_inspect_unsupported_type():
    with pytest.raises(TypeError):
        inspect(range(3))


def test_inspect_unsupported_type_raises(mocker):
    class Weird:
        pass

    mocker.patch("cpython_internals_inspector.main.get_structure", return_value={})
    with pytest.raises(TypeError, match="Unsupported type: Weird"):
        inspect(Weird())
