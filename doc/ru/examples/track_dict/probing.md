[English](../../../en/examples/track_dict/probing.md) | [Русский](probing.md)

# Примеры probing в DictTracker

Когда вы читаете, записываете или удаляете ключ в `DictTracker`, он
эмулирует алгоритм probing CPython и печатает шаги probing перед diff.
Эта страница показывает четыре сценария: словарь с одним ключом,
поиск ключа, которого нет в словаре, поиск, который находит ключ на
первом шаге, и поиск, которому приходится проходить через коллизию.

О значении полей `_info_*` и разделителе `||` в таблицах массивов см.
[Условные обозначения](../../legend.md).

## 1. Подготовка словаря

`DictTracker({-1: 1})`, затем `d.show()`. В словаре один ключ, `-1`, и
в `dk_indices` слот, с которого начнётся probing для `-1`, содержит
`0`. Обратите внимание:

- `dk_kind = 0` и `dk_kind = GENERAL`: ключ целочисленный.
- У `dk_entries[0]` `hash = -0x2`: это `hash(-1)`, CPython мапит `-1`
  на `-2`, чтобы `-1` оставался свободным как маркер ошибки.
- В `dk_indices` один непустой слот, указывающий на `dk_entries[0]`.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/0_code_py314.tmpl -->
```python
import cpython_internals_inspector as cii

d = cii.DictTracker({-1:1})
d.show()
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/0_out_py314.tmpl -->
```
type: dict
ptr: 0x78baff59ec80
repr: {-1: 1}
sys.getsizeof: 224

+----------------------------------------------------------------+
|                      PyDictObject *object                      |
+-------------------+--------------------+------+----------------+
| field             | type               | size | value          |
+-------------------+--------------------+------+----------------+
| ob_refcnt         | Py_ssize_t         | 8    | 6              |
| ob_type           | PyTypeObject *     | 8    | 0xa8eda0       |
| gc_head           | PyGC_Head          | 16   | PyGC_Head      |
| ma_used           | Py_ssize_t         | 8    | 1              |
| _ma_watcher_tag   | uint64_t           | 8    | 0              |
| ma_keys           | PyDictKeysObject * | 8    | 0x78bafe70b550 |
| ma_values         | PyDictValues *     | 8    | NULL           |
+-------------------+--------------------+------+----------------+
| ma_keys_bytes     |                    | 160  |                |
| ma_values_bytes   |                    | 0    |                |
| base_struct_bytes |                    | 64   |                |
+-------------------+--------------------+------+----------------+
| total_size        |                    | 224  |                |
+-------------------+--------------------+------+----------------+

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
| dk_usable            | Py_ssize_t | 8    | 4              |
| dk_nentries          | Py_ssize_t | 8    | 1              |
| dk_indices           | char[]     | 128  | 0x78bafe70b570 |
+----------------------+------------+------+----------------+
| dk_indices_elem_size |            |      | 1              |
| dk_kind              |            |      | GENERAL        |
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
| 0 || EMPTY      |
| 1 || EMPTY      |
| 2 || EMPTY      |
| 3 || EMPTY      |
| 4 || EMPTY      |
| 5 || EMPTY      |
| 6 || 0          |
| 7 || EMPTY      |
+---++------------+

     +-------------------------------+
     |  PyDictKeyEntry[] dk_entries  |
+---++---------+----------+----------++---------+-----------+
| n || me_hash |  me_key  | me_value || *me_key | *me_value |
+---++---------+----------+----------++---------+-----------+
| 0 ||   -0x2  | 0xad7e30 | 0xad7e70 ||    -1   |     1     |
| 1 ||         |          |          ||         |           |
| 2 ||         |          |          ||         |           |
| 3 ||         |          |          ||         |           |
| 4 ||         |          |          ||         |           |
+---++---------+----------+----------++---------+-----------+

```
<!-- docsub: end #code -->

## 2. Ключа нет в словаре

`d[0]` — ключа `0` в словаре нет. Обратите внимание:

- `hash = 0x0`, `initial i = 0`: probing начинается со слота `0`.
- `ix = dk_indices[0] = -1 (EMPTY)`: слот пуст.
- `KEY_NOT_FOUND`: probing останавливается на первом слоте `EMPTY`,
  потому что ключ не может быть дальше по цепочке проб.
- `Key was not found: 0` после таблицы.

Когда probing попадает в `EMPTY`, ключа в словаре гарантированно нет.
Именно поэтому `EMPTY` останавливает поиск, а `DUMMY` — нет.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/1_code_py314.tmpl -->
```python
d[0]
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/1_out_py314.tmpl -->
```
Probing for key 0
  hash = 0x0
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 0
  initial perturb = hash & 0xffffffffffffffff = 0x0
  next_i = (5 * i + 1 + perturb) & mask

+---------------------------------------------------+
|                   Probing steps                   |
+---+---+---------+---------------------------------+
| n | i | perturb | comment                         |
+---+---+---------+---------------------------------+
| 0 | 0 | 0x0     | ix = dk_indices[0] = -1 (EMPTY) |
|   |   |         | KEY_NOT_FOUND                   |
+---+---+---------+---------------------------------+
Key was not found: 0

```
<!-- docsub: end #code -->

## 3. Ключ найден на первом шаге

`d[-1]` — ключ `-1` есть в словаре. Обратите внимание:

- `hash = -0x2` и `initial i = hash & mask`: probing начинается со
  слота, куда был вставлен `-1`.
- `ix = dk_indices[N] = 0`: слот указывает на `dk_entries[0]`.
- `dk_entries[0] has matching hash and key -1`: и `hash`, и `key`
  совпадают, ключ найден.
- `FOUND`: probing останавливается после одного шага.

Это обычный случай: словарь держится заполненным менее чем на 2/3,
поэтому большинство поисков находит ключ на первом шаге.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/2_code_py314.tmpl -->
```python
d[-1]
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/2_out_py314.tmpl -->
```
Probing for key -1
  hash = -0x2
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 6
  initial perturb = hash & 0xffffffffffffffff = 0xfffffffffffffffe
  next_i = (5 * i + 1 + perturb) & mask

+----------------------------------------------------------------+
|                         Probing steps                          |
+---+---+-----------+--------------------------------------------+
| n | i | perturb   | comment                                    |
+---+---+-----------+--------------------------------------------+
| 0 | 6 | 0xfffffff | ix = dk_indices[6] = 0                     |
|   |   | ffffffffe | dk_entries[0] has matching hash and key -1 |
|   |   |           | FOUND                                      |
+---+---+-----------+--------------------------------------------+

```
<!-- docsub: end #code -->

## 4. Коллизия: несколько шагов probing

`d[-2]` — ключа `-2` в словаре нет, но `hash(-2) == hash(-1)`, поэтому
probing начинается с того же слота, что и для `-1`. Обратите внимание:

- `step 0`: `ix = 0`, `hash matches dk_entries[0] but key differs`.
  Слот не пуст, хэш совпадает, но ключ `-1`, а не `-2`. Probing
  продолжается.
- `next perturb` и `next i` показывают, как вычисляется следующий слот:
  `perturb >>= PERTURB_SHIFT`, затем
  `i = (5*i + 1 + perturb) & mask`.
- Шаги 1–12: тот же слот снова и снова, потому что `perturb` сохраняет
  младшие биты, которые отображаются в тот же слот. `next_i` не
  меняется, пока `perturb` не станет достаточно маленьким, чтобы
  младшие биты изменились.
- Шаг 13: `next_i` наконец меняется, и `ix = -1 (EMPTY)`, поэтому
  probing останавливается с `KEY_NOT_FOUND`.
- `Key was not found: -2` после таблицы.

Это худший случай для probing: много шагов для ключа, которого нет в
словаре. Так бывает, когда у хэша много одинаковых младших битов, а
таблица маленькая. В реальной нагрузке это редкость, но пример
показывает, почему `PERTURB_SHIFT` важен.

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/3_code_py314.tmpl -->
```python
d[-2]
```
<!-- docsub: end #code -->

Вывод:

<!-- docsub: begin #code -->
<!-- docsub: include templates/generated/examples_track_dict_probing/3_out_py314.tmpl -->
```
Probing for key -2
  hash = -0x2
  mask = 0x7 (dk_size = 8)
  initial i = hash & mask = 6
  initial perturb = hash & 0xffffffffffffffff = 0xfffffffffffffffe
  next_i = (5 * i + 1 + perturb) & mask

+-------------------------------------------------------------------------+
|                              Probing steps                              |
+----+---+-----------+----------------------------------------------------+
| n  | i | perturb   | comment                                            |
+----+---+-----------+----------------------------------------------------+
| 0  | 6 | 0xfffffff | ix = dk_indices[6] = 0                             |
|    |   | ffffffffe | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0xfffffffffffffffe >> 5 =           |
|    |   |           | 0x7ffffffffffffff                                  |
|    |   |           | next_i = (5*6 + 1 + 0x7ffffffffffffff) & 0x7 = 6   |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 1  | 6 | 0x7ffffff | ix = dk_indices[6] = 0                             |
|    |   | ffffffff  | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x7ffffffffffffff >> 5 =            |
|    |   |           | 0x3fffffffffffff                                   |
|    |   |           | next_i = (5*6 + 1 + 0x3fffffffffffff) & 0x7 = 6    |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 2  | 6 | 0x3ffffff | ix = dk_indices[6] = 0                             |
|    |   | fffffff   | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x3fffffffffffff >> 5 =             |
|    |   |           | 0x1ffffffffffff                                    |
|    |   |           | next_i = (5*6 + 1 + 0x1ffffffffffff) & 0x7 = 6     |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 3  | 6 | 0x1ffffff | ix = dk_indices[6] = 0                             |
|    |   | ffffff    | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x1ffffffffffff >> 5 =              |
|    |   |           | 0xfffffffffff                                      |
|    |   |           | next_i = (5*6 + 1 + 0xfffffffffff) & 0x7 = 6       |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 4  | 6 | 0xfffffff | ix = dk_indices[6] = 0                             |
|    |   | ffff      | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0xfffffffffff >> 5 = 0x7fffffffff   |
|    |   |           | next_i = (5*6 + 1 + 0x7fffffffff) & 0x7 = 6        |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 5  | 6 | 0x7ffffff | ix = dk_indices[6] = 0                             |
|    |   | fff       | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x7fffffffff >> 5 = 0x3ffffffff     |
|    |   |           | next_i = (5*6 + 1 + 0x3ffffffff) & 0x7 = 6         |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 6  | 6 | 0x3ffffff | ix = dk_indices[6] = 0                             |
|    |   | ff        | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x3ffffffff >> 5 = 0x1fffffff       |
|    |   |           | next_i = (5*6 + 1 + 0x1fffffff) & 0x7 = 6          |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 7  | 6 | 0x1ffffff | ix = dk_indices[6] = 0                             |
|    |   | f         | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x1fffffff >> 5 = 0xffffff          |
|    |   |           | next_i = (5*6 + 1 + 0xffffff) & 0x7 = 6            |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 8  | 6 | 0xffffff  | ix = dk_indices[6] = 0                             |
|    |   |           | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0xffffff >> 5 = 0x7ffff             |
|    |   |           | next_i = (5*6 + 1 + 0x7ffff) & 0x7 = 6             |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 9  | 6 | 0x7ffff   | ix = dk_indices[6] = 0                             |
|    |   |           | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x7ffff >> 5 = 0x3fff               |
|    |   |           | next_i = (5*6 + 1 + 0x3fff) & 0x7 = 6              |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 10 | 6 | 0x3fff    | ix = dk_indices[6] = 0                             |
|    |   |           | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x3fff >> 5 = 0x1ff                 |
|    |   |           | next_i = (5*6 + 1 + 0x1ff) & 0x7 = 6               |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 11 | 6 | 0x1ff     | ix = dk_indices[6] = 0                             |
|    |   |           | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0x1ff >> 5 = 0xf                    |
|    |   |           | next_i = (5*6 + 1 + 0xf) & 0x7 = 6                 |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 12 | 6 | 0xf       | ix = dk_indices[6] = 0                             |
|    |   |           | hash matches dk_entries[0] but key differs (entry  |
|    |   |           | key = -1)                                          |
|    |   |           | next_perturb = 0xf >> 5 = 0x0                      |
|    |   |           | next_i = (5*6 + 1 + 0x0) & 0x7 = 7                 |
|    |   |           | KEY_DIFFERS => continue probing                    |
+----+---+-----------+----------------------------------------------------+
| 13 | 7 | 0x0       | ix = dk_indices[7] = -1 (EMPTY)                    |
|    |   |           | KEY_NOT_FOUND                                      |
+----+---+-----------+----------------------------------------------------+
Key was not found: -2

```
<!-- docsub: end #code -->

<!-- docsub: begin -->
<!-- docsub: include templates/static/ru/see_also_examples_subdir.tmpl -->
## См. также

- [Документация](../../index.md) — оглавление документации.
- [Условные обозначения](../../legend.md) — C-типы, названия колонок и метаданные `_info_*`.
- [README](../../../../README.ru.md) — обзор проекта.
<!-- docsub: end -->
