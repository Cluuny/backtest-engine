from typing import List, Dict
import pandas as pd
from .position import Position
from .events import BuySignal, SellSignal
from .metrics import calculate_metrics


class Portfolio:
    """
    Gestiona el estado del portfolio, incluyendo capital, posiciones y métricas.
    """

    def __init__(self, initial_capital: float, commission_pct: float, max_positions: int = 1):
        self.initial_capital = initial_capital
        self.commission_pct = commission_pct
        self.max_positions = max_positions
        self.reset()

    def reset(self):
        """
        Reinicia el estado del portfolio a su estado inicial.
        """
        self.balance = self.initial_capital
        self.positions: Dict[str, Position] = {}
        self.equity_curve = pd.Series(dtype=float)
        # Inicializar la curva con el capital inicial en un timestamp base
        self.equity_curve[pd.to_datetime(0, unit='s')] = self.initial_capital
        self.max_equity = self.initial_capital
        self.drawdown = 0.0
        self.trades = []

    def update_equity(self, timestamp: pd.Timestamp, current_prices: Dict[str, pd.Series]):
        """
        Calcula y actualiza el valor total del portfolio (equity) en un timestamp.
        """
        for symbol, position in self.positions.items():
            if symbol in current_prices:
                position.update_value(current_prices[symbol]['close'])

        current_equity = self.balance
        for position in self.positions.values():
            current_equity += position.current_value

        self.equity_curve[timestamp] = current_equity
        
        if current_equity > self.max_equity:
            self.max_equity = current_equity
        
        self.drawdown = (self.max_equity - current_equity) / self.max_equity if self.max_equity > 0 else 0

    def check_drawdown(self, max_drawdown_pct: float) -> bool:
        """
        Comprueba si el drawdown actual excede el máximo permitido.
        """
        return self.drawdown > max_drawdown_pct

    def execute_signal(self, signal, candle):
        """
        Ejecuta una señal de compra o venta.
        """
        symbol = signal.symbol
        
        if isinstance(signal, BuySignal):
            if symbol not in self.positions:
                equity = self.equity_curve.iloc[-1] if not self.equity_curve.empty else self.initial_capital
                capital_per_position = equity / self.max_positions
                capital_to_use = min(capital_per_position, self.balance)

                position_size = (capital_to_use / (1 + self.commission_pct)) / candle['close']
                
                cost = position_size * candle['close']
                total_debit = cost * (1 + self.commission_pct)

                if self.balance >= total_debit and position_size > 0:
                    self.balance -= total_debit
                    new_position = Position(symbol, position_size, candle['close'])
                    self.positions[symbol] = new_position
                    self.trades.append({
                        'timestamp': candle.name,
                        'symbol': symbol,
                        'type': 'BUY',
                        'size': position_size,
                        'price': candle['close']
                    })

        elif isinstance(signal, SellSignal):
            if symbol in self.positions:
                position = self.positions.pop(symbol)
                revenue = position.size * candle['close'] * (1 - self.commission_pct)
                self.balance += revenue
                self.trades.append({
                    'timestamp': candle.name,
                    'symbol': symbol,
                    'type': 'SELL',
                    'size': position.size,
                    'price': candle['close']
                })

    def liquidate_all_positions(self, last_candles: Dict[str, pd.Series]):
        """
        Cierra todas las posiciones abiertas al precio de la última vela disponible.
        """
        symbols_to_liquidate = list(self.positions.keys())
        for symbol in symbols_to_liquidate:
            if symbol in last_candles:
                position = self.positions.pop(symbol)
                candle = last_candles[symbol]
                revenue = position.size * candle['close'] * (1 - self.commission_pct)
                self.balance += revenue
                self.trades.append({
                    'timestamp': candle.name,
                    'symbol': symbol,
                    'type': 'SELL',
                    'size': position.size,
                    'price': candle['close']
                })
        
        # --- CORRECCIÓN DEL BUG DE LA CURVA DE EQUITY ---
        # Añadir un punto final a la curva de equity para registrar el estado post-liquidación.
        if not self.equity_curve.empty:
            last_timestamp = self.equity_curve.index[-1]
            final_timestamp = last_timestamp + pd.Timedelta(seconds=1) # Un segundo después del final
            self.equity_curve[final_timestamp] = self.balance

    def get_results(self) -> Dict:
        """
        Calcula y devuelve las métricas finales del backtest.
        """
        # Eliminar el punto inicial artificial si hay más datos
        if len(self.equity_curve) > 1:
            self.equity_curve = self.equity_curve.drop(self.equity_curve.index[0])
        return calculate_metrics(self)
