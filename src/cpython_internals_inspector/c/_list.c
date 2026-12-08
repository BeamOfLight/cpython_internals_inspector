#include "_list.h"
#include "_utils.h"

/* ------------------------------------------------------------------ */
/* Построение элемента ob_item[]                                       */
/* ------------------------------------------------------------------ */

/* Создаёт словарь с данными из одного элемента ob_item. */
static PyObject *
build_list_item_dict(PyObject *item, Py_ssize_t idx)
{
    PyObject *entry = PyDict_New();
    if (entry == NULL) {
        return NULL;
    }

    /* ptr + value */
    if (item != NULL) {
        if (set_ptr_field(entry, item, "_info_ptr") < 0) {
            Py_DECREF(entry);
            return NULL;
        }
        if (PyDict_SetItemString(entry, "value", item) < 0) {
            Py_DECREF(entry);
            return NULL;
        }
    } else {
        /* Теоретически item не должен быть NULL для валидного списка,
         * но защитная ветка не вредит. */
        if (PyDict_SetItemString(entry, "_info_ptr", Py_None) < 0 ||
            PyDict_SetItemString(entry, "value", Py_None) < 0) {
            Py_DECREF(entry);
            return NULL;
        }
    }

    return entry;
}

/* ------------------------------------------------------------------ */
/* Построение ob_item                                                  */
/* ------------------------------------------------------------------ */

/* Создаёт список записей из ob_item[].
 * list — указатель на PyListObject
 *
 * Возвращает новый список словарей или NULL при ошибке.
 */
static PyObject *
build_list_items_list(PyListObject *list)
{
    PyObject *result = PyList_New(0);
    if (result == NULL) {
        return NULL;
    }

    Py_ssize_t size = PyList_GET_SIZE(list);
    for (Py_ssize_t i = 0; i < size; i++) {
        PyObject *item = PyList_GET_ITEM(list, i);
        PyObject *entry = build_list_item_dict(item, i);
        if (entry == NULL) {
            Py_DECREF(result);
            return NULL;
        }
        if (PyList_Append(result, entry) < 0) {
            Py_DECREF(entry);
            Py_DECREF(result);
            return NULL;
        }
        Py_DECREF(entry);
    }

    return result;
}

/* ------------------------------------------------------------------ */
/* Построение get_list_structure                                       */
/* ------------------------------------------------------------------ */

PyObject *
get_list_structure(PyObject *self, PyObject *obj)
{
    if (!PyList_Check(obj)) {
        PyErr_SetString(PyExc_TypeError, "expected list");
        return NULL;
    }

    PyListObject *list = (PyListObject *)obj;

    PyObject *result = PyDict_New();
    if (result == NULL) {
        return NULL;
    }

    /* ob_size + type */
    SET_FIELD_WITH_TYPE(result, PyList_GET_SIZE(list), ob_size,
                        PyLong_FromSsize_t, "Py_ssize_t");

    /* allocated + type */
    SET_FIELD_WITH_TYPE(result, list->allocated, allocated,
                        PyLong_FromSsize_t, "Py_ssize_t");

    /* ob_item_ptr + type */
    if (set_ptr_field(result, list->ob_item, "ob_item_ptr") < 0) {
        goto error;
    }
    SET_FIELD_IN(result, "PyObject **", ob_item_type, PyUnicode_FromString);

    /* ob_item */
    PyObject *items_list = build_list_items_list(list);
    if (items_list == NULL) {
        goto error;
    }
    if (PyDict_SetItemString(result, "ob_item", items_list) < 0) {
        Py_DECREF(items_list);
        goto error;
    }
    Py_DECREF(items_list);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}
