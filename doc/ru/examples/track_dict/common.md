[English](../../../en/examples/track_dict/common.md) | [Русский](common.md)

# Общие примеры DictTracker

`DictTracker` оборачивает `dict` и печатает diff внутренней структуры
после каждой мутации. Для `__getitem__`, `__setitem__` и `__delitem__`
он также печатает шаги probing перед diff (см.
[Probing](probing.md) для отдельного примера).

О значении полей `_info_*` и разделителе `||` в таблицах массивов см.
[Условные обозначения](../../legend.md).

## 1. Start

`DictTracker(dict(one=1))`, затем `d["tmp"] = 2`. Обратите внимание:

- Таблица probing: `ix = dk_indices[N] = -1 (EMPTY)`, значит ключа в
  словаре нет и probing останавливается на первом слоте.
- `ma_keys->dk_indices[N]: -1 => M` — пустой слот теперь указывает на
  новую запись.
- `ma_keys->dk_nentries: 1 => 2` — на одну запись больше в
  `dk_entries`.
- `ma_keys->dk_usable: 4 => 3` — на один доступный слот меньше до
  resize.
- `Iterable item added:` — новая запись в `dk_entries` показана как
  словарь с `hash`, `me_key`, `me_value` (адреса) и как разыменованное
  значение (`{'me_key': 'tmp', 'me_value': 2}`).

Словарь остаётся в режиме `UNICODE`: оба ключа (`one`, `tmp`) —
строки.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

d = cii.DictTracker(dict(one=1))
d["tmp"] = 2
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/0_out_py314.tmpl -->
```
Probing for key 'tmp'
  hash = 0xe4b19126b716f47
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 7
  initial perturb = hash & 0xffffffffffffffff = 0xe4b19126b716f47
  next_i = (5 * i + 1 + perturb) & mask

+-----------------------------------------------------+
|                    Probing steps                    |
+---+---+-----------+---------------------------------+
| n | i | perturb   | comment                         |
+---+---+-----------+---------------------------------+
| 0 | 7 | 0xe4b1912 | ix = dk_indices[7] = -1 (EMPTY) |
|   |   | 6b716f47  | KEY_NOT_FOUND                   |
+---+---+-----------+---------------------------------+

From: {'one': 1}
To:   {'one': 1, 'tmp': 2}

Values changed:
  INFO: ma_keys->dk_indices[7]                            EMPTY => 1
  ma_keys->dk_indices[7]                                     -1 => 1
  ma_keys->dk_nentries                                        1 => 2
  ma_keys->dk_usable                                          4 => 3
  ma_used                                                     1 => 2
Iterable item added:
  *ma_keys->dk_entries[1]        {'me_key': 'tmp', 'me_value': 2}
  ma_keys->dk_entries[1]         {'me_key': 132833923449120, 'me_value': 11370128}

```
<!-- docsub: end #code -->

## 2. Set item

`d[1] = 1` добавляет целочисленный ключ в словарь, где были только
строковые ключи. Обратите внимание:

- `ma_keys->dk_kind: 1 => 0` и `_info_dk_kind: UNICODE => GENERAL` —
  словарь переключился с `UNICODE` на `GENERAL`, потому что теперь
  есть нестроковый ключ.
- `_info_dk_entries_elem_size: 16 => 24` и
  `_info_dk_entries_elem_type: PyDictUnicodeEntry => PyDictKeyEntry` —
  тип записи изменился, потому что записи `GENERAL` хранят `me_hash`.
- `_info_ptr_ma_keys` изменился — CPython аллоцировал новый
  keys-объект под новый режим; старый отбрасывается.
- `Dictionary item added: ma_keys->dk_entries[0].hash` и `[1].hash` —
  существующие записи получили поле `hash`, потому что у
  `PyDictKeyEntry` оно есть, а у `PyDictUnicodeEntry` его не было.

Это единственная мутация в этих примерах, которая меняет `dk_kind`.
Она показывает, почему словарь со смешанными ключами всегда
`GENERAL`.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/1_code_py314.tmpl -->
```python
d[1] = 1
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/1_out_py314.tmpl -->
```
Probing for key 1
  hash = 0x1
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 1
  initial perturb = hash & 0xffffffffffffffff = 0x1
  next_i = (5 * i + 1 + perturb) & mask

+---------------------------------------------------+
|                   Probing steps                   |
+---+---+---------+---------------------------------+
| n | i | perturb | comment                         |
+---+---+---------+---------------------------------+
| 0 | 1 | 0x1     | ix = dk_indices[1] = -1 (EMPTY) |
|   |   |         | KEY_NOT_FOUND                   |
+---+---+---------+---------------------------------+

From: {'one': 1, 'tmp': 2}
To:   {'one': 1, 'tmp': 2, 1: 1}

Values changed:
  INFO: ma_keys->dk_indices[1]                                  EMPTY => 2
  INFO: ma_keys->dk_kind                                      UNICODE => GENERAL
  _info_ptr_ma_keys                                    0x78cfcdc5d0b0 => 0x78cfcdaede30
  ma_keys->dk_indices[1]                                           -1 => 2
  ma_keys->dk_kind                                                  1 => 0
  ma_keys->dk_nentries                                              2 => 3
  ma_keys->dk_usable                                                3 => 2
  ma_keys._info_dk_entries_elem_size                               16 => 24
  ma_keys._info_dk_entries_elem_type               PyDictUnicodeEntry => PyDictKeyEntry
  ma_keys._info_ptr_dk_indices                         0x78cfcdc5d0d0 => 0x78cfcdaede50
  ma_used                                                           2 => 3
Iterable item added:
  *ma_keys->dk_entries[2]                {'me_key': 1, 'me_value': 1}
  ma_keys->dk_entries[2]               {'hash': 1, 'me_key': 11370096, 'me_value': 11370096}
Dictionary item added:
  ma_keys->dk_entries[0].hash
  ma_keys->dk_entries[1].hash

```
<!-- docsub: end #code -->

## 3. Show

`tracker.show()` печатает полный отчёт `inspect()`. Обратите внимание:

- `dk_kind = 0` и `dk_kind = GENERAL`: словарь теперь в режиме
  `GENERAL`.
- В `dk_entries` есть колонка `hash`: `PyDictKeyEntry` хранит хэш.
- В `dk_indices` два непустых слота: один указывает на `one`, другой
  на `1`.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/2_code_py314.tmpl -->
```python
d.show()
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/2_out_py314.tmpl -->
```
type: dict
ptr: 0x78cfced1e8c0
repr: {'one': 1, 'tmp': 2, 1: 1}

+----------------------------------------------------------------------------------+
|                               PyDictObject *object                               |
+--------------------+-----------+----------------+--------------------------------+
| type               | field     | value          | comment                        |
+--------------------+-----------+----------------+--------------------------------+
| Py_ssize_t         | ma_used   | 3              | Number of items in the         |
|                    |           |                | dictionary.                    |
| PyDictKeysObject * | ma_keys   | 0x78cfcdaede30 | Shared keys/indices/entries    |
|                    |           |                | table.                         |
| PyDictValues *     | ma_values | NULL           | Per-instance values for split  |
|                    |           |                | dicts, NULL for combined.      |
+--------------------+-----------+----------------+--------------------------------+

+-------------------------------------------------------------------------------------+
|                              PyDictKeysObject *ma_keys                              |
+------------+----------------------+----------------+--------------------------------+
| type       | field                | value          | comment                        |
+------------+----------------------+----------------+--------------------------------+
| Py_ssize_t | dk_refcnt            | 1              | How many dicts currently share |
|            |                      |                | this keys object.              |
| uint8_t    | dk_log2_size         | 3              | Logarithmic size of the hash   |
|            |                      |                | table (dk_indices).            |
| uint8_t    | dk_log2_index_bytes  | 3              | Logarithmic size of the hash   |
|            |                      |                | table (dk_indices) by bytes.   |
| uint8_t    | dk_kind              | 0              | Kind of keys: 0 / 1 / 2        |
| uint32_t   | dk_version           | 0              | Version number. Reset to 0 by  |
|            |                      |                | any modification to keys.      |
| Py_ssize_t | dk_usable            | 2              | Number of usable entries in    |
|            |                      |                | dk_entries.                    |
| Py_ssize_t | dk_nentries          | 3              | Number of used entries in      |
|            |                      |                | dk_entries.                    |
| char[]     | dk_indices           | 0x78cfcdaede50 | Actual hash table of dk_size   |
|            |                      |                | entries. It holds indices in   |
|            |                      |                | dk_entries, or DKIX_EMPTY(-1)  |
|            |                      |                | or DKIX_DUMMY(-2).             |
|            |                      |                | PyDictKeyEntry or              |
|            |                      |                | PyDictUnicodeEntry             |
|            |                      |                | dk_entries[] array follows     |
+------------+----------------------+----------------+--------------------------------+
|            | dk_indices_elem_size | 1              | Size of an element in bytes    |
|            |                      |                | within the dk_indices array    |
|            | dk_entries_elem_size | 24             | Size of an element in bytes    |
|            |                      |                | within the dk_entries array    |
|            | dk_kind              | GENERAL        | Text version of dk_kind:       |
|            |                      |                | GENERAL / UNICODE / SPLIT      |
|            | dk_size              | 8              | 1 << dk_log2_size              |
|            | dk_index_bytes       | 8              | 1 << dk_log2_index_bytes       |
+------------+----------------------+----------------+--------------------------------+

     +------------+
     |  int8_t[]  |
     | dk_indices |
+---++------------+
| n || ix         |
+---++------------+
| 0 || EMPTY      |
| 1 || 2          |
| 2 || EMPTY      |
| 3 || EMPTY      |
| 4 || 0          |
| 5 || EMPTY      |
| 6 || EMPTY      |
| 7 || 1          |
+---++------------+

     +-------------------------------------------------+
     |           PyDictKeyEntry[] dk_entries           |
+---++---------------------+----------------+----------++---------+-----------+
| n ||         hash        |     me_key     | me_value || *me_key | *me_value |
+---++---------------------+----------------+----------++---------+-----------+
| 0 || -0x503287216ee796a4 | 0x78cfced240c0 | 0xad7e70 ||   one   |     1     |
| 1 ||  0xe4b19126b716f47  | 0x78cfced24120 | 0xad7e90 ||   tmp   |     2     |
| 2 ||         0x1         |    0xad7e70    | 0xad7e70 ||    1    |     1     |
+---++---------------------+----------------+----------++---------+-----------+

```
<!-- docsub: end #code -->

## 4. Pop

`pop("tmp")` удаляет ключ. Обратите внимание:

- `ma_used: 3 => 2` — один элемент удалён.
- `ma_keys->dk_indices[N]: M => -2` и `_info_dk_indices[N]: M => DUMMY`
  — слот помечается `DUMMY`, а не `EMPTY`. `DUMMY` означает «здесь была
  запись, probing должен продолжиться дальше». Позднее `insert` может
  переиспользовать слот, но поиск на нём не остановится.
- `ma_keys->dk_entries[M]` стал `NULL` — сама запись очищена.
- `dk_nentries` **не** меняется: `pop` не уплотняет `dk_entries`, он
  только помечает слот в `dk_indices`.

Если `dk_nentries` намного больше `ma_used`, в словаре много слотов
`DUMMY`, и рано или поздно произойдёт resize для их уплотнения.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/3_code_py314.tmpl -->
```python
d.pop("tmp")
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/3_out_py314.tmpl -->
```
From: {'one': 1, 'tmp': 2, 1: 1}
To:   {'one': 1, 1: 1}

Values changed:
  *ma_keys->dk_entries[1]        {'me_key': 'tmp', 'me_value... => NULL
  INFO: ma_keys->dk_indices[7]                                1 => DUMMY
  ma_keys->dk_entries[1]         {'hash': 102994450668699219... => NULL
  ma_keys->dk_indices[7]                                      1 => -2
  ma_used                                                     3 => 2

```
<!-- docsub: end #code -->

## 5. Clear

`clear()` удаляет все элементы и сбрасывает keys-объект. Обратите
внимание:

- `ma_used: 2 => 0` — словарь пуст.
- `ma_keys->dk_kind: 0 => 1` и `_info_dk_kind: GENERAL => UNICODE` —
  `clear()` заменяет keys-объект на свежий пустой, который по
  умолчанию `UNICODE`.
- `dk_log2_size: 3 => 0` и `dk_nentries: 3 => 0` — новый keys-объект
  минимален (один слот, записей нет).
- `dk_refcnt` становится очень большим отрицательным числом — это
  `dk_refcnt` для общего singleton пустых ключей в CPython; не
  интерпретируйте его как реальный счётчик.
- `Iterable item removed:` перечисляет каждый старый слот в
  `dk_entries` и каждый старый слот в `dk_indices`.

После `clear()` словарь выглядит как только что созданный пустой
словарь.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/4_code_py314.tmpl -->
```python
d.clear()
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict/4_out_py314.tmpl -->
```
From: {'one': 1, 1: 1}
To:   {}

Values changed:
  INFO: ma_keys->dk_indices_elem_size                                1 => 8
  INFO: ma_keys->dk_indices_elem_type                           int8_t => int64_t
  INFO: ma_keys->dk_kind                                       GENERAL => UNICODE
  _info_ptr_ma_keys                                     0x78cfcdaede30 => 0xaab7c0
  ma_keys->dk_kind                                                   0 => 1
  ma_keys->dk_log2_size                                              3 => 0
  ma_keys->dk_nentries                                               3 => 0
  ma_keys->dk_refcnt                                                 1 => -9223372036854775808
  ma_keys->dk_usable                                                 2 => 0
  ma_keys->dk_version                                                0 => 1
  ma_keys._info_dk_entries_elem_size                                24 => 16
  ma_keys._info_dk_entries_elem_type                    PyDictKeyEntry => PyDictUnicodeEntry
  ma_keys._info_ptr_dk_indices                          0x78cfcdaede50 => 0xaab7e0
  ma_used                                                            2 => 0
Iterable item removed:
  *ma_keys->dk_entries[0]               {'me_key': 'one', 'me_value': 1}
  *ma_keys->dk_entries[1]                                         None
  *ma_keys->dk_entries[2]                 {'me_key': 1, 'me_value': 1}
  INFO: ma_keys->dk_indices[1]                                       2
  INFO: ma_keys->dk_indices[2]                                   EMPTY
  INFO: ma_keys->dk_indices[3]                                   EMPTY
  INFO: ma_keys->dk_indices[4]                                       0
  INFO: ma_keys->dk_indices[5]                                   EMPTY
  INFO: ma_keys->dk_indices[6]                                   EMPTY
  INFO: ma_keys->dk_indices[7]                                   DUMMY
  ma_keys->dk_entries[0]                {'hash': -5778829849534109348, 'me_key': 132833923449024, 'me_value': 11370096}
  ma_keys->dk_entries[1]                                          None
  ma_keys->dk_entries[2]                {'hash': 1, 'me_key': 11370096, 'me_value': 11370096}
  ma_keys->dk_indices[1]                                             2
  ma_keys->dk_indices[2]                                            -1
  ma_keys->dk_indices[3]                                            -1
  ma_keys->dk_indices[4]                                             0
  ma_keys->dk_indices[5]                                            -1
  ma_keys->dk_indices[6]                                            -1
  ma_keys->dk_indices[7]                                            -2

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples_subdir.tmpl -->
## См. также

- [Документация](../../index.md) — оглавление документации.
- [Условные обозначения](../../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
