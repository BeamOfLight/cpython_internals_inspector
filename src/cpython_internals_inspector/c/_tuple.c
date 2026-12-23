#include "_tuple.h"
#include "_utils.h"

/* ------------------------------------------------------------------ */
/* Построение ob_item и __info_values_ob_item                          */
/* ------------------------------------------------------------------ */

/* Создаёт два параллельных списка из ob_item[]:
 *   ptrs   — адреса элементов (PyObject *)
 *   values — сами значения элементов
 *
 * Оба списка имеют длину ob_size. Если элемент NULL (что для валидного
 * кортежа невозможно), в ptrs кладётся Py_None, в values — Py_None.
 *
 * Возвращает 0 при успехе, -1 при ошибке. При ошибке оба списка
 * освобождаются, а *ptrs и *values остаются NULL.
 */
static int
build_tuple_items_lists(
    PyTupleObject *tuple,
    PyObject **ptrs,
    PyObject **values)
{
    Py_ssize_t size = PyTuple_GET_SIZE((PyObject *)tuple);

    PyObject *ptrs_list = PyList_New(size);
    if (ptrs_list == NULL) {
        return -1;
    }
    PyObject *values_list = PyList_New(size);
    if (values_list == NULL) {
        Py_DECREF(ptrs_list);
        return -1;
    }

    for (Py_ssize_t i = 0; i < size; i++) {
        PyObject *item = PyTuple_GET_ITEM((PyObject *)tuple, i);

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

        /* PyList_SET_ITEM крадёт ссылку, DECREF не нужен */
        PyList_SET_ITEM(ptrs_list, i, ptr_item);
        PyList_SET_ITEM(values_list, i, value_item);
    }

    *ptrs = ptrs_list;
    *values = values_list;
    return 0;
}

/* ------------------------------------------------------------------ */
/* Построение get_tuple_structure                                      */
/* ------------------------------------------------------------------ */

PyObject *
get_tuple_structure(PyObject *self, PyObject *obj)
{
    if (!PyTuple_Check(obj)) {
        PyErr_SetString(PyExc_TypeError, "expected tuple");
        return NULL;
    }

    PyTupleObject *tuple = (PyTupleObject *)obj;

    PyObject *result = PyDict_New();
    if (result == NULL) {
        return NULL;
    }

#if PY_VERSION_HEX >= 0x030E0000  /* Python 3.14+ */
    /* ob_hash: кэш хэша кортежа (3.14+). -1 означает "не вычислен". */
    SET_FIELD_WITH_TYPE(result, tuple->ob_hash, ob_hash,
                        PyLong_FromSsize_t, "Py_hash_t", sizeof(Py_hash_t));
#endif

    /* ob_size + type */
    SET_FIELD_WITH_TYPE(result, PyTuple_GET_SIZE(obj), ob_size,
                        PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));

    /* ob_item_ptr + type */
    if (set_ptr_field(result, tuple->ob_item, "_info_ptr_ob_item") < 0) {
        goto error;
    }
    SET_FIELD_TYPE_ONLY(result, ob_item, "PyObject **", sizeof(PyObject **));

    /* ob_item: список адресов + __info_values_ob_item: список значений */
    PyObject *ptrs_list = NULL;
    PyObject *values_list = NULL;
    if (build_tuple_items_lists(tuple, &ptrs_list, &values_list) < 0) {
        goto error;
    }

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
        (Py_ssize_t)sizeof(PyObject *) * PyTuple_GET_SIZE(obj);
    SET_FIELD_IN(result, ob_item_table_size, _info_tsize_ob_item_table,
                 PyLong_FromSsize_t);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}
