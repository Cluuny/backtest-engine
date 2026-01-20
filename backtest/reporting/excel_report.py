import pandas as pd
import os
from typing import Dict, Any
from ..visualization.plots import (
    plot_equity_curve,
    plot_heatmap,
    plot_trade_entry_exit
)

def generate_excel_report(
    report_data: Dict[str, Any],
    optimization_results: pd.DataFrame,
    market_data_provider,
    strategy_name: str,
    output_dir_base: str = "reports"
):
    """
    Genera un reporte completo en formato Excel y una carpeta con gráficos.
    """
    # 1. Crear una carpeta única para este reporte
    timestamp_str = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
    report_dir = os.path.join(output_dir_base, f"{strategy_name}_{timestamp_str}")
    trades_dir = os.path.join(report_dir, "trades")
    os.makedirs(trades_dir, exist_ok=True)
    
    excel_path = os.path.join(report_dir, "report.xlsx")
    print(f"Generando reporte en la carpeta: {report_dir}")

    # 2. Preparar los datos para las hojas de Excel
    params_df = pd.DataFrame([report_data['params']])
    metrics_df = pd.DataFrame([report_data['metrics']])
    trade_log_df = report_data['trade_log']
    optimization_summary_df = optimization_results

    # 3. Escribir los DataFrames en un archivo Excel
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        params_df.to_excel(writer, sheet_name='Parameters', index=False)
        metrics_df.to_excel(writer, sheet_name='Metrics', index=False)
        trade_log_df.to_excel(writer, sheet_name='Trade Log', index=False)
        optimization_summary_df.to_excel(writer, sheet_name='Optimization Summary', index=False)

    # 4. Generar y guardar los gráficos principales
    # Gráfico de Equity
    equity_curve_path = os.path.join(report_dir, "equity_curve.png")
    plot_equity_curve(report_data['equity_curve'], report_data['initial_capital'], equity_curve_path)

    # --- MEJORA DEL HEATMAP ---
    # Generar múltiples heatmaps para explorar diferentes relaciones de parámetros
    grid_params = [k for k, v in report_data['params'].items() if isinstance(v, (int, float))]
    
    if len(grid_params) >= 2:
        # Heatmap 1: Los dos primeros parámetros (por defecto)
        heatmap_path_1 = os.path.join(report_dir, "heatmap_1.png")
        plot_heatmap(optimization_results, x_param=grid_params[0], y_param=grid_params[1], metric='total_return_pct', output_path=heatmap_path_1)
        
        # Heatmap 2: Si hay más de 2 parámetros, probar otra combinación interesante
        if len(grid_params) > 2:
             heatmap_path_2 = os.path.join(report_dir, "heatmap_2.png")
             # Intentar combinar el parámetro 0 con el último parámetro
             plot_heatmap(optimization_results, x_param=grid_params[0], y_param=grid_params[-1], metric='total_return_pct', output_path=heatmap_path_2)

    # 5. Generar y guardar un gráfico para cada operación
    if not trade_log_df.empty:
        print("Generando gráficos de operaciones individuales...")
        trade_num = 0
        processed_indices = set()
        for i, row in trade_log_df.iterrows():
            if i in processed_indices or row['type'] != 'BUY':
                continue
            
            # Encontrar la venta correspondiente
            try:
                sell_row_series = trade_log_df[
                    (trade_log_df['symbol'] == row['symbol']) &
                    (trade_log_df['type'] == 'SELL') &
                    (trade_log_df.index > i) &
                    (~trade_log_df.index.isin(processed_indices))
                ]
                if not sell_row_series.empty:
                    sell_row = sell_row_series.iloc[0]
                    trade_num += 1
                    
                    trade_pair_df = pd.concat([row.to_frame().T, sell_row.to_frame().T])
                    trade_chart_path = os.path.join(trades_dir, f"trade_{trade_num}_{row['symbol'].replace('/', '_')}.png")
                    
                    plot_trade_entry_exit(trade_pair_df, market_data_provider._data, trade_chart_path)
                    
                    processed_indices.add(i)
                    processed_indices.add(sell_row.name)
            except IndexError:
                continue
    
    print(f"Reporte de Excel y gráficos guardados exitosamente en '{report_dir}'.")
