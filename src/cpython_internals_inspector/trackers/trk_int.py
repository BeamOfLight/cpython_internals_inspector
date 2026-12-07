from .trk_base import BaseTracker


class IntTracker(BaseTracker[int]):
    """Трекер для int.

    int неизменяем, поэтому мутирующих методов нет. Трекер полезен
    для доступа к inspect/show/get_state обёрнутого числа.
    """

    pass
