#include "_dict.h"
#include "_utils.h"

/* ------------------------------------------------------------------ */
/* Чтение dk_indices                                                   */
/* ------------------------------------------------------------------ */

/* Читает элемент dk_indices по индексу i.
 * base    — указатель на начало dk_indices (char dk_indices[])
 * i       — позиция в массиве индексов
 * elem_size — размер элемента в байтах (1, 2, 4 или 8)
 *
 * Возвращает значение слота: >= 0 — индекс записи в dk_entries,
 * DKIX_EMPTY (-1) или DKIX_DUMMY (-2).
 */
static Py_ssize_t
read_dict_index(const char *base, Py_ssize_t i, int elem_size)
{
    switch (elem_size) {
    case 1:
        return (Py_ssize_t)((const int8_t *)base)[i];
    case 2:
        return (Py_ssize_t)((const int16_t *)base)[i];
    case 4:
        return (Py_ssize_t)((const int32_t *)base)[i];
    default:
        return (Py_ssize_t)((const int64_t *)base)[i];
    }
}

/* Создаёт список значений из dk_indices.
 * base      — указатель на начало dk_indices (char dk_indices[])
 * count     — количество элементов (dk_size)
 * elem_size — размер элемента в байтах (1, 2, 4 или 8)
 *
 * Возвращает новый список Py_ssize_t-значений (DKIX_EMPTY/DKIX_DUMMY
 * сохраняются как -1/-2) или NULL при ошибке.
 */
static PyObject *
build_dict_indices_list(const char *base, Py_ssize_t count, int elem_size)
{
    PyObject *list = PyList_New(count);
    if (list == NULL) {
        return NULL;
    }

    for (Py_ssize_t i = 0; i < count; i++) {
        Py_ssize_t val = read_dict_index(base, i, elem_size);
        PyObject *item = PyLong_FromSsize_t(val);
        if (item == NULL) {
            Py_DECREF(list);
            return NULL;
        }
        PyList_SET_ITEM(list, i, item);
    }

    return list;
}


static const char *
index_elem_type_str(int elem_size)
{
    switch (elem_size) {
    case 1: return "int8_t";
    case 2: return "int16_t";
    case 4: return "int32_t";
    default: return "int64_t";
    }
}


/* ------------------------------------------------------------------ */
/* Построение списка записей dk_entries                                */
/* ------------------------------------------------------------------ */

/* Создаёт список записей из dk_entries.
 * keys  — указатель на PyDictKeysObject
 *
 * Возвращает новый список словарей или NULL при ошибке.
 */
static PyObject *
build_dict_entries_list(PyDictKeysObject *keys)
{
    PyObject *entries_list = PyList_New(0);
    if (entries_list == NULL) {
        return NULL;
    }

    if (keys->dk_kind == DICT_KEYS_GENERAL) {
        PyDictKeyEntry *entries = DK_ENTRIES(keys);
        for (Py_ssize_t i = 0; i < keys->dk_nentries; i++) {
            PyObject *key = entries[i].me_key;
            PyObject *value = entries[i].me_value;
            Py_hash_t hash = entries[i].me_hash;

            if (key == NULL) {
                PyList_Append(entries_list, Py_None);
                continue;
            }

            PyObject *item = PyDict_New();
            if (item == NULL) {
                goto error;
            }

            PyObject *py_hash = PyLong_FromSsize_t(hash);
            if (py_hash == NULL ||
                PyDict_SetItemString(item, "hash", py_hash) < 0) {
                Py_XDECREF(py_hash);
                Py_DECREF(item);
                goto error;
            }
            Py_DECREF(py_hash);

            if (set_ptr_field(item, key, "me_key") < 0) {
                goto error;
            }
            if (set_ptr_field(item, value, "me_value") < 0) {
                goto error;
            }

            if (PyDict_SetItemString(item, "key", key) < 0 ||
                PyDict_SetItemString(item, "value",
                    value != NULL ? value : Py_None) < 0) {
                Py_DECREF(item);
                goto error;
            }

            if (PyList_Append(entries_list, item) < 0) {
                Py_DECREF(item);
                goto error;
            }
            Py_DECREF(item);
        }
    } else {
        /* UNICODE или SPLIT */
        PyDictUnicodeEntry *entries = DK_UNICODE_ENTRIES(keys);
        for (Py_ssize_t i = 0; i < keys->dk_nentries; i++) {
            PyObject *key = entries[i].me_key;
            PyObject *value = NULL;

            if (keys->dk_kind == DICT_KEYS_UNICODE) {
                value = entries[i].me_value;
            }

            if (key == NULL) {
                PyList_Append(entries_list, Py_None);
                continue;
            }

            PyObject *item = PyDict_New();
            if (item == NULL) {
                goto error;
            }

            if (set_ptr_field(item, key, "me_key") < 0) {
                goto error;
            }
            if (set_ptr_field(item, value, "me_value") < 0) {
                goto error;
            }
            if (PyDict_SetItemString(item, "key", key) < 0 ||
                PyDict_SetItemString(item, "value",
                    value != NULL ? value : Py_None) < 0) {
                Py_DECREF(item);
                goto error;
            }

            if (PyList_Append(entries_list, item) < 0) {
                Py_DECREF(item);
                goto error;
            }
            Py_DECREF(item);
        }
    }

    return entries_list;

error:
    Py_DECREF(entries_list);
    return NULL;
}

/* ------------------------------------------------------------------ */
/* Построение ma_keys                                                  */
/* ------------------------------------------------------------------ */

/* Создаёт и заполняет словарь с данными из PyDictKeysObject.
 * keys      — указатель на PyDictKeysObject
 * dk_size   — размер таблицы индексов (1 << dk_log2_size)
 * elem_size — размер элемента dk_indices в байтах
 *
 * Возвращает новый dict или NULL при ошибке.
 */
static PyObject *
build_ma_keys_dict(PyDictKeysObject *keys,
                   Py_ssize_t dk_size,
                   int elem_size)
{
    PyObject *ma_keys_dict = PyDict_New();
    if (ma_keys_dict == NULL) {
        return NULL;
    }

    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_refcnt, dk_refcnt, PyLong_FromSsize_t, "Py_ssize_t");
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_log2_size, dk_log2_size, PyLong_FromLong, "uint8_t");
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_log2_index_bytes, dk_log2_index_bytes, PyLong_FromLong, "uint8_t");
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_kind, dk_kind, PyLong_FromLong, "uint8_t");
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_version, dk_version, PyLong_FromUnsignedLong, "uint32_t");
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_usable, dk_usable, PyLong_FromSsize_t, "Py_ssize_t");
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_nentries, dk_nentries, PyLong_FromSsize_t, "Py_ssize_t");

    /* dk_indices_elem_type: строковое имя типа элемента */
    PyObject *py_elem_type = PyUnicode_FromString(
        index_elem_type_str((int)elem_size));
    if (py_elem_type == NULL ||
        PyDict_SetItemString(ma_keys_dict,
                             "dk_indices_elem_type", py_elem_type) < 0) {
        Py_XDECREF(py_elem_type);
        goto error;
    }
    Py_DECREF(py_elem_type);

    PyObject *py_idx_elem_size = PyLong_FromSsize_t(elem_size);
    if (py_idx_elem_size == NULL ||
        PyDict_SetItemString(ma_keys_dict, "dk_indices_elem_size", py_idx_elem_size) < 0) {
        Py_XDECREF(py_idx_elem_size);
        goto error;
    }
    Py_DECREF(py_idx_elem_size);

    /* dk_indices */
    if (set_ptr_field(ma_keys_dict, keys->dk_indices, "dk_indices_ptr") < 0) {
        goto error;
    }

    PyObject *dk_indices_list = build_dict_indices_list(
        keys->dk_indices, dk_size, elem_size);
    if (dk_indices_list == NULL) {
        goto error;
    }

    if (PyDict_SetItemString(ma_keys_dict, "dk_indices", dk_indices_list) < 0) {
        Py_DECREF(dk_indices_list);
        goto error;
    }
    Py_DECREF(dk_indices_list);

    PyObject *dk_indices_type = PyUnicode_FromString("char[]");
    if (dk_indices_type == NULL || PyDict_SetItemString(ma_keys_dict, "dk_indices_type", dk_indices_type) < 0) {
        Py_XDECREF(dk_indices_type);
        goto error;
    }
    Py_DECREF(dk_indices_type);

    /* entries */
    const char *entry_type = (keys->dk_kind == DICT_KEYS_GENERAL)
        ? "PyDictKeyEntry"
        : "PyDictUnicodeEntry";
    PyObject *py_entry_type = PyUnicode_FromString(entry_type);
    if (py_entry_type == NULL ||
        PyDict_SetItemString(ma_keys_dict, "dk_entries_elem_type", py_entry_type) < 0) {
        Py_XDECREF(py_entry_type);
        goto error;
    }
    Py_DECREF(py_entry_type);

    Py_ssize_t entry_size = (keys->dk_kind == DICT_KEYS_GENERAL)
        ? (Py_ssize_t)sizeof(PyDictKeyEntry)
        : (Py_ssize_t)sizeof(PyDictUnicodeEntry);
    PyObject *py_entry_size = PyLong_FromSsize_t(entry_size);
    if (py_entry_size == NULL ||
        PyDict_SetItemString(ma_keys_dict, "dk_entries_elem_size", py_entry_size) < 0) {
        Py_XDECREF(py_entry_size);
        goto error;
    }
    Py_DECREF(py_entry_size);

    PyObject *keys_entries = build_dict_entries_list(keys);
    if (keys_entries == NULL) {
        goto error;
    }

    if (PyDict_SetItemString(ma_keys_dict, "dk_entries", keys_entries) < 0) {
        Py_DECREF(keys_entries);
        goto error;
    }
    Py_DECREF(keys_entries);

    return ma_keys_dict;

error:
    Py_DECREF(ma_keys_dict);
    return NULL;
}

/* ------------------------------------------------------------------ */
/* Построение ma_values                                                */
/* ------------------------------------------------------------------ */

/* Создаёт список значений из PyDictValues для split-словаря.
 * values_struct — указатель на PyDictValues (может быть NULL)
 * nentries      — количество записей (dk_nentries)
 *
 * Возвращает:
 *   - новый список PyObject* (NULL-значения заменены на None), если values_struct != NULL;
 *   - Py_None с инкрементированной ссылкой, если values_struct == NULL;
 *   - NULL при ошибке.
 */
/* Создаёт словарь с данными из PyDictValues для split-словаря.
 *
 * values_struct — указатель на PyDictValues (может быть NULL)
 * nentries      — число ключей в общем PyDictKeysObject (dk_nentries)
 *
 * Возвращает:
 *   - новый dict с полями capacity, size, embedded, valid, values,
 *     где values — список длиной nentries (недостающие заменены на None);
 *   - Py_None с инкрементированной ссылкой, если values_struct == NULL;
 *   - NULL при ошибке.
 */
static PyObject *
build_ma_values_dict(PyDictValues *values_struct, Py_ssize_t nentries)
{
    if (values_struct == NULL) {
        Py_INCREF(Py_None);
        return Py_None;
    }

    PyObject *result = PyDict_New();
    if (result == NULL) {
        return NULL;
    }

#if PY_VERSION_HEX >= 0x030D0000  /* 3.13+ */
    /* Поля capacity/size/embedded/valid доступны */
    SET_FIELD_WITH_TYPE(result, values_struct->capacity, capacity,
                        PyLong_FromLong, "uint8_t");
    SET_FIELD_WITH_TYPE(result, values_struct->size, size,
                        PyLong_FromLong, "uint8_t");
    SET_FIELD_WITH_TYPE(result, values_struct->embedded, embedded,
                        PyLong_FromLong, "uint8_t");
    SET_FIELD_WITH_TYPE(result, values_struct->valid, valid,
                        PyLong_FromLong, "uint8_t");

    Py_ssize_t limit = nentries;
    if (values_struct->capacity < limit) limit = values_struct->capacity;
    if (values_struct->size < limit) limit = values_struct->size;
#else
    /* 3.11–3.12: поля недоступны, читаем только values[] */
    Py_ssize_t limit = nentries;
#endif

    /* Список значений длиной nentries (позиционное соответствие ключам) */

    if (set_ptr_field(result, values_struct->values, "values_ptr") < 0) {
        goto error;
    }

    PyObject *values_type = PyUnicode_FromString("PyObject *");
    if (values_type == NULL || PyDict_SetItemString(result, "values_type", values_type) < 0) {
        Py_XDECREF(values_type);
        goto error;
    }
    Py_DECREF(values_type);

    /* values */
    PyObject *values = PyList_New(0);
    if (values == NULL) {
        goto error;
    }

    for (Py_ssize_t i = 0; i < nentries; i++) {
        PyObject *value = NULL;
        if (i < limit) {
            value = values_struct->values[i];
        }

        PyObject *item = PyDict_New();
        if (item == NULL) {
            Py_DECREF(values);
            goto error;
        }

        /* address */
        PyObject *addr;
        if (value != NULL) {
            addr = PyLong_FromVoidPtr((void *)value);
        } else {
            addr = Py_None;
            Py_INCREF(addr);
        }
        if (addr == NULL ||
            PyDict_SetItemString(item, "ptr", addr) < 0) {
            Py_XDECREF(addr);
            Py_DECREF(item);
            Py_DECREF(values);
            goto error;
        }
        Py_DECREF(addr);

        /* value */
        if (PyDict_SetItemString(item, "value",
                value != NULL ? value : Py_None) < 0) {
            Py_DECREF(item);
            Py_DECREF(values);
            goto error;
        }

        if (PyList_Append(values, item) < 0) {
            Py_DECREF(item);
            Py_DECREF(values);
            goto error;
        }
        Py_DECREF(item);
    }

    if (PyDict_SetItemString(result, "values", values) < 0) {
        Py_DECREF(values);
        goto error;
    }
    Py_DECREF(values);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}


/* Добавляет в result поля верхнего уровня PyDictObject:
 *   ma_used, ma_used_type,
 *   ma_keys_ptr, ma_keys_type,
 *   ma_values_ptr, ma_values_type.
 *
 * Возвращает 0 при успехе, -1 при ошибке (goto error не используется,
 * чтобы функция была переиспользуемой в разных контекстах).
 */
static int
add_dict_object_fields(PyDictObject *mp, PyObject *result)
{
    PyObject *v = PyUnicode_FromString("PyDictObject *");
    if (v == NULL || PyDict_SetItemString(result, "type", v) < 0) {
        Py_XDECREF(v);
        return -1;
    }
    Py_DECREF(v);

    /* ma_used + тип */
    v = PyLong_FromSsize_t(mp->ma_used);
    if (v == NULL || PyDict_SetItemString(result, "ma_used", v) < 0) {
        Py_XDECREF(v);
        return -1;
    }
    Py_DECREF(v);

    v = PyUnicode_FromString("Py_ssize_t");
    if (v == NULL || PyDict_SetItemString(result, "ma_used_type", v) < 0) {
        Py_XDECREF(v);
        return -1;
    }
    Py_DECREF(v);

    /* ma_keys_ptr + тип */
    if (set_ptr_field(result, mp->ma_keys, "ma_keys_ptr") < 0) return -1;

    v = PyUnicode_FromString("PyDictKeysObject *");
    if (v == NULL || PyDict_SetItemString(result, "ma_keys_type", v) < 0) {
        Py_XDECREF(v);
        return -1;
    }
    Py_DECREF(v);

    /* ma_values_ptr + тип */
    if (set_ptr_field(result, mp->ma_values, "ma_values_ptr") < 0) return -1;

#if PY_VERSION_HEX >= 0x030D0000
    const char *ma_values_type = "PyDictValues *";
#else
    const char *ma_values_type = "PyObject **";
#endif
    v = PyUnicode_FromString(ma_values_type);
    if (v == NULL || PyDict_SetItemString(result, "ma_values_type", v) < 0) {
        Py_XDECREF(v);
        return -1;
    }
    Py_DECREF(v);

    return 0;
}

/* ------------------------------------------------------------------ */
/* Публичный API                                                       */
/* ------------------------------------------------------------------ */

PyObject *
get_dict_structure(PyObject *self, PyObject *obj)
{
    if (!PyDict_Check(obj)) {
        PyErr_SetString(PyExc_TypeError, "expected dict");
        return NULL;
    }

    PyDictObject *mp = (PyDictObject *)obj;
    PyDictKeysObject *keys = mp->ma_keys;
    Py_ssize_t dk_size = (Py_ssize_t)1 << keys->dk_log2_size;
    Py_ssize_t idx_elem_size = (Py_ssize_t)1 << (keys->dk_log2_index_bytes - keys->dk_log2_size);

    PyObject *result = PyDict_New();
    if (result == NULL) {
        return NULL;
    }

    /* Верхний уровень: поля PyDictObject */
    if (add_dict_object_fields(mp, result) < 0) {
        Py_DECREF(result);
        return NULL;
    }


    /* Добавление ma_keys */
    PyObject *ma_keys_dict = build_ma_keys_dict(keys, dk_size, idx_elem_size);
    if (ma_keys_dict == NULL) {
        goto error;
    }

    if (PyDict_SetItemString(result, "ma_keys", ma_keys_dict) < 0) {
        Py_DECREF(ma_keys_dict);
        goto error;
    }
    Py_DECREF(ma_keys_dict);

    /* Добавление ma_values */
    PyObject *ma_values = build_ma_values_dict(mp->ma_values, keys->dk_nentries);
    if (ma_values == NULL) {
        goto error;
    }
    if (PyDict_SetItemString(result, "ma_values", ma_values) < 0) {
        Py_DECREF(ma_values);
        goto error;
    }
    Py_DECREF(ma_values);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}
