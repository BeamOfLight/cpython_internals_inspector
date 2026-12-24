"""Unit-тесты для get_structure (dict)."""

from cpython_internals_inspector import get_structure


# ---------------------------------------------------------------------------
# Базовые проверки
# ---------------------------------------------------------------------------


def test_get_structure_returns_dict():
    d = {"a": 1, "b": 2}
    result = get_structure(d)
    assert isinstance(result, dict)


def test_get_structure_has_common_fields():
    d = {"a": 1}
    result = get_structure(d)
    for field in ("_info_repr", "_info_ptr", "_info_type", "_info_type_py"):
        assert field in result, f"missing field: {field}"


def test_get_structure_type_c():
    result = get_structure({"a": 1})
    assert result["_info_type"] == "PyDictObject *"


def test_get_structure_type_py():
    result = get_structure({"a": 1})
    assert result["_info_type_py"] == "dict"


def test_get_structure_repr():
    result = get_structure({"a": 1})
    assert result["_info_repr"] == "{'a': 1}"


def test_get_structure_ptr_is_int():
    result = get_structure({"a": 1})
    assert isinstance(result["_info_ptr"], int)


def test_get_structure_ma_used():
    d = {"a": 1, "b": 2, "c": 3}
    result = get_structure(d)
    assert result["ma_used"] == 3


def test_get_structure_empty_dict():
    result = get_structure({})
    assert result["ma_used"] == 0
    assert result["ma_keys"]["dk_nentries"] == 0


# ---------------------------------------------------------------------------
# ma_keys
# ---------------------------------------------------------------------------


def test_get_structure_ma_keys_has_required_fields():
    result = get_structure({"a": 1})
    keys = result["ma_keys"]
    for field in (
        "dk_refcnt",
        "_info_type__dk_refcnt",
        "dk_log2_size",
        "_info_type__dk_log2_size",
        "dk_log2_index_bytes",
        "_info_type__dk_log2_index_bytes",
        "dk_kind",
        "_info_type__dk_kind",
        "dk_version",
        "_info_type__dk_version",
        "dk_usable",
        "_info_type__dk_usable",
        "dk_nentries",
        "_info_type__dk_nentries",
        "_info__dk_kind",
        "dk_indices",
        "_info__dk_indices",
        "_info_ptr__dk_indices",
        "_info_type__dk_indices",
        "_info__dk_indices_elem_size",
        "_info__dk_indices_elem_type",
        "dk_entries",
        "_info_values__dk_entries",
    ):
        assert field in keys, f"missing field: {field}"


def test_get_structure_dk_kind_unicode():
    result = get_structure({"a": 1, "b": 2})
    assert result["ma_keys"]["dk_kind"] == 1
    assert result["ma_keys"]["_info__dk_kind"] == "UNICODE"


def test_get_structure_dk_kind_general():
    result = get_structure({1: 1, 2: 2})
    assert result["ma_keys"]["dk_kind"] == 0
    assert result["ma_keys"]["_info__dk_kind"] == "GENERAL"


def test_get_structure_dk_kind_split():
    class MyClass:
        def __init__(self):
            self.a = 1
            self.b = 2

    obj = MyClass()
    result = get_structure(obj.__dict__)
    assert result["ma_keys"]["dk_kind"] == 2
    assert result["ma_keys"]["_info__dk_kind"] == "SPLIT"


def test_get_structure_dk_indices_length():
    result = get_structure({"a": 1})
    keys = result["ma_keys"]
    dk_size = 1 << keys["dk_log2_size"]
    assert len(keys["dk_indices"]) == dk_size
    assert len(keys["_info__dk_indices"]) == dk_size


def test_get_structure_dk_indices_consistency():
    result = get_structure({"a": 1, "b": 2})
    keys = result["ma_keys"]
    nums = keys["dk_indices"]
    labels = keys["_info__dk_indices"]
    assert len(nums) == len(labels)
    for num, label in zip(nums, labels):
        if num == -1:
            assert label == "EMPTY"
        elif num == -2:
            assert label == "DUMMY"
        else:
            assert label == str(num)


def test_get_structure_dk_indices_elem_type():
    result = get_structure({"a": 1})
    keys = result["ma_keys"]
    assert keys["_info__dk_indices_elem_type"] in (
        "int8_t",
        "int16_t",
        "int32_t",
        "int64_t",
    )


def test_get_structure_dk_indices_ptr():
    result = get_structure({"a": 1})
    keys = result["ma_keys"]
    assert isinstance(keys["_info_ptr__dk_indices"], int)


# ---------------------------------------------------------------------------
# dk_entries и _info_values__dk_entries
# ---------------------------------------------------------------------------


def test_get_structure_dk_entries_general_has_hash():
    result = get_structure({1: 1})
    entries = result["ma_keys"]["dk_entries"]
    assert len(entries) == 5
    assert "me_hash" in entries[0]


def test_get_structure_dk_entries_unicode_no_hash():
    result = get_structure({"a": 1})
    entries = result["ma_keys"]["dk_entries"]
    assert len(entries) == 5
    assert "me_hash" not in entries[0]


def test_get_structure_dk_entries_only_addresses():
    result = get_structure({"a": 1, "b": 2})
    entries = result["ma_keys"]["dk_entries"]
    for entry in entries:
        if entry is not None:
            assert "key" not in entry
            assert "value" not in entry
            assert "me_key" in entry
            assert "me_value" in entry


def test_get_structure_info_values__dk_entries():
    result = get_structure({"a": 1, "b": 2})
    values = result["ma_keys"]["_info_values__dk_entries"]
    assert len(values) == 5
    assert values[0]["me_key"] == "a"
    assert values[0]["me_value"] == 1
    assert values[1]["me_key"] == "b"
    assert values[1]["me_value"] == 2


def test_get_structure_dk_entries_and_values_same_length():
    result = get_structure({"a": 1, "b": 2, "c": 3})
    keys = result["ma_keys"]
    assert len(keys["dk_entries"]) == len(keys["_info_values__dk_entries"])


def test_get_structure_dk_entries_elem_type_unicode():
    result = get_structure({"a": 1})
    assert (
        result["ma_keys"]["_info_item_struct__dk_entries"]["_info_type"]
        == "PyDictUnicodeEntry"
    )


def test_get_structure_dk_entries_elem_type_general():
    result = get_structure({1: 1})
    assert (
        result["ma_keys"]["_info_item_struct__dk_entries"]["_info_type"]
        == "PyDictKeyEntry"
    )


# ---------------------------------------------------------------------------
# ma_values
# ---------------------------------------------------------------------------


def test_get_structure_ma_values_none_for_combined():
    result = get_structure({"a": 1})
    assert result["ma_values"] is None
    assert result["_info_ptr__ma_values"] is None


def test_get_structure_ma_values_for_split():
    class MyClass:
        def __init__(self):
            self.a = 1
            self.b = 2

    obj = MyClass()
    result = get_structure(obj.__dict__)
    ma_values = result["ma_values"]
    assert ma_values is not None
    assert "values" in ma_values
    assert "_info_values__values" in ma_values
    assert "_info_type__values" in ma_values


def test_get_structure_ma_values_parallel_lists():
    class MyClass:
        def __init__(self):
            self.a = 1
            self.b = 2

    obj = MyClass()
    result = get_structure(obj.__dict__)
    ma_values = result["ma_values"]
    assert len(ma_values["values"]) == len(ma_values["_info_values__values"])


def test_get_structure_ma_values_values_are_addresses_or_none():
    class MyClass:
        def __init__(self):
            self.a = 1

    obj = MyClass()
    result = get_structure(obj.__dict__)
    ma_values = result["ma_values"]
    for ptr in ma_values["values"]:
        assert ptr is None or isinstance(ptr, int)


def test_get_structure_ma_values_info_values__are_real_values():
    class MyClass:
        def __init__(self):
            self.a = 1
            self.b = 2

    obj = MyClass()
    result = get_structure(obj.__dict__)
    ma_values = result["ma_values"]
    real_values = [v for v in ma_values["_info_values__values"] if v is not None]
    assert 1 in real_values
    assert 2 in real_values


def test_get_structure_ma_values_type_values():
    class MyClass:
        def __init__(self):
            self.a = 1

    obj = MyClass()
    result = get_structure(obj.__dict__)
    assert result["ma_values"]["_info_type__values"] == "PyObject *"


# ---------------------------------------------------------------------------
# Удаление и DKIX_DUMMY
# ---------------------------------------------------------------------------


def test_get_structure_after_deletion_has_dummy():
    d = {"a": 1, "b": 2, "c": 3}
    del d["b"]
    result = get_structure(d)
    keys = result["ma_keys"]
    assert -2 in keys["dk_indices"]
    assert "DUMMY" in keys["_info__dk_indices"]
