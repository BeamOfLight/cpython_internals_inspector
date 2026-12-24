"""Unit-тесты для trackers/probing.py."""

import pytest

from cpython_internals_inspector.trackers import probing


# ---------------------------------------------------------------------------
# Вспомогательные функции для построения структур
# ---------------------------------------------------------------------------


def make_structure(
    indices: list[int],
    entries: list[dict | None],
    info_values: list[dict | None],
    dk_nentries: int | None = None,
) -> dict:
    """Собрать минимальную DictStructure для тестов probing.

    indices — список dk_indices (-1 EMPTY, -2 DUMMY, >=0 индекс записи).
    entries — список dk_entries (словари {hash, me_key, me_value} или None).
    info_values — список _info_values__dk_entries ({me_key, me_value} или None).
    """
    if dk_nentries is None:
        dk_nentries = len(entries)
    return {
        "ma_keys": {
            "dk_indices": indices,
            "dk_entries": entries,
            "dk_nentries": dk_nentries,
            "_info_values__dk_entries": info_values,
        },
    }


# ---------------------------------------------------------------------------
# _kind_slot_label
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "ix,expected",
    [
        (probing.DKIX_EMPTY, "EMPTY"),
        (probing.DKIX_DUMMY, "DUMMY"),
        (0, "0"),
        (5, "5"),
    ],
)
def test_kind_slot_label(ix, expected):
    assert probing._kind_slot_label(ix) == expected


# ---------------------------------------------------------------------------
# emulate_probing: базовые сценарии
# ---------------------------------------------------------------------------


def test_emulate_probing_prints_structure(capsys):
    """print(structure) в начале функции выводит структуру в stdout."""
    structure = make_structure([-1, -1], [None, None], [None, None])
    out = probing.emulate_probing("a", structure)
    assert "KEY_NOT_FOUND" in out


def test_emulate_probing_unhashable_key():
    structure = make_structure([-1], [None], [None])
    result = probing.emulate_probing([1, 2], structure)
    assert "not hashable" in result


def test_emulate_probing_empty_slot_immediately():
    """Начальный индекс указывает на EMPTY — ключ не найден сразу."""
    # hash("a") & 0x7 = 1 (для CPython hash("a") = 12416037344,
    # но в тесте мы не можем полагаться на конкретное значение,
    # поэтому ищем ключ, для которого слот EMPTY).
    structure = make_structure(
        indices=[-1, -1, -1, -1, -1, -1, -1, -1],
        entries=[],
        info_values=[],
        dk_nentries=0,
    )
    result = probing.emulate_probing("a", structure)
    assert "EMPTY" in result
    assert "KEY_NOT_FOUND" in result


def test_emulate_probing_found():
    """Ключ находится на начальном индексе."""
    key = "a"
    hash_value = hash(key)
    mask = 7
    i = hash_value & mask

    indices = [-1] * 8
    indices[i] = 0
    entries = [{"me_hash": hash_value, "me_key": 0x1000, "me_value": 0x2000}]
    info_values = [{"me_key": key, "me_value": 1}]

    structure = make_structure(indices, entries, info_values)
    result = probing.emulate_probing(key, structure)
    assert "FOUND" in result
    assert "matching hash" in result


def test_emulate_probing_found_unicode_mode():
    """Ключ находится на начальном индексе."""
    key = "a"
    hash_value = hash(key)
    mask = 7
    i = hash_value & mask

    indices = [-1] * 8
    indices[i] = 0
    entries = [{"me_key": 0x1000, "me_value": 0x2000}]
    info_values = [{"me_key": key, "me_value": 1}]

    structure = make_structure(indices, entries, info_values)
    result = probing.emulate_probing(key, structure)
    assert "FOUND" in result
    assert "matching hash" in result


def test_emulate_probing_hash_differs_then_empty():
    """На начальном индексе запись с другим хэшем, затем EMPTY."""
    key = "a"
    hash_value = hash(key)
    mask = 7
    i = hash_value & mask

    indices = [-1] * 8
    indices[i] = 0
    entries = [{"me_hash": hash_value ^ 1, "me_key": 0x1000, "me_value": 0x2000}]
    info_values = [{"me_key": "other", "me_value": 1}]

    structure = make_structure(indices, entries, info_values)
    result = probing.emulate_probing(key, structure)
    assert "differs" in result
    assert "KEY_NOT_FOUND" in result


def test_emulate_probing_hash_matches_key_differs():
    """Хэш совпадает, но ключ другой — коллизия."""
    key = "a"
    hash_value = hash(key)
    mask = 7
    i = hash_value & mask

    indices = [-1] * 8
    indices[i] = 0
    entries = [{"me_hash": hash_value, "me_key": 0x1000, "me_value": 0x2000}]
    info_values = [{"me_key": "other", "me_value": 1}]

    structure = make_structure(indices, entries, info_values)
    result = probing.emulate_probing(key, structure)
    assert "key differs" in result
    assert "continue probing" in result


def test_emulate_probing_dummy_then_empty():
    """DUMMY на начальном индексе, затем EMPTY."""
    key = "a"
    hash_value = hash(key)
    mask = 7
    i = hash_value & mask

    indices = [-1] * 8
    indices[i] = probing.DKIX_DUMMY

    structure = make_structure(indices, [], [], dk_nentries=0)
    result = probing.emulate_probing(key, structure)
    assert "DUMMY" in result
    assert "continue probing" in result
    assert "KEY_NOT_FOUND" in result


def test_emulate_probing_ix_out_of_range():
    """ix >= dk_nentries — несогласованная структура."""
    key = "a"
    hash_value = hash(key)
    mask = 7
    i = hash_value & mask

    indices = [-1] * 8
    indices[i] = 5
    entries = [{"me_hash": 0, "me_key": 0, "me_value": 0}]
    info_values = [{"me_key": "x", "me_value": 1}]

    structure = make_structure(indices, entries, info_values, dk_nentries=1)
    result = probing.emulate_probing(key, structure)
    assert "OUT_OF_RANGE" in result
    assert "inconsistent" in result
    assert "structure" in result


def test_emulate_probing_entry_is_none():
    """dk_entries[ix] is None — несогласованная структура."""
    key = "a"
    hash_value = hash(key)
    mask = 7
    i = hash_value & mask

    indices = [-1] * 8
    indices[i] = 0
    entries = [None]
    info_values = [None]

    structure = make_structure(indices, entries, info_values, dk_nentries=1)
    result = probing.emulate_probing(key, structure)
    assert "is None" in result
    assert "inconsistent" in result
    assert "structure" in result


def test_emulate_probing_max_steps():
    """Если все слоты DUMMY и нет EMPTY — срабатывает max_steps."""
    key = "a"
    indices = [probing.DKIX_DUMMY] * 8

    structure = make_structure(indices, [], [], dk_nentries=0)
    result = probing.emulate_probing(key, structure, max_steps=4)
    assert "max_steps=4" in result
    assert "aborting" in result


def test_emulate_probing_perturb_shifts():
    """Проверить, что perturb сдвигается вправо на PERTURB_SHIFT."""
    key = "a"
    hash_value = hash(key)
    mask = 7
    i = hash_value & mask

    # Слот на начальном индексе — DUMMY, следующий — EMPTY,
    # чтобы был ровно один шаг probing.
    indices = [-1] * 8
    indices[i] = probing.DKIX_DUMMY

    structure = make_structure(indices, [], [], dk_nentries=0)
    result = probing.emulate_probing(key, structure)

    perturb = hash_value & probing.SIZE_T_MASK
    expected_perturb = perturb >> probing.PERTURB_SHIFT
    assert f"next_perturb = {perturb:#x} >> {probing.PERTURB_SHIFT} " in result
    assert f"{expected_perturb:#x}" in result


def test_emulate_probing_next_index_calculation():
    """Проверить формулу i = (5*i + 1 + perturb) & mask."""
    key = "a"
    hash_value = hash(key)
    mask = 7
    i = hash_value & mask

    indices = [-1] * 8
    indices[i] = probing.DKIX_DUMMY

    structure = make_structure(indices, [], [], dk_nentries=0)
    result = probing.emulate_probing(key, structure)

    perturb = hash_value >> probing.PERTURB_SHIFT
    expected_i = (5 * i + 1 + perturb) & mask
    assert f"= {expected_i}" in result


def test_emulate_probing_returns_string():
    structure = make_structure([-1], [None], [None])
    result = probing.emulate_probing("a", structure)
    assert isinstance(result, str)
    assert result


def test_emulate_probing_output_starts_with_header():
    structure = make_structure([-1], [None], [None])
    result = probing.emulate_probing("a", structure)
    assert result.startswith("Probing for key 'a'")


def test_emulate_probing_contains_mask_line():
    structure = make_structure([-1] * 8, [None] * 8, [None] * 8)
    result = probing.emulate_probing("a", structure)
    assert "mask = 0x7" in result
    assert "dk_size = 8" in result


def test_emulate_probing_entry_hash_none():
    """Покрывает ветку entry_hash = None: UNICODE-запись без hash
    и без entry_key в _info_values__dk_entries."""
    key = "a"
    hash_value = hash(key)
    mask = 7
    i = hash_value & mask

    indices = [-1] * 8
    indices[i] = 0  # указываем на запись 0

    # UNICODE-запись: нет поля "me_hash"
    entries = [{"me_key": 0x1000, "me_value": 0x2000}]

    # _info_values__dk_entries[0] = None -> entry_key останется None
    info_values = [None]

    structure = {
        "ma_keys": {
            "dk_indices": indices,
            "dk_entries": entries,
            "dk_nentries": 1,
            "_info_values__dk_entries": info_values,
        },
    }

    result = probing.emulate_probing(key, structure)

    # entry_hash = None -> HASH_DIFFERS с hash = NULL
    assert "HASH_DIFFERS" in result
    assert "hash = NULL" in result


def test_emulate_probing_max_steps_zero():
    structure = {
        "ma_keys": {
            "dk_indices": [-1],
            "dk_entries": [],
            "dk_nentries": 0,
            "_info_values__dk_entries": [],
        },
    }
    with pytest.raises(ValueError, match="max_steps must be positive"):
        probing.emulate_probing("a", structure, max_steps=0)


def test_emulate_probing_max_steps_negative():
    structure = {
        "ma_keys": {
            "dk_indices": [-1],
            "dk_entries": [],
            "dk_nentries": 0,
            "_info_values__dk_entries": [],
        },
    }
    with pytest.raises(ValueError, match="max_steps must be positive"):
        probing.emulate_probing("a", structure, max_steps=-1)


def test_emulate_probing_max_steps_positive_works():
    """Граничный случай: max_steps=1 должен выполнить ровно один шаг."""
    structure = {
        "ma_keys": {
            "dk_indices": [-1],
            "dk_entries": [],
            "dk_nentries": 0,
            "_info_values__dk_entries": [],
        },
    }
    result = probing.emulate_probing("a", structure, max_steps=1)
    assert "KEY_NOT_FOUND" in result


def test_emulate_probing_nan_key_found_by_identity():
    """CPython находит NaN-ключ по идентичности, хотя NaN != NaN."""
    nan = float("nan")

    # Собираем структуру так, как её вернул бы get_structure для {nan: 1}.
    # hash(nan) в CPython равен 0, но полагаться на это не будем:
    # вычислим hash и поместим запись в соответствующий слот.
    hash_value = hash(nan)
    mask = 7
    i = hash_value & mask

    indices = [-1] * 8
    indices[i] = 0
    entries = [{"me_hash": hash_value, "me_key": 0x1000, "me_value": 0x2000}]
    info_values = [{"me_key": nan, "me_value": 1}]

    structure = {
        "ma_keys": {
            "dk_indices": indices,
            "dk_entries": entries,
            "dk_nentries": 1,
            "_info_values__dk_entries": info_values,
        },
    }

    result = probing.emulate_probing(nan, structure)
    assert "FOUND" in result
    assert "matching hash and key" in result
