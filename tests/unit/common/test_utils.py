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
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={},
    )
    assert isinstance(table, PrettyTable)


def test_title_is_set():
    table = utils._create_base_structure_table(
        title="MyTitle",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={},
    )
    assert "MyTitle" in str(table)


def test_field_names_with_comments_are_fixed():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={"a": "comment for a"},
    )
    assert list(table.field_names) == ["field", "type", "size", "value", "comment"]


def test_field_names_without_comments_are_fixed():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={},
    )
    assert list(table.field_names) == ["field", "type", "size", "value"]


def test_alignment_is_left():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={"a": "comment"},
    )
    assert table.align["type"] == "l"
    assert table.align["field"] == "l"
    assert table.align["value"] == "l"
    assert table.align["comment"] == "l"


# ---------------------------------------------------------------------------
# Пропуск полей
# ---------------------------------------------------------------------------


def test_skips_field_without_type():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1},  # нет a_type
        fields=["a"],
        comments={},
    )
    assert len(table.rows) == 1


def test_skips_field_without_value():
    table = utils._create_base_structure_table(
        title="Test",
        src={"_info_type_a": "int"},  # нет a
        fields=["a"],
        comments={},
    )
    assert len(table.rows) == 1


def test_skips_missing_field_entirely():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a", "b"],  # b отсутствует
        comments={},
    )
    assert len(table.rows) == 2


def test_empty_fields_list():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=[],
        comments={},
    )
    assert len(table.rows) == 1


# ---------------------------------------------------------------------------
# Выбор значения: _ptr vs обычное
# ---------------------------------------------------------------------------


def test_uses_ptr_when_available():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 0x1234, "_info_type_a": "int", "_info_ptr_a": 0x5678},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    # value должно быть hex-форматом a_ptr, а не a
    assert row[3] == "0x5678"


def test_uses_value_when_no_ptr():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 42, "_info_type_a": "int"},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    assert row[3] == "42"


def test_uses_ptr_when_ptr_is_none():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 42, "_info_type_a": "int", "_info_ptr_a": None},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    # _ptr_format(None) → "NULL"
    assert row[3] == "NULL"


def test_uses_ptr_when_ptr_is_zero():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 42, "_info_type_a": "int", "_info_ptr_a": 0},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    assert row[3] == "0x0"


# ---------------------------------------------------------------------------
# Комментарии
# ---------------------------------------------------------------------------


def test_comment_is_set():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={"a": "my comment"},
    )
    row = table.rows[0]
    assert row[4] == "my comment"


def test_comment_is_empty_when_not_provided():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={"b": "comment"},
    )
    row = table.rows[0]
    assert row[4] == ""


def test_comment_for_unknown_field_is_ignored():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "int"},
        fields=["a"],
        comments={"b": "unused"},
    )
    row = table.rows[0]
    assert row[4] == ""


# ---------------------------------------------------------------------------
# Порядок и типы
# ---------------------------------------------------------------------------


def test_row_order_matches_fields():
    table = utils._create_base_structure_table(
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
    assert [row[0] for row in table.rows] == ["c", "a", "b", "base_struct_size"]


def test_type_is_taken_from_type_field():
    table = utils._create_base_structure_table(
        title="Test",
        src={"a": 1, "_info_type_a": "my_type"},
        fields=["a"],
        comments={},
    )
    row = table.rows[0]
    assert row[1] == "my_type"


def test_multiple_fields():
    table = utils._create_base_structure_table(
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
    assert len(table.rows) == 3
    assert table.rows[0][0] == "a"
    assert table.rows[0][4] == "comment_a"
    assert table.rows[1][0] == "b"
    assert table.rows[1][4] == "comment_b"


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
    table = PrettyTable(title=title, field_names=("type", "field"))
    table.align = "l"
    for row in rows:
        table.add_row(row)
    return table


def table_width(table: PrettyTable) -> int:
    return max(len(r) for r in str(table).split("\n"))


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
    assert utils._join_tables() == ""


def test_join_tables_single_table(t1):
    result = utils._join_tables(t1)
    assert result == str(t1)


def test_join_tables_two_tables_height(t1, t2):
    result = utils._join_tables(t1, t2)
    lines = result.split("\n")
    expected_height = max(len(str(t1).split("\n")), len(str(t2).split("\n")))
    assert len(lines) == expected_height


def test_join_tables_three_tables_height(t1, t2, t3):
    result = utils._join_tables(t1, t2, t3)
    lines = result.split("\n")
    expected_height = max(
        len(str(t1).split("\n")),
        len(str(t2).split("\n")),
        len(str(t3).split("\n")),
    )
    assert len(lines) == expected_height


def test_join_tables_no_trailing_spaces(t1, t2, t3):
    result = utils._join_tables(t1, t2, t3)
    for line in result.split("\n"):
        assert line == line.rstrip(), f"trailing spaces in: {line!r}"


# ---------------------------------------------------------------------------
# separator
# ---------------------------------------------------------------------------


def test_join_tables_custom_separator(t1, t2):
    result = utils._join_tables(t1, t2, separator=" || ")
    assert " || " in result


def test_join_tables_empty_separator(t1, t2):
    result = utils._join_tables(t1, t2, separator="")
    lines = result.split("\n")
    w1 = table_width(t1)
    w2 = table_width(t2)
    for line in lines:
        assert len(line) <= w1 + w2


# ---------------------------------------------------------------------------
# offsets
# ---------------------------------------------------------------------------


def test_join_tables_offsets_none(t1, t2):
    assert utils._join_tables(t1, t2) == utils._join_tables(t1, t2, offsets=[0, 0])


def test_join_tables_offsets_all_zero(t1, t2):
    assert utils._join_tables(t1, t2, offsets=[0, 0]) == utils._join_tables(t1, t2)


def test_join_tables_offsets_left(t1, t2):
    result = utils._join_tables(t1, t2, offsets=[2, 0])
    lines = result.split("\n")
    h1 = len(str(t1).split("\n"))
    h2 = len(str(t2).split("\n"))
    assert len(lines) == max(2 + h1, h2)


def test_join_tables_offsets_right(t1, t2):
    result = utils._join_tables(t1, t2, offsets=[0, 2])
    lines = result.split("\n")
    h1 = len(str(t1).split("\n"))
    h2 = len(str(t2).split("\n"))
    assert len(lines) == max(h1, 2 + h2)


def test_join_tables_offsets_both(t1, t2):
    result = utils._join_tables(t1, t2, offsets=[1, 1])
    lines = result.split("\n")
    h1 = len(str(t1).split("\n"))
    h2 = len(str(t2).split("\n"))
    assert len(lines) == 1 + max(h1, h2)


def test_join_tables_offsets_three(t1, t2, t3):
    result = utils._join_tables(t1, t2, t3, offsets=[2, 0, 2])
    lines = result.split("\n")
    h1 = len(str(t1).split("\n"))
    h2 = len(str(t2).split("\n"))
    h3 = len(str(t3).split("\n"))
    assert len(lines) == max(2 + h1, h2, 2 + h3)


def test_join_tables_offsets_large(t1):
    result = utils._join_tables(t1, offsets=[5])
    lines = result.split("\n")
    h = len(str(t1).split("\n"))
    assert len(lines) == 5 + h
    for i in range(5):
        assert lines[i] == ""


# ---------------------------------------------------------------------------
# offsets: ошибки
# ---------------------------------------------------------------------------


def test_join_tables_offsets_wrong_length(t1, t2):
    with pytest.raises(ValueError, match="must match number of tables"):
        utils._join_tables(t1, t2, offsets=[0])


def test_join_tables_offsets_too_long(t1):
    with pytest.raises(ValueError, match="must match number of tables"):
        utils._join_tables(t1, offsets=[0, 0])


def test_join_tables_offsets_negative(t1):
    with pytest.raises(ValueError, match="must be non-negative"):
        utils._join_tables(t1, offsets=[-1])


def test_join_tables_offsets_negative_mixed(t1, t2):
    with pytest.raises(ValueError, match="must be non-negative"):
        utils._join_tables(t1, t2, offsets=[0, -1])


# ---------------------------------------------------------------------------
# Выравнивание с учётом rstrip
# ---------------------------------------------------------------------------


def test_join_tables_short_table_padded_with_own_width(t1, t2):
    result = utils._join_tables(t1, t2)
    w1 = table_width(t1)
    w2 = table_width(t2)
    for line in result.split("\n"):
        assert len(line) <= w1 + 1 + w2


def test_join_tables_prefix_columns_aligned(t1, t2):
    result = utils._join_tables(t1, t2)
    t1_lines = str(t1).split("\n")
    result_lines = result.split("\n")
    for i, t1_line in enumerate(t1_lines):
        assert result_lines[i].startswith(t1_line), (
            f"line {i}: expected prefix {t1_line!r}, got {result_lines[i]!r}"
        )


def test_join_tables_empty_table():
    t1 = make_table("t1", [("a", "b")])
    t2 = make_table("t2", [])
    result = utils._join_tables(t1, t2)
    assert result
    w1 = table_width(t1)
    w2 = table_width(t2)
    for line in result.split("\n"):
        assert len(line) <= w1 + 1 + w2


# ---------------------------------------------------------------------------
# Содержимое
# ---------------------------------------------------------------------------


def test_join_tables_contains_titles(t1, t2):
    result = utils._join_tables(t1, t2)
    assert "t1" in result
    assert "t2" in result


def test_join_tables_contains_all_values(t1, t2):
    result = utils._join_tables(t1, t2)
    for value in ("a", "b", "c", "d", "e", "f"):
        assert value in result


def test_join_tables_preserves_table_order(t1, t2, t3):
    result = utils._join_tables(t1, t2, t3)
    first_line = result.split("\n")[1]
    pos_t1 = first_line.find("t1")
    pos_t2 = first_line.find("t2")
    pos_t3 = first_line.find("t3")
    assert pos_t1 < pos_t2 < pos_t3


def test_join_tables_with_offsets_contains_all_values(t1, t2, t3):
    result = utils._join_tables(t1, t2, t3, offsets=[2, 0, 1])
    for value in ("a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l"):
        assert value in result


# ---------------------------------------------------------------------------
# Комбинации
# ---------------------------------------------------------------------------


def test_join_tables_offsets_and_separator(t1, t2):
    result = utils._join_tables(t1, t2, separator=" || ", offsets=[1, 0])
    assert " || " in result
    lines = result.split("\n")
    h1 = len(str(t1).split("\n"))
    h2 = len(str(t2).split("\n"))
    assert len(lines) == max(1 + h1, h2)


def test_join_tables_many_tables():
    tables = [make_table(f"t{i}", [("x", "y")]) for i in range(5)]
    offsets = [0, 1, 2, 1, 0]
    result = utils._join_tables(*tables, offsets=offsets)
    lines = result.split("\n")
    heights = [len(str(t).split("\n")) for t in tables]
    expected = max(h + o for h, o in zip(heights, offsets))
    assert len(lines) == expected


def test_create_base_structure_table_no_value_shows_empty_value():
    src = {
        "_info_type_foo": "int",
    }

    table = utils._create_base_structure_table(
        title="T",
        src=src,
        fields=("foo",),
        comments={},
        show_value=False,
    )

    rows = table.rows
    assert len(rows) == 2
    assert rows[0][0] == "foo"  # field
    assert rows[0][1] == "int"  # type
    assert rows[0][2] == 0  # size (нет _info_tsize_foo → 0)
    # колонки value нет — show_value=False
    assert table.field_names == ["field", "type", "size"]


def test_create_base_structure_table_value_missing_skips_field():
    src = {
        "_info_type_foo": "int",
    }

    table = utils._create_base_structure_table(
        title="T",
        src=src,
        fields=("foo",),
        comments={},
        show_value=True,
    )

    assert table.rows == [
        ["base_struct_size", "", "0", ""],
    ]
    # поле пропущено — нет значения
    assert table.field_names == ["field", "type", "size", "value"]
