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

from typing import Final, Hashable

from ..structures import struct_dict


PERTURB_SHIFT: Final = 5
DKIX_EMPTY: Final = -1
DKIX_DUMMY: Final = -2


def _kind_slot_label(ix: int) -> str:
    if ix == DKIX_EMPTY:
        return "EMPTY"
    if ix == DKIX_DUMMY:
        return "DUMMY"
    return str(ix)


def _format_step(step: int, i: int, ix: int, perturb: int) -> str:
    """Сформировать одну строку отчёта для шага probing."""
    return (
        f"  step {step}: "
        f"i={i}, "
        f"ix={ix} ({_kind_slot_label(ix)}), "
        f"perturb={perturb:#x}, "
    )


def emulate_probing(
    key: Hashable,
    structure: struct_dict.DictStructure,
    max_steps: int = 64,
) -> str:
    """Эмулировать probing-алгоритм CPython для ключа key.

    Возвращает человекочитаемый отчёт о каждом шаге probing.

    Параметры:
      key        — ключ, который ищется в словаре.
      structure  — результат get_structure для этого словаря.
      max_steps  — предохранитель от бесконечного цикла (по умолчанию 64,
                   больше dk_size, но с запасом).
    """
    ma_keys = structure["ma_keys"]
    dk_indices = ma_keys["dk_indices"]
    dk_entries = ma_keys["dk_entries"]
    dk_nentries = ma_keys["dk_nentries"]
    info_values = ma_keys["_info_values_dk_entries"]

    mask = len(dk_indices) - 1

    try:
        hash_value = hash(key)
    except TypeError:
        return f"Key {key!r} is not hashable"

    # Начальный индекс: i = hash & mask
    i = hash_value & mask
    perturb = hash_value

    lines: list[str] = [
        f"Probing for key {key!r}",
        f"  hash = {hash_value:#x}",
        f"  mask = {mask:#x} (dk_size = {mask + 1})",
        f"  initial i = hash & mask = {i}",
        f"  initial perturb = hash = {perturb:#x}",
        "",
    ]

    for step in range(max_steps):
        ix = dk_indices[i]
        lines.append(_format_step(step, i, ix, perturb))

        if ix == DKIX_EMPTY:
            lines.append(f"    -> slot {i} is EMPTY, key not found")
            return "\n".join(lines)

        if ix == DKIX_DUMMY:
            lines.append(f"    -> slot {i} is DUMMY, continue probing")
        else:
            if ix >= dk_nentries:
                lines.append(
                    f"    -> ix={ix} out of range (dk_nentries={dk_nentries}), "
                    f"inconsistent structure"
                )
                return "\n".join(lines)

            entry = dk_entries[ix]
            if entry is None:
                lines.append(f"    -> dk_entries[{ix}] is None, inconsistent structure")
                return "\n".join(lines)

            entry_key = None
            if info_values is not None and ix < len(info_values):
                value_entry = info_values[ix]
                if value_entry is not None:
                    entry_key = value_entry.get("me_key")

            if "hash" in entry:
                entry_hash = entry["hash"]
            else:
                entry_hash = hash(entry_key)

            if entry_hash is not None and entry_hash == hash_value:
                if entry_key == key:
                    lines.append(
                        f"    -> FOUND: dk_entries[{ix}] has matching hash "
                        f"and key {key!r}"
                    )
                    return "\n".join(lines)
                lines.append(
                    f"    -> hash matches dk_entries[{ix}] but key differs "
                    f"(entry key = {entry_key!r}), continue probing"
                )
            else:
                lines.append(
                    f"    -> dk_entries[{ix}] hash = {entry_hash:#x}, "
                    f"differs from {hash_value:#x}, continue probing"
                )

        # Следующий шаг: perturb >>= PERTURB_SHIFT; i = (5*i + 1 + perturb) & mask
        old_i = i
        old_perturb = perturb
        perturb >>= PERTURB_SHIFT
        i = (5 * old_i + 1 + perturb) & mask
        lines.append(
            f"    next: perturb {old_perturb:#x} >> {PERTURB_SHIFT} = {perturb:#x}, "
            f"i = (5*{old_i} + 1 + {perturb:#x}) & {mask:#x} = {i}"
        )

    lines.append(f"    -> reached max_steps={max_steps}, aborting")
    return "\n".join(lines)
