#include "_set.h"
#include "_utils.h"

/* ------------------------------------------------------------------ */
/* Чтение элемента table[]                                             */
/* ------------------------------------------------------------------ */

/* Создаёт словарь с данными из одного setentry. */
static PyObject *
build_setentry_dict(setentry *entry, Py_ssize_t idx)
{
    PyObject *item = PyDict_New();
    if (item == NULL) {
        return NULL;
    }

    /* idx */
    PyObject *v = PyLong_FromSsize_t(idx);
    if (v == NULL || PyDict_SetItemString(item, "idx", v) < 0) {
        Py_XDECREF(v);
        Py_DECREF(item);
        return NULL;
    }
    Py_DECREF(v);

    /* hash */
    v = PyLong_FromSsize_t(entry->hash);
    if (v == NULL || PyDict_SetItemString(item, "hash", v) < 0) {
        Py_XDECREF(v);
        Py_DECREF(item);
        return NULL;
    }
    Py_DECREF(v);

    /* key_ptr + key (если key не NULL) */
    if (entry->key != NULL && entry->key != _PySet_Dummy) {
        if (set_ptr_field(item, entry->key, "key_ptr") < 0) {
            Py_DECREF(item);
            return NULL;
        }
        if (PyDict_SetItemString(item, "key", entry->key) < 0) {
            Py_DECREF(item);
            return NULL;
        }
    } else {
        if (PyDict_SetItemString(item, "key_ptr", Py_None) < 0 ||
            PyDict_SetItemString(item, "key", Py_None) < 0) {
            Py_DECREF(item);
            return NULL;
        }
    }

    return item;
}

/* ------------------------------------------------------------------ */
/* Построение table                                                    */
/* ------------------------------------------------------------------ */

/* Создаёт список записей из table[].
 * so — указатель на PySetObject
 *
 * Возвращает новый список словарей или NULL при ошибке.
 */
static PyObject *
build_set_table_list(PySetObject *so)
{
    PyObject *list = PyList_New(0);
    if (list == NULL) {
        return NULL;
    }

    Py_ssize_t table_size = so->mask + 1;
    for (Py_ssize_t i = 0; i < table_size; i++) {
        PyObject *item = build_setentry_dict(&so->table[i], i);
        if (item == NULL) {
            Py_DECREF(list);
            return NULL;
        }
        if (PyList_Append(list, item) < 0) {
            Py_DECREF(item);
            Py_DECREF(list);
            return NULL;
        }
        Py_DECREF(item);
    }

    return list;
}

/* Создаёт список записей из smalltable[].
 * so — указатель на PySetObject
 *
 * Возвращает новый список словарей или NULL при ошибке.
 */
static PyObject *
build_set_small_table_list(PySetObject *so)
{
    PyObject *list = PyList_New(0);
    if (list == NULL) {
        return NULL;
    }

    for (Py_ssize_t i = 0; i < PySet_MINSIZE; i++) {
        PyObject *item = build_setentry_dict(&so->smalltable[i], i);
        if (item == NULL) {
            Py_DECREF(list);
            return NULL;
        }
        if (PyList_Append(list, item) < 0) {
            Py_DECREF(item);
            Py_DECREF(list);
            return NULL;
        }
        Py_DECREF(item);
    }

    return list;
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

    /* type */
    const char *type_str = "PySetObject *";
    PyObject *v = PyUnicode_FromString(type_str);
    if (v == NULL || PyDict_SetItemString(result, "type", v) < 0) {
        Py_XDECREF(v);
        goto error;
    }
    Py_DECREF(v);

    /* set_type */
    SET_FIELD_IN(result, PyFrozenSet_Check(obj), is_frozen, PyBool_FromLong);


    
    // v = PyBool_FromLong(is_frozen);
    // if (v == NULL || PyDict_SetItemString(result, "is_frozen", v) < 0) {
    //     Py_XDECREF(v);
    //     goto error;
    // }
    // Py_DECREF(v);

    /* fill + type */
    SET_FIELD_WITH_TYPE(result, so->fill, fill, PyLong_FromSsize_t, "Py_ssize_t");

    /* used + type */
    SET_FIELD_WITH_TYPE(result, so->used, used, PyLong_FromSsize_t, "Py_ssize_t");

    /* mask + type */
    SET_FIELD_WITH_TYPE(result, so->mask, mask, PyLong_FromSsize_t, "Py_ssize_t");

    /* hash + type (только для frozenset) */
    SET_FIELD_WITH_TYPE(result, so->hash, hash, PyLong_FromSsize_t, "Py_hash_t");

    /* finger + type */
    SET_FIELD_WITH_TYPE(result, so->finger, finger, PyLong_FromSsize_t, "Py_ssize_t");

    /* table_ptr + type */
    if (set_ptr_field(result, so->table, "table_ptr") < 0) {
        goto error;
    }
    SET_FIELD_IN(result, "setentry *", table_type, PyUnicode_FromString);

    /* table */
    PyObject *table_list = build_set_table_list(so);
    if (table_list == NULL) {
        goto error;
    }
    if (PyDict_SetItemString(result, "table", table_list) < 0) {
        Py_DECREF(table_list);
        goto error;
    }
    Py_DECREF(table_list);


    /* smalltable_ptr + type + size */
    if (set_ptr_field(result, so->smalltable, "smalltable_ptr") < 0) {
        goto error;
    }

    SET_FIELD_IN(result, "setentry[]", smalltable_type, PyUnicode_FromString);
    SET_FIELD_IN(result, PySet_MINSIZE, smalltable_size, PyLong_FromSsize_t);   


    /* smalltable */
    PyObject *small_table_list = build_set_small_table_list(so);
    if (small_table_list == NULL) {
        goto error;
    }
    if (PyDict_SetItemString(result, "smalltable", small_table_list) < 0) {
        Py_DECREF(small_table_list);
        goto error;
    }
    Py_DECREF(small_table_list);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}
