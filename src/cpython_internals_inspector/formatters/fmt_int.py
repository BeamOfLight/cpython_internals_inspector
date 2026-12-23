"""Форматирование данных, полученных из get_int_structure()."""

from prettytable import PrettyTable
from ..structures import struct_int
from .. import utils
from .fmt_base import BaseFormatter


# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------


def _get_int_object_table(
    structure: struct_int.IntStructure, show_comments: bool = True
) -> PrettyTable:
    src = dict(structure)

    info_layout = src["_info_layout"]
    src["_info_layout"] = str(info_layout).split(" ")[0]

    fields = ["ob_refcnt", "ob_type", "ob_digit"]
    extra_fields = [
        "_info_digit_size",
        "_info_ndigits",
        "_info_layout",
        "_info_bits_per_digit",
        "_info_sign",
    ]
    if "ob_size" in structure:
        fields.append("ob_size")
    if "lv_tag" in structure:
        fields.append("lv_tag")
        extra_fields.extend(
            [
                "_info_lv_tag_digit_count",
                "_info_lv_tag_sign_bits",
            ]
        )
    src["ob_digit"] = "..."

    comments = {
        "ob_refcnt": "Reference count of the tuple object.",
        "ob_type": "Pointer to the type object (PyTypeObject *).",
        "ob_digit": (
            "Array of digits (base 2**PyLong_SHIFT). "
            "The least significant digit is ob_digit[0]."
        ),
        "ob_size": ("Py_ssize_t ob_size (3.11 only): sign and number of digits."),
        "lv_tag": "uintptr_t lv_tag (3.12+ only): ",
        "_info_digit_size": "Size of one digit in bytes (sizeof(digit)).",
        "_info_ndigits": "Number of digits in ob_digit[].",
        "_info_layout": (f"Internal layout of PyLongObject: {info_layout}"),
        "_info_bits_per_digit": (
            "Number of bits per digit (PyLong_SHIFT). 30 on most platforms, 15 on some."
        ),
        "_info_sign": "Sign: 0 — positive, 1 — zero, 2 — negative.",
        "_info_lv_tag_sign_bits": ("Sign bits extracted from lv_tag (lv_tag & 3)."),
        "_info_lv_tag_digit_count": "Digit count extracted from lv_tag (lv_tag >> 3).",
    }

    table = utils._create_base_structure_table(
        title=f"{structure['_info_type']}object",
        src=src,
        fields=fields,
        comments=comments if show_comments else {},
        max_width={"comment": 40, "value": 15},
        extra_fields=extra_fields,
    )
    return table


def _get_int_digits_table_str(structure: struct_int.IntStructure) -> str:
    table_entries_cnt = PrettyTable(field_names=["n"])
    table_entries_struct = PrettyTable(
        title=f"{structure['_info_type_ob_digit']} ob_digit",
        align="l",
        field_names=["digit"],
    )

    for idx, digit in enumerate(structure["ob_digit"]):
        table_entries_cnt.add_row([idx])
        table_entries_struct.add_row([digit])

    return utils._join_tables(
        table_entries_cnt,
        table_entries_struct,
        separator="",
        offsets=[2, 0],
    )


# ---------------------------------------------------------------------------
# Публичная точка входа
# ---------------------------------------------------------------------------


class IntFormatter(BaseFormatter[int]):
    """Форматтер отчёта для int-объектов."""

    _target_type = int

    def _get_report_parts(self) -> list[str]:
        return [
            str(_get_int_object_table(self._structure, self._show_comments)),
            _get_int_digits_table_str(self._structure),
        ]
