"""Форматирование данных, полученных из get_int_structure()."""

from prettytable import PrettyTable

from ..structures import struct_int
from .. import utils


# ---------------------------------------------------------------------------
# Секции вывода
# ---------------------------------------------------------------------------


def _get_int_object_table(structure: struct_int.IntStructure) -> PrettyTable:
    src = dict(structure)
    fields = ["ob_digit"]
    if "ob_size" in structure:
        fields.append("ob_size")
    if "lv_tag" in structure:
        fields.append("lv_tag")

    table = utils.create_base_structure_table(
        title=f"{structure['_info_type']}object",
        src=src,
        fields=fields,
        comments={
            "ob_digit": "\n".join(
                [
                    "Array of digits (base 2**PyLong_SHIFT). ",
                    "The least significant digit is ob_digit[0].",
                    "",
                    "Size of one digit in bytes (sizeof(digit))."
                    f"digit_size: {structure['_info_digit_size']}",
                    "",
                    "Number of bits per digit (PyLong_SHIFT). ",
                    "30 on most platforms, 15 on some.",
                    f"bits_per_digit: {structure['_info_bits_per_digit']}",
                ]
            ),
            "ob_size": "\n".join(
                [
                    "Py_ssize_t ob_size (3.11 only): sign and number of digits.",
                    "Internal layout of PyLongObject: 'legacy (ob_size + ob_digit)'",
                    "",
                    "Sign: 0 — positive, 1 — zero, 2 — negative.",
                    f"sign: {structure.get('_info_sign')}",
                    "",
                    "Number of digits in ob_digit[].",
                    f"ndigits: {structure.get('_info_ndigits')}",
                ]
            ),
            "lv_tag": "\n".join(
                [
                    "uintptr_t lv_tag (3.12+ only): ",
                    "bits 0-1 — sign, bit 2 — reserved, bits 3+ — digit count.",
                    "",
                    "Internal layout of PyLongObject: 'compact (_PyLongValue with lv_tag)'",
                    "",
                    "Sign bits extracted from lv_tag (lv_tag & 3).",
                    "0 — positive, 1 — zero, 2 — negative.",
                    f"lv_tag_sign_bits: {structure.get('_info_lv_tag_sign_bits')}",
                    "",
                    "Digit count extracted from lv_tag (lv_tag >> 3).",
                    f"lv_tag_digit_count: {structure.get('_info_lv_tag_digit_count')}",
                ]
            ),
        },
    )
    return table


def _get_int_digits_table(structure: struct_int.IntStructure) -> PrettyTable:
    table = PrettyTable(
        title=f"{structure['_info_type_ob_digit']}ob_digit",
        align="l",
        field_names=("n", "digit"),
    )

    for idx, digit in enumerate(structure["ob_digit"]):
        table.add_row([idx, digit])

    return table


# ---------------------------------------------------------------------------
# Публичная точка входа
# ---------------------------------------------------------------------------


def inspect_int(structure: struct_int.IntStructure) -> str:
    """Сформировать человекочитаемый отчёт из словаря get_int_structure()."""
    parts = [
        utils._get_greeting(structure),
        str(_get_int_object_table(structure)),
        str(_get_int_digits_table(structure)),
    ]
    return "\n\n".join(parts)
