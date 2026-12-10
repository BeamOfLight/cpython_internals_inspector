import pytest
from prettytable import PrettyTable
from typing import Any
from cpython_internals_inspector import utils


@pytest.mark.parametrize(
    "text, expected_result",
    [
        ("a", "a"),
        ("abcde", "abcde"),
        ("abcdef", "ab..."),
    ],
)
def test_cut_long_str(text: str, expected_result: str):
    assert expected_result == utils._cut_long_str(text, max_length=5)


@pytest.mark.parametrize(
    "ptr, expected_result",
    [
        (None, "NULL"),
        (1, "0x1"),
        ("0xffff", "'0xffff'"),
    ],
)
def test_ptr_format(ptr: Any, expected_result: str):
    assert expected_result == utils._ptr_format(ptr)


# ---------------------------------------------------------------------------
# Базовые проверки
# ---------------------------------------------------------------------------


def test_returns_prettytable():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={},
    )
    assert isinstance(table, PrettyTable)


def test_title_is_set():
    table = utils.create_base_structure_table(
        title="MyTitle",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={},
    )
    assert "MyTitle" in str(table)


def test_field_names_are_fixed():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={},
    )
    assert list(table.field_names) == ["type", "field", "value", "comment"]


def test_alignment_is_left():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={},
    )
    assert table.align["type"] == "l"
    assert table.align["field"] == "l"
    assert table.align["value"] == "l"
    assert table.align["comment"] == "l"


# ---------------------------------------------------------------------------
# Пропуск полей
# ---------------------------------------------------------------------------


def test_skips_field_without_type():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 1},  # нет a_type
        fields=["a"],
        comments={},
    )
    assert len(table.rows) == 0


def test_skips_field_without_value():
    table = utils.create_base_structure_table(
        title="Test",
        src={"_info_type_a": "int"},  # нет a
        fields=["a"],
        comments={},
    )
    assert len(table.rows) == 0


def test_skips_missing_field_entirely():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a", "b"],  # b отсутствует
        comments={},
    )
    assert len(table.rows) == 1


def test_empty_fields_list():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=[],
        comments={},
    )
    assert len(table.rows) == 0


# ---------------------------------------------------------------------------
# Выбор значения: _ptr vs обычное
# ---------------------------------------------------------------------------


def test_uses_ptr_when_available():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 0x1234, "_info_type_a": "int", "_info_ptr_a": 0x5678},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    # value должно быть hex-форматом a_ptr, а не a
    assert row[2] == "0x5678"


def test_uses_value_when_no_ptr():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 42, "_info_type_a": "int"},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    assert row[2] == "42"


def test_uses_ptr_when_ptr_is_none():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 42, "_info_type_a": "int", "_info_ptr_a": None},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    # _ptr_format(None) → "NULL"
    assert row[2] == "NULL"


def test_uses_ptr_when_ptr_is_zero():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 42, "_info_type_a": "int", "_info_ptr_a": 0},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    assert row[2] == "0x0"


# ---------------------------------------------------------------------------
# Комментарии
# ---------------------------------------------------------------------------


def test_comment_is_set():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={"a": "my comment"},
    )
    row = table.rows[0]
    assert row[3] == "my comment"


def test_comment_is_empty_when_not_provided():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    assert row[3] == ""


def test_comment_for_unknown_field_is_ignored():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={"b": "unused"},
    )
    row = table.rows[0]
    assert row[3] == ""


# ---------------------------------------------------------------------------
# Порядок и типы
# ---------------------------------------------------------------------------


def test_row_order_matches_fields():
    table = utils.create_base_structure_table(
        title="Test",
        src={
            "a": 1,
            "_info_type_a": "int",
            "b": 2,
            "_info_type_b": "long",
            "c": 3,
            "_info_type_c": "short",
        },
        fields=["c", "a", "b"],
        comments={},
    )
    assert [row[1] for row in table.rows] == ["c", "a", "b"]


def test_type_is_taken_from_type_field():
    table = utils.create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "my_type"},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    assert row[0] == "my_type"


def test_multiple_fields():
    table = utils.create_base_structure_table(
        title="Test",
        src={
            "a": 1,
            "_info_type_a": "int",
            "b": 2,
            "_info_type_b": "long",
        },
        fields=["a", "b"],
        comments={"a": "comment_a", "b": "comment_b"},
    )
    assert len(table.rows) == 2
    assert table.rows[0][1] == "a"
    assert table.rows[0][3] == "comment_a"
    assert table.rows[1][1] == "b"
    assert table.rows[1][3] == "comment_b"


def test_hex_format_none_returns_empty_str():
    assert utils._hex_format(None) == ""


@pytest.mark.parametrize(
    "value",
    [
        "42",
        3.14,
        [1, 2],
        (1, 2),
        {"a": 1},
        b"bytes",
    ],
)
def test_hex_format_non_int_raises(value):
    with pytest.raises(ValueError):
        utils._hex_format(value)


def test_hex_format_bool_does_not_raise():
    """bool — подкласс int, поэтому не должен падать."""
    assert utils._hex_format(True) == "0x1"
    assert utils._hex_format(False) == "0x0"


def test_hex_format_error_message_contains_value():
    with pytest.raises(ValueError, match="An integer is expected"):
        utils._hex_format("not an int")


def test_hex_format_error_message_contains_type():
    with pytest.raises(ValueError, match="<class 'str'>"):
        utils._hex_format("not an int")


def test_hex_format_zero():
    assert utils._hex_format(0) == "0x0"


def test_hex_format_one():
    assert utils._hex_format(1) == "0x1"


def test_hex_format_small_int():
    assert utils._hex_format(255) == "0xff"


def test_hex_format_medium_int():
    assert utils._hex_format(0x1234) == "0x1234"


def test_hex_format_large_int():
    assert utils._hex_format(0xDEADBEEF) == "0xdeadbeef"


def test_hex_address_format_minus_one():
    assert utils._hex_address_format(-1) == "0xffffffffffffffff"


def test_hex_address_format_minus_two():
    assert utils._hex_address_format(-2) == "0xfffffffffffffffe"


def test_hex_address_format_negative():
    result = utils._hex_address_format(-0x1000)
    assert result.startswith("0x")
    assert result == "0xfffffffffffff000"


def test_hex_format_max_uint64():
    assert utils._hex_format(0xFFFFFFFFFFFFFFFF) == "0xffffffffffffffff"


def test_hex_address_format_beyond_uint64_masked():
    """Число больше 64 бит маскируется до младших 64 бит."""
    value = 0x1_0000_0000_0000_0000  # 2**64
    assert utils._hex_address_format(value) == "0x0"


def test_hex_address_format_beyond_uint64_with_low_bits():
    value = 0x1_0000_0000_0000_0001  # 2**64 + 1
    assert utils._hex_address_format(value) == "0x1"


def test_hex_address_format_error_message_contains_value():
    with pytest.raises(ValueError, match="An integer is expected"):
        utils._hex_address_format("not an int")


def test_hex_format_starts_with_0x():
    assert utils._hex_format(12345).startswith("0x")


def test_hex_format_uses_lowercase():
    result = utils._hex_format(0xABCDEF)
    assert result == "0xabcdef"
    assert result == result.lower()


def test_hex_format_no_leading_zeros():
    assert utils._hex_format(0x00000001) == "0x1"


def test_hex_format_no_uppercase_x():
    result = utils._hex_format(42)
    assert result[:2] == "0x"
    assert "0X" not in result


def test_hex_format_minus_one():
    assert utils._hex_format(-1) == "-0x1"


def test_hex_format_minus_two():
    assert utils._hex_format(-2) == "-0x2"


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------


def make_table(title: str, rows: list[tuple[str, str]]) -> PrettyTable:
    """Создать PrettyTable с двумя колонками type/field и заданными строками."""
    table = PrettyTable(title=title, field_names=("type", "field"))
    table.align = "l"
    for row in rows:
        table.add_row(row)
    return table


@pytest.fixture
def t1() -> PrettyTable:
    return make_table("t1", [("a", "b"), ("c", "d")])


@pytest.fixture
def t2() -> PrettyTable:
    return make_table("t2", [("e", "f")])


@pytest.fixture
def t3() -> PrettyTable:
    return make_table("t3", [("g", "h"), ("i", "j"), ("k", "l")])


# ---------------------------------------------------------------------------
# Базовые случаи
# ---------------------------------------------------------------------------


def test_join_tables_no_tables():
    assert utils.join_tables() == ""


def test_join_tables_single_table(t1):
    result = utils.join_tables(t1)
    assert result == str(t1)


def test_join_tables_two_tables(t1, t2):
    result = utils.join_tables(t1, t2)
    lines = result.split("\n")
    # Высота = max(высота t1, высота t2)
    expected_height = max(len(str(t1).split("\n")), len(str(t2).split("\n")))
    assert len(lines) == expected_height
    # Каждая строка содержит части обеих таблиц, разделённые " "
    for line in lines:
        assert " " in line


def test_join_tables_three_tables(t1, t2, t3):
    result = utils.join_tables(t1, t2, t3)
    lines = result.split("\n")
    expected_height = max(
        len(str(t1).split("\n")),
        len(str(t2).split("\n")),
        len(str(t3).split("\n")),
    )
    assert len(lines) == expected_height


# ---------------------------------------------------------------------------
# separator
# ---------------------------------------------------------------------------


def test_join_tables_custom_separator(t1, t2):
    result_default = utils.join_tables(t1, t2)
    result_custom = utils.join_tables(t1, t2, separator="  |  ")
    assert result_custom != result_default
    # В result_custom между таблицами должен быть "  |  "
    assert "  |  " in result_custom


def test_join_tables_empty_separator(t1, t2):
    result = utils.join_tables(t1, t2, separator="")
    lines = result.split("\n")
    # Без разделителя части таблиц склеены вплотную
    # Проверим, что длина каждой строки равна сумме ширин таблиц
    width1 = max(len(r) for r in str(t1).split("\n"))
    width2 = max(len(r) for r in str(t2).split("\n"))
    for line in lines:
        assert len(line) == width1 + width2


# ---------------------------------------------------------------------------
# offsets: базовые случаи
# ---------------------------------------------------------------------------


def test_join_tables_offsets_none(t1, t2):
    """offsets=None эквивалентно [0, 0]."""
    result_none = utils.join_tables(t1, t2)
    result_zeros = utils.join_tables(t1, t2, offsets=[0, 0])
    assert result_none == result_zeros


def test_join_tables_offsets_all_zero(t1, t2):
    result = utils.join_tables(t1, t2, offsets=[0, 0])
    assert result == utils.join_tables(t1, t2)


def test_join_tables_offsets_left(t1, t2):
    """offsets=[2, 0] — первая таблица сдвинута на 2 строки вниз."""
    result = utils.join_tables(t1, t2, offsets=[2, 0])
    lines = result.split("\n")
    # Высота = 2 + высота t1 (или высота t2, если она больше)
    height1 = len(str(t1).split("\n"))
    height2 = len(str(t2).split("\n"))
    assert len(lines) == max(2 + height1, height2)


def test_join_tables_offsets_right(t1, t2):
    """offsets=[0, 2] — вторая таблица сдвинута на 2 строки вниз."""
    result = utils.join_tables(t1, t2, offsets=[0, 2])
    lines = result.split("\n")
    height1 = len(str(t1).split("\n"))
    height2 = len(str(t2).split("\n"))
    assert len(lines) == max(height1, 2 + height2)


def test_join_tables_offsets_both(t1, t2):
    """offsets=[1, 1] — обе таблицы сдвинуты на 1 строку."""
    result = utils.join_tables(t1, t2, offsets=[1, 1])
    lines = result.split("\n")
    height1 = len(str(t1).split("\n"))
    height2 = len(str(t2).split("\n"))
    assert len(lines) == 1 + max(height1, height2)


def test_join_tables_offsets_three(t1, t2, t3):
    """offsets=[2, 0, 2] для трёх таблиц."""
    result = utils.join_tables(t1, t2, t3, offsets=[2, 0, 2])
    lines = result.split("\n")
    height1 = len(str(t1).split("\n"))
    height2 = len(str(t2).split("\n"))
    height3 = len(str(t3).split("\n"))
    assert len(lines) == max(2 + height1, height2, 2 + height3)


def test_join_tables_offsets_large(t1):
    """Большой сдвиг — таблица начинается с offset-й строки."""
    result = utils.join_tables(t1, offsets=[5])
    lines = result.split("\n")
    height = len(str(t1).split("\n"))
    assert len(lines) == 5 + height
    # Первые 5 строк — пустые (пробелы ширины таблицы)
    width = max(len(r) for r in str(t1).split("\n"))
    for i in range(5):
        assert lines[i] == " " * width


# ---------------------------------------------------------------------------
# offsets: ошибки
# ---------------------------------------------------------------------------


def test_join_tables_offsets_wrong_length(t1, t2):
    with pytest.raises(ValueError, match="must match number of tables"):
        utils.join_tables(t1, t2, offsets=[0])


def test_join_tables_offsets_too_long(t1):
    with pytest.raises(ValueError, match="must match number of tables"):
        utils.join_tables(t1, offsets=[0, 0])


def test_join_tables_offsets_negative(t1):
    with pytest.raises(ValueError, match="must be non-negative"):
        utils.join_tables(t1, offsets=[-1])


def test_join_tables_offsets_negative_mixed(t1, t2):
    with pytest.raises(ValueError, match="must be non-negative"):
        utils.join_tables(t1, t2, offsets=[0, -1])


# ---------------------------------------------------------------------------
# Выравнивание ширины
# ---------------------------------------------------------------------------


def test_join_tables_short_table_padded_with_own_width(t1, t2):
    """Короткая таблица дополняется пробелами своей ширины, а не чужой."""
    result = utils.join_tables(t1, t2)
    lines = result.split("\n")
    width1 = max(len(r) for r in str(t1).split("\n"))
    width2 = max(len(r) for r in str(t2).split("\n"))
    # Каждая строка должна иметь длину width1 + 1 (separator) + width2
    for line in lines:
        assert len(line) == width1 + 1 + width2


def test_join_tables_lines_same_length(t1, t2, t3):
    """Все строки результата имеют одинаковую длину."""
    result = utils.join_tables(t1, t2, t3)
    lines = result.split("\n")
    lengths = {len(line) for line in lines}
    assert len(lengths) == 1


def test_join_tables_empty_table():
    """Пустая PrettyTable (без строк) участвует в склейке."""
    t1 = make_table("t1", [("a", "b")])
    t2 = make_table("t2", [])
    result = utils.join_tables(t1, t2)
    assert result
    lines = result.split("\n")
    width1 = max(len(r) for r in str(t1).split("\n"))
    width2 = max(len(r) for r in str(t2).split("\n"))
    for line in lines:
        assert len(line) == width1 + 1 + width2


# ---------------------------------------------------------------------------
# Содержимое
# ---------------------------------------------------------------------------


def test_join_tables_contains_titles(t1, t2):
    result = utils.join_tables(t1, t2)
    assert "t1" in result
    assert "t2" in result


def test_join_tables_contains_all_values(t1, t2):
    result = utils.join_tables(t1, t2)
    for value in ("a", "b", "c", "d", "e", "f"):
        assert value in result


def test_join_tables_preserves_table_order(t1, t2, t3):
    """Порядок таблиц в выводе соответствует порядку аргументов."""
    result = utils.join_tables(t1, t2, t3)
    first_line = result.split("\n")[1]
    pos_t1 = first_line.find("t1")
    pos_t2 = first_line.find("t2")
    pos_t3 = first_line.find("t3")
    assert pos_t1 < pos_t2 < pos_t3


def test_join_tables_with_offsets_contains_all_values(t1, t2, t3):
    result = utils.join_tables(t1, t2, t3, offsets=[2, 0, 1])
    for value in ("a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l"):
        assert value in result


# ---------------------------------------------------------------------------
# Комбинации
# ---------------------------------------------------------------------------


def test_join_tables_offsets_and_separator(t1, t2):
    result = utils.join_tables(t1, t2, separator=" || ", offsets=[1, 0])
    assert " || " in result
    lines = result.split("\n")
    height1 = len(str(t1).split("\n"))
    height2 = len(str(t2).split("\n"))
    assert len(lines) == max(1 + height1, height2)


def test_join_tables_many_tables():
    """Много таблиц с разными offset."""
    tables = [make_table(f"t{i}", [("x", "y")]) for i in range(5)]
    offsets = [0, 1, 2, 1, 0]
    result = utils.join_tables(*tables, offsets=offsets)
    lines = result.split("\n")
    heights = [len(str(t).split("\n")) for t in tables]
    expected = max(h + o for h, o in zip(heights, offsets))
    assert len(lines) == expected
