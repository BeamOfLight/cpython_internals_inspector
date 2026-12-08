import pytest

import cpython_internals_inspector as cii


def test_get_structure_int_non_int_raises():
    with pytest.raises(TypeError):
        cii.get_structure(range(3))


def test_show_structure():
    cii.show_structure({})
