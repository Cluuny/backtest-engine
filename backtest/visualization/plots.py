import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
from typing import Optional, Dict

def plot_heatmap(results_df: pd.DataFrame, x_param: str, y_param: str, metric: str, output_path: str):
    """Genera un mapa de calor y lo guarda en la ruta especificada."""
    if results_df.empty: return
    
    try:
        pivot_table = results_df.pivot_table(index=y_param, columns=x_param, values=metric)
        fig, ax = plt.subplots(figsize=(12, 8))
        sns.heatmap(pivot_table, annot=True, fmt=".2f", cmap="viridis", ax=ax)
        ax.set_title(f'Heatmap de {metric} por {x_param} y {y_param}')
        ax.set_xlabel(x_param)
        ax.set_ylabel(y_param)
        
        plt.savefig(output_path, bbox_inches='tight')
        plt.close(fig)
    except Exception as e:
        print(f"Error generando heatmap: {e}")

def rank_strategies(results_df: pd.DataFrame, metric: str = "total_return_pct", ascending: bool = False) -> pd.DataFrame:
    """Clasifica las combinaciones de parámetros según una métrica."""
    if results_df.empty: return pd.DataFrame()
    return results_df.sort_values(by=metric, ascending=ascending)

def plot_equity_curve(equity_curve: pd.Series, initial_capital: float, output_path: str):
    """Genera un gráfico de la curva de equity y el drawdown, y lo guarda en la ruta especificada."""
    if equity_curve.empty or len(equity_curve) < 2: return

    try:
        peak = equity_curve.cummax()
        drawdown = (equity_curve - peak) / peak * 100
        
        fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(15, 10), gridspec_kw={'height_ratios': [3, 1]})
        
        ax1.plot(equity_curve.index, equity_curve, label='Equity Curve', color='blue')
        ax1.axhline(y=initial_capital, color='grey', linestyle='--', label=f'Capital Inicial (${initial_capital:,.0f})')
        ax1.set_title('Curva de Equity y Drawdown', fontsize=16)
        ax1.set_ylabel('Equity (USDT)')
        ax1.grid(True, linestyle='--', alpha=0.6)
        ax1.legend()
        
        ax2.fill_between(drawdown.index, drawdown, 0, color='red', alpha=0.3)
        ax2.set_ylabel('Drawdown (%)')
        ax2.set_xlabel('Fecha')
        ax2.grid(True, linestyle='--', alpha=0.6)
        
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight')
        plt.close(fig)
    except Exception as e:
        print(f"Error generando gráfico de equity: {e}")

def plot_trade_entry_exit(trade_pair_df: pd.DataFrame, market_data_dict: Dict[str, pd.DataFrame], output_path: str, window_size_hours: int = 72):
    """Genera un gráfico para una operación específica y lo guarda en la ruta especificada."""
    if trade_pair_df.empty or len(trade_pair_df) != 2: return

    try:
        buy_record = trade_pair_df[trade_pair_df['type'] == 'BUY'].iloc[0]
        sell_record = trade_pair_df[trade_pair_df['type'] == 'SELL'].iloc[0]
        symbol = buy_record['symbol']

        buy_time = pd.to_datetime(buy_record['timestamp'])
        sell_time = pd.to_datetime(sell_record['timestamp'])

        full_symbol_data = market_data_dict.get(symbol)
        if full_symbol_data is None or full_symbol_data.empty: return

        start_time = buy_time - pd.Timedelta(hours=window_size_hours * 0.25)
        end_time = sell_time + pd.Timedelta(hours=window_size_hours * 0.75)
        chart_data = full_symbol_data.loc[start_time:end_time]
        if chart_data.empty: return

        fig, ax = plt.subplots(figsize=(15, 8))
        ax.plot(chart_data.index, chart_data['close'], label='Precio de Cierre', color='grey', alpha=0.7)
        
        ax.scatter(buy_time, buy_record['price'], color='green', s=150, marker='^', label=f"Compra @ {buy_record['price']:.4f}", zorder=5)
        ax.scatter(sell_time, sell_record['price'], color='red', s=150, marker='v', label=f"Venta @ {sell_record['price']:.4f}", zorder=5)
        
        profit = (sell_record['price'] - buy_record['price']) * buy_record['size']
        profit_pct = (sell_record['price'] / buy_record['price'] - 1) * 100
        
        ax.set_title(f'Operación en {symbol} | Ganancia: ${profit:.2f} ({profit_pct:.2f}%)', fontsize=16)
        ax.legend()
        ax.grid(True, linestyle='--', alpha=0.6)
        ax.set_xlabel('Fecha')
        ax.set_ylabel('Precio')

        plt.savefig(output_path, bbox_inches='tight')
        plt.close(fig)
    except Exception as e:
        print(f"Error generando gráfico de operación para {symbol}: {e}")
