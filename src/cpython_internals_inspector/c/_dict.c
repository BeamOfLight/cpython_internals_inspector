#include "_dict.h"
#include "_utils.h"

/* ------------------------------------------------------------------ */
/* Чтение dk_indices                                                   */
/* ------------------------------------------------------------------ */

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

static int
build_dict_indices_lists(
    const char *base,
    Py_ssize_t count,
    int elem_size,
    PyObject **values,
    PyObject **labels)
{
    PyObject *values_list = PyList_New(count);
    if (values_list == NULL) {
        return -1;
    }
    PyObject *labels_list = PyList_New(count);
    if (labels_list == NULL) {
        Py_DECREF(values_list);
        return -1;
    }

    for (Py_ssize_t i = 0; i < count; i++) {
        Py_ssize_t val = read_dict_index(base, i, elem_size);

        PyObject *num = PyLong_FromSsize_t(val);
        if (num == NULL) {
            Py_DECREF(labels_list);
            Py_DECREF(values_list);
            return -1;
        }
        PyList_SET_ITEM(values_list, i, num);

        PyObject *label;
        if (val == DKIX_EMPTY) {
            label = PyUnicode_FromString("EMPTY");
        } else if (val == DKIX_DUMMY) {
            label = PyUnicode_FromString("DUMMY");
        } else {
            label = PyUnicode_FromFormat("%zd", val);
        }
        if (label == NULL) {
            Py_DECREF(labels_list);
            Py_DECREF(values_list);
            return -1;
        }
        PyList_SET_ITEM(labels_list, i, label);
    }

    *values = values_list;
    *labels = labels_list;
    return 0;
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


static const char *
dict_kind_str(uint8_t dk_kind)
{
    switch (dk_kind) {
    case DICT_KEYS_GENERAL: return "GENERAL";
    case DICT_KEYS_UNICODE: return "UNICODE";
    case DICT_KEYS_SPLIT:   return "SPLIT";
    default:                return "UNKNOWN";
    }
}


/* ------------------------------------------------------------------ */
/* Построение dk_entries и _info_values_dk_entries                     */
/* ------------------------------------------------------------------ */

/* Создаёт два параллельных списка из dk_entries[]:
 *   entries — список словарей {me_hash, me_key, me_value} (адреса)
 *   values  — список реальных значений {me_key, me_value}
 *
 * Длина обоих списков — dk_nentries + dk_usable (полная ёмкость
 * массива dk_entries[]). Слоты [dk_nentries, dk_nentries + dk_usable)
 * зарезервированы, но не заполнены — для них кладётся None.
 */
static int
build_dict_entries_lists(
    PyDictKeysObject *keys,
    PyObject **entries,
    PyObject **values)
{
    Py_ssize_t total = keys->dk_nentries + keys->dk_usable;

    PyObject *entries_list = PyList_New(0);
    if (entries_list == NULL) {
        return -1;
    }
    PyObject *values_list = PyList_New(0);
    if (values_list == NULL) {
        Py_DECREF(entries_list);
        return -1;
    }

    if (keys->dk_kind == DICT_KEYS_GENERAL) {
        PyDictKeyEntry *raw = DK_ENTRIES(keys);
        for (Py_ssize_t i = 0; i < total; i++) {
            PyObject *key = NULL;
            PyObject *value = NULL;
            Py_hash_t hash = 0;
            if (i < keys->dk_nentries) {
                key = raw[i].me_key;
                value = raw[i].me_value;
                hash = raw[i].me_hash;
            }

            if (key == NULL) {
                if (PyList_Append(entries_list, Py_None) < 0 ||
                    PyList_Append(values_list, Py_None) < 0) {
                    goto error;
                }
                continue;
            }

            PyObject *item = PyDict_New();
            if (item == NULL) {
                goto error;
            }

            PyObject *py_hash = PyLong_FromSsize_t(hash);
            if (py_hash == NULL ||
                PyDict_SetItemString(item, "me_hash", py_hash) < 0) {
                Py_XDECREF(py_hash);
                Py_DECREF(item);
                goto error;
            }
            Py_DECREF(py_hash);

            if (set_ptr_field(item, key, "me_key") < 0) {
                Py_DECREF(item);
                goto error;
            }
            if (set_ptr_field(item, value, "me_value") < 0) {
                Py_DECREF(item);
                goto error;
            }

            PyObject *value_item = PyDict_New();
            if (value_item == NULL) {
                Py_DECREF(item);
                goto error;
            }
            if (PyDict_SetItemString(value_item, "me_key", key) < 0 ||
                PyDict_SetItemString(value_item, "me_value",
                    value != NULL ? value : Py_None) < 0) {
                Py_DECREF(value_item);
                Py_DECREF(item);
                goto error;
            }

            if (PyList_Append(entries_list, item) < 0) {
                Py_DECREF(value_item);
                Py_DECREF(item);
                goto error;
            }
            Py_DECREF(item);

            if (PyList_Append(values_list, value_item) < 0) {
                Py_DECREF(value_item);
                goto error;
            }
            Py_DECREF(value_item);
        }
    } else {
        PyDictUnicodeEntry *raw = DK_UNICODE_ENTRIES(keys);
        for (Py_ssize_t i = 0; i < total; i++) {
            PyObject *key = NULL;
            PyObject *value = NULL;
            if (i < keys->dk_nentries) {
                key = raw[i].me_key;
                if (keys->dk_kind == DICT_KEYS_UNICODE) {
                    value = raw[i].me_value;
                }
            }

            if (key == NULL) {
                if (PyList_Append(entries_list, Py_None) < 0 ||
                    PyList_Append(values_list, Py_None) < 0) {
                    goto error;
                }
                continue;
            }

            PyObject *item = PyDict_New();
            if (item == NULL) {
                goto error;
            }

            if (set_ptr_field(item, key, "me_key") < 0) {
                Py_DECREF(item);
                goto error;
            }
            if (set_ptr_field(item, value, "me_value") < 0) {
                Py_DECREF(item);
                goto error;
            }

            PyObject *value_item = PyDict_New();
            if (value_item == NULL) {
                Py_DECREF(item);
                goto error;
            }
            if (PyDict_SetItemString(value_item, "me_key", key) < 0 ||
                PyDict_SetItemString(value_item, "me_value",
                    value != NULL ? value : Py_None) < 0) {
                Py_DECREF(value_item);
                Py_DECREF(item);
                goto error;
            }

            if (PyList_Append(entries_list, item) < 0) {
                Py_DECREF(value_item);
                Py_DECREF(item);
                goto error;
            }
            Py_DECREF(item);

            if (PyList_Append(values_list, value_item) < 0) {
                Py_DECREF(value_item);
                goto error;
            }
            Py_DECREF(value_item);
        }
    }

    *entries = entries_list;
    *values = values_list;
    return 0;

error:
    Py_DECREF(values_list);
    Py_DECREF(entries_list);
    return -1;
}


/* Строит словарь _info_item_struct_dk_entries */
static PyObject *
build_item_struct_desc(uint8_t dk_kind)
{
    PyObject *desc = PyDict_New();
    if (desc == NULL) {
        return NULL;
    }

    const char *type_str;
    size_t type_size;
    if (dk_kind == DICT_KEYS_GENERAL) {
        type_str = "PyDictKeyEntry";
        type_size = sizeof(PyDictKeyEntry);
    } else {
        type_str = "PyDictUnicodeEntry";
        type_size = sizeof(PyDictUnicodeEntry);
    }

    SET_FIELD_IN(desc, type_str, _info_type, PyUnicode_FromString);
    SET_FIELD_IN(desc, type_size, _info_tsize, PyLong_FromSize_t);

    if (dk_kind == DICT_KEYS_GENERAL) {
        SET_FIELD_TYPE_ONLY(desc, me_hash, "Py_hash_t", sizeof(Py_hash_t));
    }
    SET_FIELD_TYPE_ONLY(desc, me_key, "PyObject *", sizeof(PyObject *));
    SET_FIELD_TYPE_ONLY(desc, me_value, "PyObject *", sizeof(PyObject *));

    return desc;

error:
    Py_DECREF(desc);
    return NULL;
}


/* ------------------------------------------------------------------ */
/* Построение ma_keys                                                  */
/* ------------------------------------------------------------------ */

static PyObject *
build_ma_keys_dict(PyDictKeysObject *keys)
{
    PyObject *ma_keys_dict = PyDict_New();
    if (ma_keys_dict == NULL) {
        return NULL;
    }

    Py_ssize_t dk_size = (Py_ssize_t)1 << keys->dk_log2_size;
    Py_ssize_t idx_elem_size = (Py_ssize_t)1 << (keys->dk_log2_index_bytes - keys->dk_log2_size);
    Py_ssize_t index_bytes = (Py_ssize_t)1 << keys->dk_log2_index_bytes;

    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_refcnt, dk_refcnt, PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_log2_size, dk_log2_size, PyLong_FromLong, "uint8_t", sizeof(uint8_t));
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_log2_index_bytes, dk_log2_index_bytes, PyLong_FromLong, "uint8_t", sizeof(uint8_t));
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_kind, dk_kind, PyLong_FromLong, "uint8_t", sizeof(uint8_t));
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_version, dk_version, PyLong_FromUnsignedLong, "uint32_t", sizeof(uint32_t));
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_usable, dk_usable, PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));
    SET_FIELD_WITH_TYPE(ma_keys_dict, keys->dk_nentries, dk_nentries, PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));
    SET_FIELD_IN(ma_keys_dict, dict_kind_str(keys->dk_kind), _info_dk_kind, PyUnicode_FromString);
    SET_FIELD_IN(ma_keys_dict, index_elem_type_str((int)idx_elem_size), _info_dk_indices_elem_type, PyUnicode_FromString);
    SET_FIELD_IN(ma_keys_dict, (Py_ssize_t)idx_elem_size, _info_dk_indices_elem_size, PyLong_FromSsize_t);

    /* _info_dk_size и _info_dk_index_bytes */
    SET_FIELD_IN(ma_keys_dict, dk_size, _info_dk_size, PyLong_FromSsize_t);
    SET_FIELD_IN(ma_keys_dict, index_bytes, _info_dk_index_bytes, PyLong_FromSsize_t);

    if (set_ptr_field(ma_keys_dict, keys->dk_indices, "_info_ptr_dk_indices") < 0) {
        goto error;
    }

    Py_ssize_t entry_size = (keys->dk_kind == DICT_KEYS_GENERAL)
        ? (Py_ssize_t)sizeof(PyDictKeyEntry)
        : (Py_ssize_t)sizeof(PyDictUnicodeEntry);

    Py_ssize_t dk_indices_size =
        (Py_ssize_t)(index_bytes + (keys->dk_nentries + keys->dk_usable) * entry_size);

    SET_FIELD_TYPE_ONLY(ma_keys_dict, dk_indices, "char[]", dk_indices_size);

    PyObject *dk_indices_list = NULL;
    PyObject *dk_indices_labels = NULL;
    if (build_dict_indices_lists(
            keys->dk_indices, dk_size, idx_elem_size,
            &dk_indices_list, &dk_indices_labels) < 0) {
        goto error;
    }

    if (PyDict_SetItemString(ma_keys_dict, "dk_indices", dk_indices_list) < 0) {
        Py_DECREF(dk_indices_list);
        Py_DECREF(dk_indices_labels);
        goto error;
    }
    Py_DECREF(dk_indices_list);

    if (PyDict_SetItemString(ma_keys_dict, "_info_dk_indices", dk_indices_labels) < 0) {
        Py_DECREF(dk_indices_labels);
        goto error;
    }
    Py_DECREF(dk_indices_labels);

    PyObject *item_struct = build_item_struct_desc(keys->dk_kind);
    if (item_struct == NULL) {
        goto error;
    }
    if (PyDict_SetItemString(ma_keys_dict, "_info_item_struct_dk_entries",
                            item_struct) < 0) {
        Py_DECREF(item_struct);
        goto error;
    }
    Py_DECREF(item_struct);

    PyObject *keys_entries = NULL;
    PyObject *keys_values = NULL;
    if (build_dict_entries_lists(keys, &keys_entries, &keys_values) < 0) {
        goto error;
    }

    if (PyDict_SetItemString(ma_keys_dict, "dk_entries", keys_entries) < 0) {
        Py_DECREF(keys_entries);
        Py_DECREF(keys_values);
        goto error;
    }
    Py_DECREF(keys_entries);

    if (PyDict_SetItemString(ma_keys_dict, "_info_values_dk_entries", keys_values) < 0) {
        Py_DECREF(keys_values);
        goto error;
    }
    Py_DECREF(keys_values);

    return ma_keys_dict;

error:
    Py_DECREF(ma_keys_dict);
    return NULL;
}


/* ------------------------------------------------------------------ */
/* Построение values и _info_values                                    */
/* ------------------------------------------------------------------ */

static int
build_values_lists(
    PyDictValues *values_struct,
    Py_ssize_t nentries,
    Py_ssize_t total,
    PyObject **ptrs,
    PyObject **values)
{
    Py_ssize_t limit = total;
#if PY_VERSION_HEX >= 0x030D0000
    if (values_struct->capacity < limit) limit = values_struct->capacity;
    if (values_struct->size < limit) limit = values_struct->size;
#else
    if (nentries < limit) limit = nentries;
#endif

    PyObject *ptrs_list = PyList_New(0);
    if (ptrs_list == NULL) {
        return -1;
    }
    PyObject *values_list = PyList_New(0);
    if (values_list == NULL) {
        Py_DECREF(ptrs_list);
        return -1;
    }

    for (Py_ssize_t i = 0; i < total; i++) {
        PyObject *value = NULL;
        if (i < limit) {
            value = values_struct->values[i];
        }

        PyObject *ptr;
        if (value != NULL) {
            ptr = PyLong_FromVoidPtr((void *)value);
        } else {
            ptr = Py_None;
            Py_INCREF(ptr);
        }
        if (ptr == NULL) {
            Py_DECREF(values_list);
            Py_DECREF(ptrs_list);
            return -1;
        }
        if (PyList_Append(ptrs_list, ptr) < 0) {
            Py_DECREF(ptr);
            Py_DECREF(values_list);
            Py_DECREF(ptrs_list);
            return -1;
        }
        Py_DECREF(ptr);

        PyObject *val = (value != NULL) ? value : Py_None;
        if (value == NULL) {
            Py_INCREF(val);
        }
        if (PyList_Append(values_list, val) < 0) {
            Py_DECREF(val);
            Py_DECREF(values_list);
            Py_DECREF(ptrs_list);
            return -1;
        }
        Py_DECREF(val);
    }

    *ptrs = ptrs_list;
    *values = values_list;
    return 0;
}


static PyObject *
build_ma_values_dict(
    PyDictValues *values_struct,
    Py_ssize_t nentries,
    Py_ssize_t usable)
{
    if (values_struct == NULL) {
        Py_INCREF(Py_None);
        return Py_None;
    }

    PyObject *result = PyDict_New();
    if (result == NULL) {
        return NULL;
    }

#if PY_VERSION_HEX >= 0x030D0000
    SET_FIELD_WITH_TYPE(result, values_struct->capacity, capacity,
                        PyLong_FromLong, "uint8_t", sizeof(uint8_t));
    SET_FIELD_WITH_TYPE(result, values_struct->size, size,
                        PyLong_FromLong, "uint8_t", sizeof(uint8_t));
    SET_FIELD_WITH_TYPE(result, values_struct->embedded, embedded,
                        PyLong_FromLong, "uint8_t", sizeof(uint8_t));
    SET_FIELD_WITH_TYPE(result, values_struct->valid, valid,
                        PyLong_FromLong, "uint8_t", sizeof(uint8_t));
#endif

    if (set_ptr_field(result, values_struct->values, "_info_ptr_values") < 0) {
        goto error;
    }

    PyObject *values_type = PyUnicode_FromString("PyObject *");
    if (values_type == NULL ||
        PyDict_SetItemString(result, "_info_type_values", values_type) < 0) {
        Py_XDECREF(values_type);
        goto error;
    }
    Py_DECREF(values_type);

    Py_ssize_t total = nentries + usable;

    PyObject *values_ptrs = NULL;
    PyObject *values = NULL;
    if (build_values_lists(
            values_struct, nentries, total,
            &values_ptrs, &values) < 0) {
        goto error;
    }

    if (PyDict_SetItemString(result, "values", values_ptrs) < 0) {
        Py_DECREF(values_ptrs);
        Py_DECREF(values);
        goto error;
    }
    Py_DECREF(values_ptrs);

    if (PyDict_SetItemString(result, "_info_values_values", values) < 0) {
        Py_DECREF(values);
        goto error;
    }
    Py_DECREF(values);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}

/* ------------------------------------------------------------------ */
/* Поля PyDictObject                                                   */
/* ------------------------------------------------------------------ */

static int
add_dict_object_fields(PyDictObject *mp, PyObject *result)
{
    SET_FIELD_WITH_TYPE(result, mp->ma_used, ma_used,
                        PyLong_FromSsize_t, "Py_ssize_t", sizeof(Py_ssize_t));

#if PY_VERSION_HEX >= 0x030E0000
    SET_FIELD_WITH_TYPE(result, mp->_ma_watcher_tag, _ma_watcher_tag,
                        PyLong_FromUnsignedLongLong, "uint64_t",
                        sizeof(uint64_t));
#endif

#if PY_VERSION_HEX >= 0x030B0000 && PY_VERSION_HEX < 0x030E0000
    SET_FIELD_WITH_TYPE(result, mp->ma_version_tag, ma_version_tag,
                        PyLong_FromUnsignedLongLong, "uint64_t",
                        sizeof(uint64_t));
#endif

    if (set_ptr_field(result, mp->ma_keys, "_info_ptr_ma_keys") < 0) return -1;
    SET_FIELD_TYPE_ONLY(result, ma_keys, "PyDictKeysObject *", sizeof(PyDictKeysObject *));

    if (set_ptr_field(result, mp->ma_values, "_info_ptr_ma_values") < 0) return -1;
#if PY_VERSION_HEX >= 0x030D0000
    SET_FIELD_TYPE_ONLY(result, ma_values, "PyDictValues *", sizeof(PyDictValues *));
#else
    SET_FIELD_TYPE_ONLY(result, ma_values, "PyObject **", sizeof(PyObject **));
#endif

    return 0;

error:
    return -1;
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

    PyObject *result = PyDict_New();
    if (result == NULL) {
        return NULL;
    }

    if (add_dict_object_fields(mp, result) < 0) {
        Py_DECREF(result);
        return NULL;
    }

    PyObject *ma_keys_dict = build_ma_keys_dict(keys);
    if (ma_keys_dict == NULL) {
        goto error;
    }

    if (PyDict_SetItemString(result, "ma_keys", ma_keys_dict) < 0) {
        Py_DECREF(ma_keys_dict);
        goto error;
    }
    Py_DECREF(ma_keys_dict);

    PyObject *ma_values = build_ma_values_dict(
        mp->ma_values, keys->dk_nentries, keys->dk_usable);
    if (ma_values == NULL) {
        goto error;
    }
    if (PyDict_SetItemString(result, "ma_values", ma_values) < 0) {
        Py_DECREF(ma_values);
        goto error;
    }
    Py_DECREF(ma_values);

    /* ma_keys_struct на верхнем уровне.
     * Для пустого словаря (dk_nentries == 0) ma_keys — общий stub,
     * который не учитывается в sys.getsizeof({}), поэтому размер 0. */
    Py_ssize_t ma_keys_struct_size = 0;
    if (keys->dk_nentries > 0) {
        Py_ssize_t entry_size = (keys->dk_kind == DICT_KEYS_GENERAL)
            ? (Py_ssize_t)sizeof(PyDictKeyEntry)
            : (Py_ssize_t)sizeof(PyDictUnicodeEntry);
        Py_ssize_t index_bytes = (Py_ssize_t)1 << keys->dk_log2_index_bytes;
        Py_ssize_t dk_indices_size =
            (Py_ssize_t)(index_bytes + (keys->dk_nentries + keys->dk_usable) * entry_size);
        ma_keys_struct_size =
            (Py_ssize_t)sizeof(PyDictKeysObject) + dk_indices_size;
    }

    SET_FIELD_IN(result, "", _info_ma_keys_struct, PyUnicode_FromString);
    SET_FIELD_IN(result, "PyDictKeysObject", _info_type_ma_keys_struct,
                 PyUnicode_FromString);
    SET_FIELD_IN(result, ma_keys_struct_size,
                 _info_tsize_ma_keys_struct, PyLong_FromSsize_t);

    /* ma_values_struct на верхнем уровне */
    Py_ssize_t ma_values_struct_size = 0;
    if (mp->ma_values != NULL) {
#if PY_VERSION_HEX >= 0x030D0000
        ma_values_struct_size = (Py_ssize_t)sizeof(PyDictValues);
        if (mp->ma_values->capacity > 1) {
            ma_values_struct_size +=
                (Py_ssize_t)(mp->ma_values->capacity - 1) *
                (Py_ssize_t)sizeof(PyObject *);
        }
#else
        ma_values_struct_size =
            (Py_ssize_t)keys->dk_nentries * (Py_ssize_t)sizeof(PyObject *);
#endif

        SET_FIELD_IN(result, "PyDictValues", _info_type_ma_values_struct,
                     PyUnicode_FromString);
    }
    SET_FIELD_IN(result, "", _info_ma_values_struct, PyUnicode_FromString);
    SET_FIELD_IN(result, ma_values_struct_size,
                 _info_tsize_ma_values_struct, PyLong_FromSsize_t);

    return result;

error:
    Py_DECREF(result);
    return NULL;
}
