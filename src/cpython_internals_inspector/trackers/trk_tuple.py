from typing import Any

from .trk_base import BaseTracker


class TupleTracker(BaseTracker[tuple[Any, ...]]):
    _target_type = tuple

    """Трекер для tuple.

    tuple неизменяем, поэтому мутирующих методов нет. Трекер полезен
    для доступа к inspect/show/get_state обёрнутого кортежа.
    """

    pass
