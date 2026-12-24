"""Эмуляция probing-алгоритма CPython (lookdict) по данным get_structure.

Модуль не зависит от BaseTracker: функция принимает готовую структуру
словаря (результат get_structure) и ключ, который нужно найти.

Алгоритм соответствует Objects/dictobject.c:

    perturb = hash;
    i = hash & mask;
    while (True):
        ix = dk_indices[i]
        if ix == DKIX_EMPTY:
            return NOT_FOUND
        if ix == DKIX_DUMMY:
            # продолжаем probing
            pass
        else:
            entry = dk_entries[ix]
            if entry.hash == hash and entry.me_key == key:
                return FOUND
        perturb >>= PERTURB_SHIFT;
        i = (5*i + 1 + perturb) & mask;
"""

import ctypes
from enum import StrEnum, auto
from typing import Final, Hashable

from prettytable import PrettyTable

from ..structures import struct_dict
from ..utils import _hex_format, _cut_long_str


DKIX_EMPTY: Final = -1
DKIX_DUMMY: Final = -2
PERTURB_SHIFT: Final = 5
SIZE_T_MASK: Final = (1 << (ctypes.sizeof(ctypes.c_size_t) * 8)) - 1


class _Statuses(StrEnum):
    DUMMY = auto()
    ENTRY_NONE = auto()
    FOUND = auto()
    HASH_DIFFERS = auto()
    KEY_DIFFERS = auto()
    KEY_NOT_FOUND = auto()
    MAX_STEPS = auto()
    OUT_OF_RANGE = auto()
    UNKNOWN = auto()


def _kind_slot_label(ix: int) -> str:
    if ix == DKIX_EMPTY:
        return "EMPTY"
    if ix == DKIX_DUMMY:
        return "DUMMY"
    return str(ix)


def _make_probing_table() -> PrettyTable:
    table = PrettyTable(
        title="Probing steps",
        align="l",
        field_names=(
            "n",
            "i",
            "perturb",
            "comment",
        ),
    )

    table.max_width = {
        "n": 2,
        "i": 3,
        "perturb": 9,
        "comment": 50,
    }

    return table


def _add_table_row(
    table: PrettyTable,
    step: int,
    i: int,
    ix: int,
    perturb: int,
    status: _Statuses,
    comment: str = "",
):
    ix_comment = f"ix = dk_indices[{i}] = {ix}"
    if ix < 0:
        ix_comment += f" ({_kind_slot_label(ix)})"

    status_comment = status.upper()
    if status in (_Statuses.DUMMY, _Statuses.KEY_DIFFERS, _Statuses.HASH_DIFFERS):
        status_comment += " => continue probing"
    res_comment = "\n".join(list(filter(None, [ix_comment, comment, status_comment])))
    table.add_row([step, i, f"{perturb:#x}", res_comment])


def emulate_probing(
    key: Hashable,
    structure: struct_dict.DictStructure,
    max_steps: int = 64,
) -> str:
    """Эмулировать probing-алгоритм CPython для ключа key.

    Возвращает человекочитаемый отчёт: заголовок с hash/mask/initial i,
    затем таблицу шагов probing.

    Параметры:
      key        — ключ, который ищется в словаре.
      structure  — результат get_structure для этого словаря.
      max_steps  — предохранитель от бесконечного цикла (по умолчанию 64,
                   больше dk_size, но с запасом). Должен быть положительным.

    Исключения:
      ValueError — если max_steps <= 0.
    """
    if max_steps <= 0:
        raise ValueError(f"max_steps must be positive, got {max_steps}")

    ma_keys = structure["ma_keys"]
    dk_indices = ma_keys["dk_indices"]
    dk_entries = ma_keys["dk_entries"]
    dk_nentries = ma_keys["dk_nentries"]
    info_values = ma_keys["_info_values__dk_entries"]

    mask = len(dk_indices) - 1

    try:
        hash_value = hash(key)
    except TypeError:
        return f"Key {key!r} is not hashable"

    i = hash_value & mask
    perturb = hash_value & SIZE_T_MASK

    lines: list[str] = [
        f"Probing for key {key!r}",
        f"  hash = {hash_value:#x}",
        f"  mask = {mask:#x} (dk_size = {mask + 1})",
        f"  initial i = hash & mask = {i}",
        f"  initial perturb = hash & {SIZE_T_MASK:#x} = {perturb:#x}",
        "  next_i = (5 * i + 1 + perturb) & mask",
        "",
    ]

    table = _make_probing_table()

    for step in range(max_steps):
        ix = dk_indices[i]
        status = _Statuses.UNKNOWN

        probe_comment = ""
        next_perturb_comment = ""
        next_i_comment = ""

        if ix == DKIX_EMPTY:
            _add_table_row(table, step, i, ix, perturb, _Statuses.KEY_NOT_FOUND)
            break

        if ix == DKIX_DUMMY:
            status = _Statuses.DUMMY
        else:
            if ix >= dk_nentries:
                _add_table_row(
                    table,
                    step,
                    i,
                    ix,
                    perturb,
                    _Statuses.OUT_OF_RANGE,
                    comment=(
                        f"ix={ix} out of range (dk_nentries={dk_nentries}), inconsistent structure"
                    ),
                )
                break

            entry = dk_entries[ix]
            if entry is None:
                _add_table_row(
                    table,
                    step,
                    i,
                    ix,
                    perturb,
                    _Statuses.ENTRY_NONE,
                    comment=(f"dk_entries[{ix}] is None, inconsistent structure"),
                )
                break

            entry_key = None
            if info_values is not None and ix < len(info_values):
                value_entry = info_values[ix]
                if value_entry is not None:
                    entry_key = value_entry.get("me_key")

            if "me_hash" in entry:
                entry_hash = entry["me_hash"]
            elif entry_key is not None:
                entry_hash = hash(entry_key)
            else:
                entry_hash = None

            if entry_hash is not None and entry_hash == hash_value:
                if entry_key is key or entry_key == key:
                    _add_table_row(
                        table,
                        step,
                        i,
                        ix,
                        perturb,
                        _Statuses.FOUND,
                        comment=f"dk_entries[{ix}] has matching hash and key {key!r}",
                    )
                    break

                status = _Statuses.KEY_DIFFERS
                probe_comment = (
                    f"hash matches dk_entries[{ix}] but key differs "
                    f"(entry key = {_cut_long_str(repr(entry_key))})"
                )
            else:
                hash_str = _hex_format(entry_hash, default="NULL")
                status = _Statuses.HASH_DIFFERS
                probe_comment = (
                    f"dk_entries[{ix}].hash = {hash_str} "
                    f"differs from {_hex_format(hash_value)}"
                )

        # Следующий шаг: perturb >>= PERTURB_SHIFT; i = (5*i + 1 + perturb) & mask
        old_i = i
        old_perturb = perturb
        perturb >>= PERTURB_SHIFT
        next_i_val = (5 * old_i + 1 + perturb) & mask

        next_perturb_comment = (
            f"next_perturb = {old_perturb:#x} >> {PERTURB_SHIFT} = {perturb:#x}"
        )
        next_i_comment = (
            f"next_i = (5*{old_i} + 1 + {perturb:#x}) & {mask:#x} = {next_i_val}"
        )

        _add_table_row(
            table,
            step,
            i,
            ix,
            old_perturb,
            status,
            comment="\n".join([probe_comment, next_perturb_comment, next_i_comment]),
        )

        table.add_divider()
        i = next_i_val

    else:
        _add_table_row(
            table,
            max_steps,
            i,
            ix,
            perturb,
            _Statuses.MAX_STEPS,
            comment=f"reached max_steps={max_steps}, aborting",
        )

    lines.append(str(table))
    return "\n".join(lines)
