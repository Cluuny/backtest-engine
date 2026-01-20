from abc import ABC, abstractmethod
from typing import List
import pandas as pd
from ..engine.events import Signal
from ..engine.portfolio import Portfolio


class Strategy(ABC):
    """
    Interfaz abstracta para una estrategia de trading.
    """

    def __init__(self, params: dict = None):
        self.params = params or {}

    @abstractmethod
    def on_candle(
        self, timestamp: pd.Timestamp, symbol: str, candle: pd.Series, portfolio: Portfolio
    ) -> List[Signal]:
        """
        Método invocado por el motor en cada nueva vela de mercado.

        Args:
            timestamp (pd.Timestamp): El timestamp de la vela.
            symbol (str): El símbolo del activo.
            candle (pd.Series): Los datos de la vela (OHLCV).
            portfolio (Portfolio): El estado actual del portfolio.

        Returns:
            List[Signal]: Una lista de señales (BuySignal, SellSignal) a ejecutar.
        """
        raise NotImplementedError

    @abstractmethod
    def reset(self):
        """
        Reinicia cualquier estado interno de la estrategia.
        Se llama antes de cada ejecución del backtest.
        """
        raise NotImplementedError
