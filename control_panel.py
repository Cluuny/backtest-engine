import pandas as pd
from typing import List
import sys

# --- Importaciones del Motor de Backtesting ---
from backtest.data.market_data import MarketData
from backtest.data.data_loader import CCXTDataLoader
from backtest.optimization.parameter_space import ParameterSpace
from backtest.optimization.grid_runner import GridRunner
from backtest.visualization.plots import rank_strategies
from backtest.reporting.excel_report import generate_excel_report

# --- Importaciones de Estrategias ---
from backtest.strategies.ema_crossover import EmaCrossoverStrategy

# --- 1. CONFIGURACIÓN DE LA SIMULACIÓN ---
START_DATE = '01-01-2022 00:00'
END_DATE = '31-12-2023 23:59' # Dos años de datos

# --- CONFIGURACIÓN DE LA ESTRATEGIA ---
STRATEGY_TO_TEST = EmaCrossoverStrategy
SYMBOLS_TO_TEST = ['BTC/USDT'] # Probaremos solo con BTC
TIMEFRAME = '4h' # Timeframe común para estrategias de cruce

# --- 2. Descarga y Preparación de Datos ---
def load_and_verify_data(symbols: List[str], timeframe: str, start_date: str, end_date: str) -> MarketData:
    data_loader = CCXTDataLoader(exchange_id='binance')
    all_data = {}
    
    print("\\n" + "="*80)
    print("--- INICIO DE DESCARGA DE DATOS PAGINADA ---")
    print("="*80)
    
    for symbol in symbols:
        df = data_loader.fetch_data(symbol, timeframe, start_date, end_date)
        if not df.empty:
            all_data[symbol] = df
    
    if not all_data:
        print("Error Crítico: No se pudieron descargar datos para NINGÚN símbolo.")
        sys.exit(1)
        
    market_data_provider = MarketData(all_data, start_date=start_date, end_date=end_date)

    print("\\n" + "="*80)
    print("--- VERIFICACIÓN DE DATOS FINALES ---")
    print("="*80)
    if market_data_provider.timestamps.empty:
        print("¡ERROR! No hay datos en el rango común después del filtrado.")
        sys.exit(1)
    
    print(f"Rango de tiempo común para la simulación: de {market_data_provider.timestamps.min()} a {market_data_provider.timestamps.max()}")
    print(f"Total de velas en la simulación: {len(market_data_provider.timestamps)}")
    print("="*80 + "\\n")

    return market_data_provider

# --- 3. Definición del Espacio de Parámetros ---
def get_param_space() -> ParameterSpace:
    return ParameterSpace(
        strategy_class=STRATEGY_TO_TEST,
        static_params={}, # No hay parámetros estáticos en este caso
        grid_params={
            'short_period': [9, 12, 15],
            'long_period': [21, 26, 30]
        }
    )

# --- 4. Ejecución Principal ---
if __name__ == "__main__":
    market_data = load_and_verify_data(SYMBOLS_TO_TEST, TIMEFRAME, START_DATE, END_DATE)

    param_space = get_param_space()

    runner = GridRunner(
        parameter_space=param_space,
        market_data=market_data,
        initial_capital=1000.0,
        max_drawdown_pct=0.99,
        commission_pct=0.001
    )

    print(f"Iniciando optimización para la estrategia: {STRATEGY_TO_TEST.__name__}")
    results_df = runner.run()
    
    if not results_df.empty:
        print("\\n--- Mejores Resultados de la Optimización (Resumen) ---")
        ranked_results = rank_strategies(results_df, metric="total_return_pct")
        print(ranked_results.head(10))

        print("\\n--- Generando Reporte Excel Detallado ---")
        best_report_data = runner.get_best_report(metric="total_return_pct")
        if best_report_data:
            best_report_data['initial_capital'] = runner.initial_capital
            generate_excel_report(
                report_data=best_report_data,
                optimization_results=results_df,
                market_data_provider=market_data,
                strategy_name=STRATEGY_TO_TEST.__name__,
                output_dir_base="reports"
            )
    else:
        print("La optimización no produjo resultados.")
