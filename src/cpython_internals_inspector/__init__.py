"""cpython-internals-inspector — диагностика внутреннего устройства объектов CPython."""

from .c._core import get_structure  # type: ignore[import-not-found,import-untyped]
from .trackers.trk_dict import DictTracker
from .trackers.trk_int import IntTracker
from .trackers.trk_list import ListTracker
from .trackers.trk_set import SetTracker
from .trackers.trk_tuple import TupleTracker
from .main import inspect, show, compare


__all__ = [
    "compare",
    "inspect",
    "get_structure",
    "show",
    "DictTracker",
    "IntTracker",
    "ListTracker",
    "SetTracker",
    "TupleTracker",
]
