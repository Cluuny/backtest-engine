import pandas as pd
from typing import List, Dict
from ..strategies.base import Strategy
from .portfolio import Portfolio
from ..data.market_data import MarketData


class BacktestEngine:
    """
    Motor principal de backtesting.
    """

    def __init__(
        self,
        strategy: Strategy,
        market_data: MarketData,
        initial_capital: float = 10000.0,
        max_drawdown_pct: float = 0.20,
        commission_pct: float = 0.001,
    ):
        self.strategy = strategy
        self.market_data = market_data
        self.initial_capital = initial_capital
        self.max_drawdown_pct = max_drawdown_pct
        self.commission_pct = commission_pct
        
        strategy_max_positions = strategy.params.get('max_positions', 1)

        self.portfolio = Portfolio(
            initial_capital=self.initial_capital,
            commission_pct=self.commission_pct,
            max_positions=strategy_max_positions
        )
        self.results: Dict = {}

    def run(self) -> Dict:
        """
        Ejecuta el backtest.
        """
        self.strategy.reset()
        self.portfolio.reset()
        
        last_candles = {}

        for timestamp, candles in self.market_data.iter_candles():
            self.portfolio.update_equity(timestamp, candles)

            for symbol, candle in candles.items():
                signals = self.strategy.on_candle(timestamp, symbol, candle, self.portfolio)
                
                # --- LÓGICA CORREGIDA ---
                # Procesar cada señal asegurándose de usar la vela correcta
                for signal in signals:
                    signal_symbol = signal.symbol
                    # Asegurarse de que tenemos la vela para el símbolo de la señal
                    if signal_symbol in candles:
                        correct_candle = candles[signal_symbol]
                        self.portfolio.execute_signal(signal, correct_candle)
                    # else:
                        # Opcional: Loggear si no se encuentra la vela para una señal
                        # print(f"Advertencia: No se encontró vela para la señal {signal} en {timestamp}")


            if self.portfolio.check_drawdown(self.max_drawdown_pct):
                break
            
            last_candles = candles

        if last_candles:
            self.portfolio.liquidate_all_positions(last_candles)
        
        return self.portfolio.get_results()
