from dataclasses import dataclass


@dataclass
class Signal:
    """Clase base para todas las señales."""
    symbol: str

@dataclass
class BuySignal(Signal):
    """Señal para abrir una posición de compra."""
    pass

@dataclass
class SellSignal(Signal):
    """Señal para cerrar una posición."""
    pass
