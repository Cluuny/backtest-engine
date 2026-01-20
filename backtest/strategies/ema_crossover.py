import pandas as pd
import talib
from typing import List, Dict

from .base import Strategy
from ..engine.events import Signal, BuySignal, SellSignal
from ..engine.portfolio import Portfolio

class EmaCrossoverStrategy(Strategy):
    """
    Estrategia Clásica de Cruce de EMAs (Exponential Moving Averages).
    
    Lógica:
    - Compra (BuySignal): Cuando la EMA rápida cruza por ENCIMA de la EMA lenta.
    - Venta (SellSignal): Cuando la EMA rápida cruza por DEBAJO de la EMA lenta.
    """

    def __init__(self, params: dict):
        super().__init__(params)
        # Parámetros configurables con valores por defecto 9 y 21
        self.short_period = int(params.get('short_period', 9))
        self.long_period = int(params.get('long_period', 21))
        
        # Historial de precios por símbolo
        self.history: Dict[str, List[float]] = {}

    def reset(self):
        """Reinicia el estado de la estrategia."""
        self.history = {}

    def on_candle(self, timestamp: pd.Timestamp, symbol: str, candle: pd.Series, portfolio: Portfolio) -> List[Signal]:
        """
        Analiza cada vela para detectar cruces de medias.
        """
        # Inicializar historial para el símbolo si no existe
        if symbol not in self.history:
            self.history[symbol] = []

        # Añadir precio de cierre al historial
        self.history[symbol].append(candle['close'])

        signals: List[Signal] = []
        
        # Necesitamos suficientes datos para calcular la EMA larga
        # TA-Lib necesita un poco más de datos que el periodo para estabilizarse, pero el periodo es el mínimo estricto.
        if len(self.history[symbol]) < self.long_period + 1:
            return signals

        # Convertir historial a numpy array para TA-Lib
        closes = pd.Series(self.history[symbol]).to_numpy()

        # Calcular EMAs usando TA-Lib
        ema_short = talib.EMA(closes, timeperiod=self.short_period)
        ema_long = talib.EMA(closes, timeperiod=self.long_period)

        # Obtener valores actuales y previos para detectar el cruce
        curr_short = ema_short[-1]
        curr_long = ema_long[-1]
        prev_short = ema_short[-2]
        prev_long = ema_long[-2]

        # Validar que los valores no sean NaN
        if pd.isna(curr_short) or pd.isna(curr_long) or pd.isna(prev_short) or pd.isna(prev_long):
            return signals

        # --- LÓGICA DE CRUCE ---

        # 1. Cruce Alcista (Golden Cross) -> COMPRA
        # La rápida estaba abajo o igual, y ahora está arriba
        if prev_short <= prev_long and curr_short > curr_long:
            # Solo compramos si no tenemos posición (para evitar duplicar)
            if symbol not in portfolio.positions:
                signals.append(BuySignal(symbol))

        # 2. Cruce Bajista (Death Cross) -> VENTA
        # La rápida estaba arriba o igual, y ahora está abajo
        elif prev_short >= prev_long and curr_short < curr_long:
            # Solo vendemos si tenemos posición
            if symbol in portfolio.positions:
                signals.append(SellSignal(symbol))

        return signals
