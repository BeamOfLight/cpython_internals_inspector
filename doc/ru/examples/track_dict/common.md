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
  hash = -0x2086592c18ba65f5
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 3
  initial perturb = hash & 0xffffffffffffffff = 0xdf79a6d3e7459a0b
  next_i = (5 * i + 1 + perturb) & mask

+------------------------------------------------------------------------+
|                             Probing steps                              |
+---+---+-----------+----------------------------------------------------+
| n | i | perturb   | comment                                            |
+---+---+-----------+----------------------------------------------------+
| 0 | 3 | 0xdf79a6d | ix = dk_indices[3] = 0                             |
|   |   | 3e7459a0b | dk_entries[0].hash = 0x96d716ce3f6c03b differs     |
|   |   |           | from -0x2086592c18ba65f5                           |
|   |   |           | next_perturb = 0xdf79a6d3e7459a0b >> 5 =           |
|   |   |           | 0x6fbcd369f3a2cd0                                  |
|   |   |           | next_i = (5*3 + 1 + 0x6fbcd369f3a2cd0) & 0x7 = 0   |
|   |   |           | HASH_DIFFERS => continue probing                   |
+---+---+-----------+----------------------------------------------------+
| 1 | 0 | 0x6fbcd36 | ix = dk_indices[0] = -1 (EMPTY)                    |
|   |   | 9f3a2cd0  | KEY_NOT_FOUND                                      |
+---+---+-----------+----------------------------------------------------+

From: {'one': 1}
To:   {'one': 1, 'tmp': 2}

Values changed:
  *ma_keys->dk_entries[1]                                  NULL => {'me_key': 'tmp', 'me_value...
  INFO: ma_keys->dk_indices[0]                            EMPTY => 1
  ma_keys->dk_entries[1]                                   NULL => {'me_key': 138266184663376,...
  ma_keys->dk_indices[0]                                     -1 => 1
  ma_keys->dk_nentries                                        1 => 2
  ma_keys->dk_usable                                          4 => 3
  ma_used                                                     1 => 2
  ob_refcnt                                                   4 => 2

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
  *ma_keys->dk_entries[2]                                                              NULL => {'me_key': 1, 'me_value': 1}
  INFO: ma_keys->dk_indices[1]                                                        EMPTY => 2
  INFO: ma_keys->dk_kind                                                            UNICODE => GENERAL
  _info_ptr_ma_keys                                                          0x7dc09a063c30 => 0x7dc099d00170
  _info_tsize_ma_keys_struct                                                            120 => 160
  ma_keys->dk_entries[2]                                                               NULL => {'me_hash': 1, 'me_key': 11...
  ma_keys->dk_indices[1]                                                                 -1 => 2
  ma_keys->dk_kind                                                                        1 => 0
  ma_keys->dk_nentries                                                                    2 => 3
  ma_keys->dk_usable                                                                      3 => 2
  ma_keys._info_item_struct_dk_entries._info_tsize                                       16 => 24
  ma_keys._info_item_struct_dk_entries._info_type                        PyDictUnicodeEntry => PyDictKeyEntry
  ma_keys._info_ptr_dk_indices                                               0x7dc09a063c50 => 0x7dc099d00190
  ma_keys._info_tsize_dk_indices                                                         88 => 128
  ma_used                                                                                 2 => 3
Dictionary item added:
  ma_keys->dk_entries[0].me_hash
  ma_keys->dk_entries[1].me_hash
  ma_keys._info_item_struct_dk_entries._info_tsize_me_hash
  ma_keys._info_item_struct_dk_entries._info_type_me_hash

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
ptr: 0x7dc09ad1e8c0
repr: {'one': 1, 'tmp': 2, 1: 1}
sys.getsizeof: 224

+---------------------------------------------------------------+
|                      PyDictObject *object                     |
+------------------+--------------------+------+----------------+
| field            | type               | size | value          |
+------------------+--------------------+------+----------------+
| ob_refcnt        | Py_ssize_t         | 8    | 6              |
| ob_type          | PyTypeObject *     | 8    | 0xa8eda0       |
| gc_head          | PyGC_Head          | 16   | PyGC_Head      |
| ma_used          | Py_ssize_t         | 8    | 3              |
| _ma_watcher_tag  | uint64_t           | 8    | 0              |
| ma_keys          | PyDictKeysObject * | 8    | 0x7dc099d00170 |
| ma_values        | PyDictValues *     | 8    | NULL           |
+------------------+--------------------+------+----------------+
| ma_keys_struct   |                    | 160  |                |
| ma_values_struct |                    | 0    |                |
| base_struct_size |                    | 64   |                |
+------------------+--------------------+------+----------------+
| total_size       |                    | 224  |                |
+------------------+--------------------+------+----------------+

+-----------------------------------------------------------+
|                 PyDictKeysObject *ma_keys                 |
+----------------------+------------+------+----------------+
| field                | type       | size | value          |
+----------------------+------------+------+----------------+
| dk_refcnt            | Py_ssize_t | 8    | 1              |
| dk_log2_size         | uint8_t    | 1    | 3              |
| dk_log2_index_bytes  | uint8_t    | 1    | 3              |
| dk_kind              | uint8_t    | 1    | 0              |
| dk_version           | uint32_t   | 4    | 0              |
| dk_usable            | Py_ssize_t | 8    | 2              |
| dk_nentries          | Py_ssize_t | 8    | 3              |
| dk_indices           | char[]     | 128  | 0x7dc099d00190 |
+----------------------+------------+------+----------------+
| dk_indices_elem_size |            |      | 1              |
| dk_kind              |            | 1    | GENERAL        |
| dk_size              |            |      | 8              |
| dk_index_bytes       |            |      | 8              |
+----------------------+------------+------+----------------+
| alignment            |            | 1    |                |
| total_size           |            | 160  |                |
+----------------------+------------+------+----------------+

+--------------------------------+
|         PyDictKeyEntry         |
+------------+------------+------+
| field      | type       | size |
+------------+------------+------+
| me_hash    | Py_hash_t  | 8    |
| me_key     | PyObject * | 8    |
| me_value   | PyObject * | 8    |
+------------+------------+------+
| total_size |            | 24   |
+------------+------------+------+

     +------------+
     |  int8_t[]  |
     | dk_indices |
+---++------------+
| n || ix         |
+---++------------+
| 0 || 1          |
| 1 || 2          |
| 2 || EMPTY      |
| 3 || 0          |
| 4 || EMPTY      |
| 5 || EMPTY      |
| 6 || EMPTY      |
| 7 || EMPTY      |
+---++------------+

     +-------------------------------------------------+
     |           PyDictKeyEntry[] dk_entries           |
+---++---------------------+----------------+----------++---------+-----------+
| n ||       me_hash       |     me_key     | me_value || *me_key | *me_value |
+---++---------------------+----------------+----------++---------+-----------+
| 0 ||  0x96d716ce3f6c03b  | 0x7dc09ad240f0 | 0xad7e70 ||   one   |     1     |
| 1 || -0x2086592c18ba65f5 | 0x7dc09ad24150 | 0xad7e90 ||   tmp   |     2     |
| 2 ||         0x1         |    0xad7e70    | 0xad7e70 ||    1    |     1     |
| 3 ||                     |                |          ||         |           |
| 4 ||                     |                |          ||         |           |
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
  INFO: ma_keys->dk_indices[0]                                1 => DUMMY
  ma_keys->dk_entries[1]         {'me_hash': -23436587020212... => NULL
  ma_keys->dk_indices[0]                                      1 => -2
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
  INFO: ma_keys->dk_indices_elem_size                                             1 => 8
  INFO: ma_keys->dk_indices_elem_type                                        int8_t => int64_t
  INFO: ma_keys->dk_kind                                                    GENERAL => UNICODE
  _info_ptr_ma_keys                                                  0x7dc099d00170 => 0xaab7c0
  _info_tsize_ma_keys_struct                                                    160 => 0
  ma_keys->dk_kind                                                                0 => 1
  ma_keys->dk_log2_size                                                           3 => 0
  ma_keys->dk_nentries                                                            3 => 0
  ma_keys->dk_refcnt                                                              1 => -9223372036854775808
  ma_keys->dk_usable                                                              2 => 0
  ma_keys->dk_version                                                             0 => 1
  ma_keys._info_dk_size                                                           8 => 1
  ma_keys._info_item_struct_dk_entries._info_tsize                               24 => 16
  ma_keys._info_item_struct_dk_entries._info_type                    PyDictKeyEntry => PyDictUnicodeEntry
  ma_keys._info_ptr_dk_indices                                       0x7dc099d00190 => 0xaab7e0
  ma_keys._info_tsize_dk_indices                                                128 => 8
  ma_used                                                                         2 => 0
Iterable item removed:
  *ma_keys->dk_entries[0]                            {'me_key': 'one', 'me_value': 1}
  *ma_keys->dk_entries[1]                                                      None
  *ma_keys->dk_entries[2]                              {'me_key': 1, 'me_value': 1}
  *ma_keys->dk_entries[3]                                                      None
  *ma_keys->dk_entries[4]                                                      None
  INFO: ma_keys->dk_indices[0]                                                DUMMY
  INFO: ma_keys->dk_indices[1]                                                    2
  INFO: ma_keys->dk_indices[3]                                                    0
  INFO: ma_keys->dk_indices[4]                                                EMPTY
  INFO: ma_keys->dk_indices[5]                                                EMPTY
  INFO: ma_keys->dk_indices[6]                                                EMPTY
  INFO: ma_keys->dk_indices[7]                                                EMPTY
  ma_keys->dk_entries[0]                             {'me_hash': 679323831297818683, 'me_key': 138266184663280, 'me_value': 11370096}
  ma_keys->dk_entries[1]                                                       None
  ma_keys->dk_entries[2]                             {'me_hash': 1, 'me_key': 11370096, 'me_value': 11370096}
  ma_keys->dk_entries[3]                                                       None
  ma_keys->dk_entries[4]                                                       None
  ma_keys->dk_indices[0]                                                         -2
  ma_keys->dk_indices[1]                                                          2
  ma_keys->dk_indices[3]                                                          0
  ma_keys->dk_indices[4]                                                         -1
  ma_keys->dk_indices[5]                                                         -1
  ma_keys->dk_indices[6]                                                         -1
  ma_keys->dk_indices[7]                                                         -1

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples_subdir.tmpl -->
## См. также

- [Документация](../../index.md) — оглавление документации.
- [Условные обозначения](../../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
