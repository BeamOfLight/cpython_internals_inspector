#include "_list.h"
#include "_utils.h"

/* ------------------------------------------------------------------ */
/* Построение ob_item и _info_values_ob_item                           */
/* ------------------------------------------------------------------ */

static int
build_list_items_lists(
    PyListObject *list,
    PyObject **ptrs,
    PyObject **values)
{
    Py_ssize_t size = PyList_GET_SIZE(list);
    Py_ssize_t allocated = list->allocated;

    PyObject *ptrs_list = PyList_New(allocated);
    if (ptrs_list == NULL) {
        return -1;
    }
    PyObject *values_list = PyList_New(allocated);
    if (values_list == NULL) {
        Py_DECREF(ptrs_list);
        return -1;
    }

    for (Py_ssize_t i = 0; i < allocated; i++) {
        PyObject *item = (i < size) ? list->ob_item[i] : NULL;

        PyObject *ptr_item;
        PyObject *value_item;
        if (item != NULL) {
            ptr_item = PyLong_FromVoidPtr((void *)item);
            if (ptr_item == NULL) {
                Py_DECREF(values_list);
                Py_DECREF(ptrs_list);
                return -1;
            }
            value_item = item;
            Py_INCREF(value_item);
        } else {
            ptr_item = Py_None;
            Py_INCREF(ptr_item);
            value_item = Py_None;
            Py_INCREF(value_item);
        }

        PyList_SET_ITEM(ptrs_list, i, ptr_item);
        PyList_SET_ITEM(values_list, i, value_item);
    }

    *ptrs = ptrs_list;
    *values = values_list;
    return 0;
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
                        PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));

    /* allocated + type */
    SET_FIELD_WITH_TYPE(result, list->allocated, allocated,
                        PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));

    /* ob_item_ptr + type */
    if (set_ptr_field(result, list->ob_item, "_info_ptr_ob_item") < 0) {
        goto error;
    }
    SET_FIELD_TYPE_ONLY(result, ob_item, "PyObject **", sizeof(PyObject **));

    /* ob_item: список адресов + _info_values_ob_item: список значений */
    PyObject *ptrs_list = NULL;
    PyObject *values_list = NULL;
    if (build_list_items_lists(list, &ptrs_list, &values_list) < 0) {
        goto error;
    }

    /* Тип и размер элемента ob_item */
    SET_ITEM_TYPE(result, ob_item, "PyObject *", sizeof(PyObject *));

    if (PyDict_SetItemString(result, "ob_item", ptrs_list) < 0) {
        Py_DECREF(ptrs_list);
        Py_DECREF(values_list);
        goto error;
    }
    Py_DECREF(ptrs_list);

    if (PyDict_SetItemString(result, "_info_values_ob_item", values_list) < 0) {
        Py_DECREF(values_list);
        goto error;
    }
    Py_DECREF(values_list);

    /* ob_item_table: пустое значение + размер таблицы */
    SET_FIELD_IN(result, "", ob_item_table, PyUnicode_FromString);

    Py_ssize_t ob_item_table_size =
        (Py_ssize_t)sizeof(PyObject *) * list->allocated;
    SET_FIELD_IN(result, ob_item_table_size, _info_tsize_ob_item_table,
                 PyLong_FromSsize_t);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}
