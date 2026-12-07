import pytest

from cpython_internals_inspector import get_structure


def test_get_structure_int_non_int_raises():
    with pytest.raises(TypeError):
        get_structure(range(3))
