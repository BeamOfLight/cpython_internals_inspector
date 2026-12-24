#include "_set.h"
#include "_utils.h"

/* ------------------------------------------------------------------ */
/* Чтение элемента setentry                                            */
/* ------------------------------------------------------------------ */

/* Создаёт словарь с данными из одного setentry: hash и key (адрес).
 * Реальный ключ возвращается отдельно, через out_value.
 *
 * Если entry->key == NULL или entry->key == _PySet_Dummy, в словарь
 * кладётся key=None, а в *out_value — Py_None.
 *
 * Возвращает новый dict или NULL при ошибке. При успехе *out_value
 * содержит новую ссылку (реальный ключ или Py_None), которую
 * вызывающий должен освободить.
 */
static PyObject *
build_setentry_dict(setentry *entry, PyObject **out_value)
{
    PyObject *item = PyDict_New();
    if (item == NULL) {
        return NULL;
    }

    /* hash */
    PyObject *v = PyLong_FromSsize_t(entry->hash);
    if (v == NULL || PyDict_SetItemString(item, "hash", v) < 0) {
        Py_XDECREF(v);
        Py_DECREF(item);
        return NULL;
    }
    Py_DECREF(v);

    /* реальный ключ: NULL для пустого слота, _PySet_Dummy для удалённого */
    PyObject *key = NULL;
    if (entry->key != NULL && entry->key != _PySet_Dummy) {
        key = entry->key;
    }

    /* key (адрес) или None для пустого/удалённого слота */
    PyObject *ptr;
    if (key != NULL) {
        ptr = PyLong_FromVoidPtr((void *)key);
    } else {
        ptr = Py_None;
        Py_INCREF(ptr);
    }
    if (ptr == NULL) {
        Py_DECREF(item);
        return NULL;
    }

    /* "key" хранит адрес (имя как у setentry.key), а не сам ключ */
    if (PyDict_SetItemString(item, "key", ptr) < 0) {
        Py_DECREF(ptr);
        Py_DECREF(item);
        return NULL;
    }
    Py_DECREF(ptr);

    /* реальный ключ в out_value */
    if (key != NULL) {
        Py_INCREF(key);
        *out_value = key;
    } else {
        *out_value = Py_None;
        Py_INCREF(*out_value);
    }

    return item;
}

/* ------------------------------------------------------------------ */
/* Построение table и _info_values__table                               */
/* ------------------------------------------------------------------ */

/* Создаёт два параллельных списка из table[]:
 *   entries — список словарей {hash, key} (key — адрес)
 *   values  — список реальных ключей (PyObject * или None)
 *
 * Длина обоих списков — mask + 1.
 *
 * Возвращает 0 при успехе, -1 при ошибке.
 */
static int
build_set_table_lists(
    PySetObject *so,
    PyObject **entries,
    PyObject **values)
{
    Py_ssize_t table_size = so->mask + 1;

    PyObject *entries_list = PyList_New(table_size);
    if (entries_list == NULL) {
        return -1;
    }
    PyObject *values_list = PyList_New(table_size);
    if (values_list == NULL) {
        Py_DECREF(entries_list);
        return -1;
    }

    for (Py_ssize_t i = 0; i < table_size; i++) {
        PyObject *value = NULL;
        PyObject *entry = build_setentry_dict(&so->table[i], &value);
        if (entry == NULL) {
            Py_DECREF(values_list);
            Py_DECREF(entries_list);
            return -1;
        }
        /* PyList_SET_ITEM крадёт ссылку, DECREF не нужен */
        PyList_SET_ITEM(entries_list, i, entry);
        PyList_SET_ITEM(values_list, i, value);
    }

    *entries = entries_list;
    *values = values_list;
    return 0;
}

/* ------------------------------------------------------------------ */
/* Построение smalltable и _info_values__smalltable                     */
/* ------------------------------------------------------------------ */

/* Создаёт два параллельных списка из smalltable[]:
 *   entries — список словарей {hash, key} (key — адрес)
 *   values  — список реальных ключей (PyObject * или None)
 *
 * Длина обоих списков — PySet_MINSIZE.
 *
 * Возвращает 0 при успехе, -1 при ошибке.
 */
static int
build_set_small_table_lists(
    PySetObject *so,
    PyObject **entries,
    PyObject **values)
{
    PyObject *entries_list = PyList_New(PySet_MINSIZE);
    if (entries_list == NULL) {
        return -1;
    }
    PyObject *values_list = PyList_New(PySet_MINSIZE);
    if (values_list == NULL) {
        Py_DECREF(entries_list);
        return -1;
    }

    for (Py_ssize_t i = 0; i < PySet_MINSIZE; i++) {
        PyObject *value = NULL;
        PyObject *entry = build_setentry_dict(&so->smalltable[i], &value);
        if (entry == NULL) {
            Py_DECREF(values_list);
            Py_DECREF(entries_list);
            return -1;
        }
        PyList_SET_ITEM(entries_list, i, entry);
        PyList_SET_ITEM(values_list, i, value);
    }

    *entries = entries_list;
    *values = values_list;
    return 0;
}


/* Строит словарь _info_item_struct__setentry:
 *   {
 *     "_info_type":       "setentry",
 *     "_info_tsize":      sizeof(setentry),
 *     "_info_type__hash":  "Py_hash_t", "_info_tsize__hash": N,
 *     "_info_type_key":   "PyObject *", "_info_tsize_key": N,
 *   }
 *
 * Возвращает новый dict или NULL при ошибке.
 */
static PyObject *
build_setentry_struct_desc(void)
{
    PyObject *desc = PyDict_New();
    if (desc == NULL) {
        return NULL;
    }

    SET_FIELD_IN(desc, "setentry", _info_type, PyUnicode_FromString);
    SET_FIELD_IN(desc, sizeof(setentry), _info_tsize, PyLong_FromSize_t);

    SET_FIELD_TYPE_ONLY(desc, hash, "Py_hash_t", sizeof(Py_hash_t));
    SET_FIELD_TYPE_ONLY(desc, key, "PyObject *", sizeof(PyObject *));

    return desc;

error:
    Py_DECREF(desc);
    return NULL;
}


/* ------------------------------------------------------------------ */
/* Построение get_set_structure                                        */
/* ------------------------------------------------------------------ */

PyObject *
get_set_structure(PyObject *self, PyObject *obj)
{
    if (!PyAnySet_Check(obj)) {
        PyErr_SetString(PyExc_TypeError, "expected set or frozenset");
        return NULL;
    }

    PySetObject *so = (PySetObject *)obj;

    PyObject *result = PyDict_New();
    if (result == NULL) {
        return NULL;
    }

    /* fill + type */
    SET_FIELD_WITH_TYPE(result, so->fill, fill, PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));

    /* used + type */
    SET_FIELD_WITH_TYPE(result, so->used, used, PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));

    /* mask + type */
    SET_FIELD_WITH_TYPE(result, so->mask, mask, PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));

    /* hash + type (только для frozenset) */
    SET_FIELD_WITH_TYPE(result, so->hash, hash, PyLong_FromSsize_t, "Py_hash_t", sizeof(Py_hash_t));

    /* finger + type */
    SET_FIELD_WITH_TYPE(result, so->finger, finger, PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));

    /* table_ptr + type */
    if (set_ptr_field(result, so->table, "_info_ptr__table") < 0) {
        goto error;
    }
    SET_FIELD_TYPE_ONLY(result, table, "setentry *", sizeof(setentry *));

    if (set_ptr_field(result, so->weakreflist, "_info_ptr__weakreflist") < 0) {
        goto error;
    }
    SET_FIELD_TYPE_ONLY(result, weakreflist, "PyObject *", sizeof(PyObject *));

    /* table: список {hash, key (адрес)} + _info_values__table: реальные ключи */
    PyObject *table_entries = NULL;
    PyObject *table_values = NULL;
    if (build_set_table_lists(so, &table_entries, &table_values) < 0) {
        goto error;
    }

    if (PyDict_SetItemString(result, "table", table_entries) < 0) {
        Py_DECREF(table_entries);
        Py_DECREF(table_values);
        goto error;
    }
    Py_DECREF(table_entries);

    if (PyDict_SetItemString(result, "_info_values__table", table_values) < 0) {
        Py_DECREF(table_values);
        goto error;
    }
    Py_DECREF(table_values);

    /* smalltable_ptr + type + size */
    if (set_ptr_field(result, so->smalltable, "_info_ptr__smalltable") < 0) {
        goto error;
    }

    SET_FIELD_TYPE_ONLY(result, smalltable, "setentry[]", PySet_MINSIZE * sizeof(setentry));
    SET_FIELD_IN(result, PySet_MINSIZE, _info_bytes__smalltable, PyLong_FromSsize_t);

    /* smalltable: список {hash, key (адрес)} + _info_values__smalltable: реальные ключи */
    PyObject *small_entries = NULL;
    PyObject *small_values = NULL;
    if (build_set_small_table_lists(so, &small_entries, &small_values) < 0) {
        goto error;
    }

    if (PyDict_SetItemString(result, "smalltable", small_entries) < 0) {
        Py_DECREF(small_entries);
        Py_DECREF(small_values);
        goto error;
    }
    Py_DECREF(small_entries);

    if (PyDict_SetItemString(result, "_info_values__smalltable", small_values) < 0) {
        Py_DECREF(small_values);
        goto error;
    }
    Py_DECREF(small_values);

    PyObject *item_struct = build_setentry_struct_desc();
    if (item_struct == NULL) {
        goto error;
    }
    if (PyDict_SetItemString(result, "_info_item_struct__setentry", item_struct) < 0) {
        Py_DECREF(item_struct);
        goto error;
    }
    Py_DECREF(item_struct);

    /* table_table: пустое значение + размер таблицы.
     * Если set использует smalltable (so->table == so->smalltable),
     * отдельная table[] не выделена — размер 0. */
    SET_FIELD_IN(result, "", table_table, PyUnicode_FromString);

    Py_ssize_t table_table_size = 0;
    if (so->table != so->smalltable) {
        table_table_size =
            (Py_ssize_t)sizeof(setentry) * (so->mask + 1);
    }
    SET_FIELD_IN(result, table_table_size, _info_bytes__table,
                 PyLong_FromSsize_t);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}
