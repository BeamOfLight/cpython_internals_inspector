from pprint import pprint
from .c._core import get_structure  # type: ignore[import-not-found,import-untyped]
from .formatters.fmt_dict import DictFormatter
from .formatters.fmt_int import IntFormatter
from .formatters.fmt_list import ListFormatter
from .formatters.fmt_set import SetFormatter
from .formatters.fmt_tuple import TupleFormatter
from .trackers.diff import compare_states
from .types import Inspectable


def inspect(obj: Inspectable, /, *, show_comments: bool = False) -> str:
    """
    Вернуть внутреннюю структуру объекта с форматированием

    Args:
        obj: Объект для инспекции.
        show_comments: Добавлять ли колонку с комментариями к полям.
    """
    if isinstance(obj, dict):
        return DictFormatter(obj, show_comments=show_comments).inspect()
    elif isinstance(obj, int):
        return IntFormatter(obj, show_comments=show_comments).inspect()
    elif isinstance(obj, list):
        return ListFormatter(obj, show_comments=show_comments).inspect()
    elif isinstance(obj, (frozenset, set)):
        return SetFormatter(obj, show_comments=show_comments).inspect()
    elif isinstance(obj, tuple):
        return TupleFormatter(obj, show_comments=show_comments).inspect()
    raise TypeError(f"Unsupported type: {type(obj).__name__}")


def show(obj: Inspectable, /, *, show_comments: bool = False) -> None:
    """
    Отобразить внутреннюю структуру объекта с форматированием

    Args:
        obj: Объект для инспекции.
        show_comments: Добавлять ли колонку с комментариями к полям.
    """
    print(inspect(obj, show_comments=show_comments))


def show_structure(obj: Inspectable, /) -> None:
    """
    Отобразить структуру данных, доставаемой из C

    Комментарии к полям не выводятся (в отличие от inspect/show).
    """
    pprint(get_structure(obj))


def compare(obj1: Inspectable, obj2: Inspectable, /, show_info: bool = True) -> None:
    """Сравнить внутренние структуры двух объектов и отобразить diff.

    Оба объекта должны быть одного типа. Если типы разные, DeepDiff
    покажет разницу в type/type_py, но это обычно не то, что нужно,
    поэтому проверяем явно.

    Комментарии к полям не выводятся (в отличие от inspect/show).
    """
    if type(obj1) is not type(obj2):
        raise TypeError(
            f"compare() expects objects of the same type: "
            f"{type(obj1).__name__} vs {type(obj2).__name__}"
        )
    print(compare_states(get_structure(obj1), get_structure(obj2), show_info)[0])
