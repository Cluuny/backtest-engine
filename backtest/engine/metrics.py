from typing import Dict, List
import numpy as np
import pandas as pd

def calculate_metrics(portfolio) -> Dict:
    """
    Calcula un diccionario de métricas de rendimiento a partir del estado final del portfolio.
    Incluye un log detallado de las operaciones y métricas avanzadas.
    """
    trades_df = pd.DataFrame(portfolio.trades)
    if not trades_df.empty:
        trades_df['timestamp'] = pd.to_datetime(trades_df['timestamp'])
        trades_df = trades_df.sort_values(by='timestamp').reset_index(drop=True)

    equity_curve = portfolio.equity_curve
    if equity_curve.empty or len(equity_curve) < 2:
        return {
            "total_return_pct": 0, "max_drawdown_pct": 0, "final_balance": portfolio.initial_capital,
            "num_trades": 0, "profit_factor": 0, "sharpe_ratio": 0, "sortino_ratio": 0, "win_rate_pct": 0,
            "equity_curve": pd.Series(), "trade_log": pd.DataFrame()
        }

    # Métricas básicas
    final_balance = equity_curve.iloc[-1]
    total_return_pct = (final_balance / portfolio.initial_capital - 1) * 100
    num_trades = len(trades_df)

    # Drawdown
    peak = equity_curve.cummax()
    drawdown = (equity_curve - peak) / peak
    max_drawdown_pct = drawdown.min() * 100

    # Métricas de rentabilidad por operación
    gains = 0
    losses = 0
    wins = 0
    
    if num_trades > 0:
        for symbol, group in trades_df.groupby('symbol'):
            buy_trades = group[group['type'] == 'BUY'].sort_values('timestamp').to_dict('records')
            sell_trades = group[group['type'] == 'SELL'].sort_values('timestamp').to_dict('records')

            for i in range(min(len(buy_trades), len(sell_trades))):
                buy = buy_trades[i]
                sell = sell_trades[i]
                profit = (sell['price'] - buy['price']) * buy['size']
                
                if profit > 0:
                    gains += profit
                    wins += 1
                else:
                    losses += abs(profit)
    
    profit_factor = gains / losses if losses > 0 else np.inf
    win_rate_pct = (wins / (num_trades / 2)) * 100 if num_trades > 0 else 0

    # Métricas de riesgo-ajustado (Sharpe y Sortino)
    returns = equity_curve.pct_change().dropna()
    
    # Asumiendo datos horarios, anualizamos (252 días de trading * 24 horas)
    annualization_factor = 252 * 24

    if returns.std() > 0:
        sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(annualization_factor)
        
        downside_returns = returns[returns < 0]
        downside_std = downside_returns.std()
        if downside_std > 0:
            sortino_ratio = (returns.mean() / downside_std) * np.sqrt(annualization_factor)
        else:
            sortino_ratio = np.inf
    else:
        sharpe_ratio = 0
        sortino_ratio = 0

    return {
        "total_return_pct": total_return_pct,
        "max_drawdown_pct": max_drawdown_pct,
        "final_balance": final_balance,
        "num_trades": num_trades,
        "profit_factor": profit_factor,
        "sharpe_ratio": sharpe_ratio,
        "sortino_ratio": sortino_ratio,
        "win_rate_pct": win_rate_pct,
        "equity_curve": equity_curve,
        "trade_log": trades_df
    }
