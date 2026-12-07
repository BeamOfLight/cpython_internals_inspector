#include "_int.h"
#include "_utils.h"

/* ------------------------------------------------------------------ */
/* Доступ к внутренностям PyLongObject (3.11 vs 3.12+)                 */
/* ------------------------------------------------------------------ */

#if PY_VERSION_HEX >= 0x030C0000
/* Python 3.12+: layout через _PyLongValue long_value.
 *
 *   lv_tag:
 *     биты 0-1 — знак: 0 положительное, 1 ноль, 2 отрицательное
 *     бит  2   — зарезервирован (immortality)
 *     биты 3+  — количество цифр (ndigits)
 */
#  define CII_LONG_HAS_LV_TAG 1
#  define CII_LONG_TAG(op)         ((op)->long_value.lv_tag)
#  define CII_LONG_DIGITS(op)      ((op)->long_value.ob_digit)
#  define CII_LONG_SIGN(op)        (int)(CII_LONG_TAG(op) & 3)
#  define CII_LONG_DIGIT_COUNT(op) ((Py_ssize_t)(CII_LONG_TAG(op) >> 3))
#else
/* Python 3.11: ob_size и ob_digit напрямую */
#  define CII_LONG_HAS_LV_TAG 0
#  define CII_LONG_DIGITS(op)      ((op)->ob_digit)
#  define CII_LONG_SIGN(op)        (Py_SIZE(op) < 0 ? 2 : (Py_SIZE(op) == 0 ? 1 : 0))
#  define CII_LONG_DIGIT_COUNT(op) (Py_SIZE(op) < 0 ? -Py_SIZE(op) : Py_SIZE(op))
#endif

/* ------------------------------------------------------------------ */
/* Построение элемента ob_digit[]                                      */
/* ------------------------------------------------------------------ */

/* Создаёт словарь с данными из одной "цифры" числа. */
static PyObject *
build_int_digit_dict(unsigned int digit, Py_ssize_t idx)
{
    PyObject *entry = PyDict_New();
    if (entry == NULL) {
        return NULL;
    }

    /* idx */
    PyObject *v = PyLong_FromSsize_t(idx);
    if (v == NULL || PyDict_SetItemString(entry, "idx", v) < 0) {
        Py_XDECREF(v);
        Py_DECREF(entry);
        return NULL;
    }
    Py_DECREF(v);

    /* digit */
    v = PyLong_FromUnsignedLong((unsigned long)digit);
    if (v == NULL || PyDict_SetItemString(entry, "digit", v) < 0) {
        Py_XDECREF(v);
        Py_DECREF(entry);
        return NULL;
    }
    Py_DECREF(v);

    return entry;
}

/* ------------------------------------------------------------------ */
/* Построение ob_digit[]                                               */
/* ------------------------------------------------------------------ */

/* Создаёт список "цифр" из ob_digit[].
 * op — указатель на PyLongObject
 *
 * Возвращает новый список словарей или NULL при ошибке.
 */
static PyObject *
build_int_digits_list(PyLongObject *op)
{
    PyObject *result = PyList_New(0);
    if (result == NULL) {
        return NULL;
    }

    Py_ssize_t ndigits = CII_LONG_DIGIT_COUNT(op);
    if (ndigits == 0) {
        /* Число 0: одна "цифра" со значением 0 */
        PyObject *entry = build_int_digit_dict(0, 0);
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
        return result;
    }

    for (Py_ssize_t i = 0; i < ndigits; i++) {
        PyObject *entry = build_int_digit_dict(
            (unsigned int)CII_LONG_DIGITS(op)[i], i);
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
/* Построение get_int_structure                                        */
/* ------------------------------------------------------------------ */

PyObject *
get_int_structure(PyObject *self, PyObject *obj)
{
    if (!PyLong_Check(obj)) {
        PyErr_SetString(PyExc_TypeError, "expected int");
        return NULL;
    }

    PyLongObject *op = (PyLongObject *)obj;

    PyObject *result = PyDict_New();
    if (result == NULL) {
        return NULL;
    }

    /* ndigits — общее поле для всех версий (вычисляется по-разному) */
    Py_ssize_t ndigits = CII_LONG_DIGIT_COUNT(op);
    SET_FIELD_IN(result, ndigits, ndigits, PyLong_FromSsize_t);

    /* sign — общее поле (вычисляется по-разному) */
    int sign = CII_LONG_SIGN(op);
    SET_FIELD_IN(result, sign, sign, PyLong_FromLong);

#if CII_LONG_HAS_LV_TAG
    /* Python 3.12+: показываем lv_tag как отдельное поле */
    SET_FIELD_WITH_TYPE(result, CII_LONG_TAG(op), lv_tag,
                        PyLong_FromUnsignedLongLong, "uintptr_t");

    /* Поясняющие поля: что именно закодировано в lv_tag */
    PyObject *v = PyLong_FromLong((long)(CII_LONG_TAG(op) & 3));
    if (v == NULL || PyDict_SetItemString(result, "lv_tag_sign_bits", v) < 0) {
        Py_XDECREF(v);
        goto error;
    }
    Py_DECREF(v);

    v = PyLong_FromSsize_t((Py_ssize_t)(CII_LONG_TAG(op) >> 3));
    if (v == NULL || PyDict_SetItemString(result, "lv_tag_digit_count", v) < 0) {
        Py_XDECREF(v);
        goto error;
    }
    Py_DECREF(v);

    /* Указатель на массив цифр */
    if (set_ptr_field(result, CII_LONG_DIGITS(op), "ob_digit_ptr") < 0) {
        goto error;
    }
    SET_FIELD_IN(result, "digit *", ob_digit_type, PyUnicode_FromString);
#else
    /* Python 3.11: показываем ob_size напрямую */
    SET_FIELD_WITH_TYPE(result, Py_SIZE(op), ob_size,
                        PyLong_FromSsize_t, "Py_ssize_t");

    /* Указатель на массив цифр */
    if (set_ptr_field(result, CII_LONG_DIGITS(op), "ob_digit_ptr") < 0) {
        goto error;
    }
    SET_FIELD_IN(result, "digit *", ob_digit_type, PyUnicode_FromString);
#endif

    /* Общие поля: размер digit и бит на digit */
    SET_FIELD_IN(result, sizeof(digit), digit_size, PyLong_FromSize_t);
    SET_FIELD_IN(result, PyLong_SHIFT, bits_per_digit, PyLong_FromLong);

    /* Массив цифр */
    PyObject *digits_list = build_int_digits_list(op);
    if (digits_list == NULL) {
        goto error;
    }
    if (PyDict_SetItemString(result, "ob_digit", digits_list) < 0) {
        Py_DECREF(digits_list);
        goto error;
    }
    Py_DECREF(digits_list);

    /* Явно сообщаем, какой layout используется */
    const char *layout_name;
#if CII_LONG_HAS_LV_TAG
    layout_name = "compact (_PyLongValue with lv_tag)";
#else
    layout_name = "legacy (ob_size + ob_digit)";
#endif
    PyObject *layout = PyUnicode_FromString(layout_name);
    if (layout == NULL || PyDict_SetItemString(result, "layout", layout) < 0) {
        Py_XDECREF(layout);
        goto error;
    }
    Py_DECREF(layout);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}
