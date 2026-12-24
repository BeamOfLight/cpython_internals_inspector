#ifndef cpython_internals_inspector_UTILS_H
#define cpython_internals_inspector_UTILS_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <stdint.h>
#include <stdarg.h>
#include <string.h>
#include "pythoncapi_compat.h"


int add_common_fields(PyObject *result, PyObject *obj, const char *type_name);
int set_ptr_field(PyObject *parent, void *ptr, const char *name);


/* Вставляет значение поля в поддерево `parent` по ключу `#field`.
 * `parent` уже должен быть создан.
 */
#define SET_FIELD_IN(parent, expr, field, conv)                              \
    do {                                                                     \
        PyObject *_v = (conv)(expr);                                         \
        if (_v == NULL ||                                                    \
            PyDict_SetItemString((parent), #field, _v) < 0) {                \
            Py_XDECREF(_v);                                                  \
            goto error;                                                      \
        }                                                                    \
        Py_DECREF(_v);                                                       \
    } while (0)


/* Пишет только _info_type_<field> и _info_tsize_<field>, без значения. */
#define SET_FIELD_TYPE_ONLY(parent, field, type_str, size_expr)               \
    do {                                                                      \
        PyObject *_t = PyUnicode_FromString(type_str);                        \
        if (_t == NULL ||                                                     \
            PyDict_SetItemString((parent), "_info_type__" #field, _t) < 0) {   \
            Py_XDECREF(_t);                                                   \
            goto error;                                                       \
        }                                                                     \
        Py_DECREF(_t);                                                        \
        PyObject *_s = PyLong_FromSize_t((size_t)(size_expr));                \
        if (_s == NULL ||                                                     \
            PyDict_SetItemString((parent), "_info_tsize__" #field, _s) < 0) {  \
            Py_XDECREF(_s);                                                   \
            goto error;                                                       \
        }                                                                     \
        Py_DECREF(_s);                                                        \
    } while (0)


#define SET_FIELD_WITH_TYPE(parent, expr, field, conv, type_str, size_expr)   \
    do {                                                                      \
        SET_FIELD_IN((parent), (expr), field, conv);                          \
        SET_FIELD_TYPE_ONLY((parent), field, type_str, size_expr);            \
    } while (0)


/* Пишет _info_item_type_<field> и _info_item_tsize_<field>. */
#define SET_ITEM_TYPE(parent, field, type_str, size_expr)                     \
    do {                                                                      \
        PyObject *_t = PyUnicode_FromString(type_str);                        \
        if (_t == NULL ||                                                     \
            PyDict_SetItemString((parent), "_info_item_type__" #field, _t) < 0) { \
            Py_XDECREF(_t);                                                   \
            goto error;                                                       \
        }                                                                     \
        Py_DECREF(_t);                                                        \
        PyObject *_s = PyLong_FromSize_t((size_t)(size_expr));                \
        if (_s == NULL ||                                                     \
            PyDict_SetItemString((parent), "_info_item_tsize__" #field, _s) < 0) { \
            Py_XDECREF(_s);                                                   \
            goto error;                                                       \
        }                                                                     \
        Py_DECREF(_s);                                                        \
    } while (0)

#endif /* cpython_internals_inspector_UTILS_H */
