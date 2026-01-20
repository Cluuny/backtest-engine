import pandas as pd
from typing import Dict, Any
import os
from ..visualization.plots import (
    plot_equity_curve_to_base64,
    plot_heatmap_to_base64,
    plot_trade_entry_exit_to_base64
)

# --- Plantillas HTML ---

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Reporte de Backtesting - {strategy_name}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; margin: 20px; background-color: #f9f9f9; color: #333; }}
        .container {{ max-width: 1400px; margin: auto; background-color: #fff; padding: 30px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.05); }}
        h1, h2, h3 {{ color: #1a1a1a; border-bottom: 2px solid #eee; padding-bottom: 10px; }}
        h1 {{ font-size: 2.5em; }}
        h2 {{ font-size: 2em; margin-top: 40px; }}
        h3 {{ font-size: 1.5em; margin-top: 30px; }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }}
        .card {{ border: 1px solid #e0e0e0; border-radius: 8px; padding: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.03); text-align: center; }}
        .metric {{ font-size: 2.2em; font-weight: 600; color: #007bff; }}
        .metric.negative {{ color: #dc3545; }}
        .metric-label {{ font-size: 1em; color: #666; margin-top: 5px; }}
        img {{ max-width: 100%; height: auto; border-radius: 5px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; font-size: 0.9em; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #f7f7f7; font-weight: 600; }}
        tr:nth-child(even) {{ background-color: #fdfdfd; }}
        pre {{ background-color: #f0f0f0; padding: 15px; border-radius: 5px; white-space: pre-wrap; word-wrap: break-word; }}
        .section {{ margin-top: 40px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Reporte de Backtesting</h1>
        <h2>Estrategia: {strategy_name}</h2>
        
        <div class="section">
            <h3>Parámetros de la Mejor Simulación</h3>
            <div class="card">
                <pre><code>{params}</code></pre>
            </div>
        </div>

        <div class="section">
            <h3>Métricas Principales</h3>
            <div class="grid">
                {metrics_cards}
            </div>
        </div>

        <div class="section">
            <h3>Gráfico de Rendimiento</h3>
            <div class="card">
                <img src="data:image/png;base64,{equity_chart}" alt="Gráfico de Equity">
            </div>
        </div>
        
        <div class="section">
            <h3>Heatmap de Optimización</h3>
            <div class="card">
                <img src="data:image/png;base64,{heatmap_chart}" alt="Heatmap de Optimización">
            </div>
        </div>

        <div class="section">
            <h3>Log de Operaciones</h3>
            <div class="card">
                {trade_log_table}
            </div>
        </div>
        
        <div class="section">
            <h3>Visualización de Operaciones Individuales</h3>
            <div class="grid">
                {trade_charts}
            </div>
        </div>
    </div>
</body>
</html>
"""

METRIC_CARD_TEMPLATE = """
<div class="card">
    <div class="metric {negative_class}">{value}</div>
    <div class="metric-label">{label}</div>
</div>
"""

TRADE_CHART_TEMPLATE = """
<div class="card">
    <h4>Operación {trade_num}: {symbol}</h4>
    <img src="data:image/png;base64,{chart_img}" alt="Gráfico de Operación">
</div>
"""

def generate_html_report(
    report_data: Dict[str, Any],
    optimization_results: pd.DataFrame,
    market_data_provider,
    strategy_name: str,
    output_dir: str = "reports"
):
    """
    Genera un reporte HTML completo y profesional a partir de los datos de una simulación.
    """
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"report_{strategy_name}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.html")

    params = report_data['params']
    params_str = "\\n".join([f"{k}: {v}" for k, v in params.items()])
    
    # Generar tarjetas de métricas
    metrics = report_data['metrics']
    metrics_cards_html = ""
    for key, value in metrics.items():
        if isinstance(value, (int, float)):
            negative_class = "negative" if value < 0 else ""
            metrics_cards_html += METRIC_CARD_TEMPLATE.format(value=f"{value:.2f}", label=key, negative_class=negative_class)

    # Generar curva de equity
    equity_chart_b64 = plot_equity_curve_to_base64(report_data['equity_curve'], report_data['initial_capital'])

    # Generar heatmap (si hay suficientes parámetros)
    heatmap_b64 = ""
    grid_params = [k for k in params.keys() if isinstance(params[k], (int, float))]
    if len(grid_params) >= 2:
        heatmap_b64 = plot_heatmap_to_base64(optimization_results, x_param=grid_params[0], y_param=grid_params[1], metric='total_return_pct')

    # Generar tabla de trades
    trade_log = report_data['trade_log']
    trade_log_html = trade_log.to_html(index=False, classes='trade-table') if not trade_log.empty else "<p>No hubo operaciones.</p>"

    # Generar gráficos de trades
    trade_charts_html = ""
    if not trade_log.empty:
        trade_num = 0
        processed_indices = set()
        for i, row in trade_log.iterrows():
            if i in processed_indices or row['type'] != 'BUY':
                continue
            
            # Find the corresponding SELL
            sell_row = trade_log[
                (trade_log['symbol'] == row['symbol']) &
                (trade_log['type'] == 'SELL') &
                (trade_log.index > i) &
                (~trade_log.index.isin(processed_indices))
            ].iloc[0]

            trade_num += 1
            trade_pair_df = pd.concat([row.to_frame().T, sell_row.to_frame().T])
            chart_b64 = plot_trade_entry_exit_to_base64(trade_pair_df, market_data_provider._data)
            if chart_b64:
                trade_charts_html += TRADE_CHART_TEMPLATE.format(trade_num=trade_num, symbol=row['symbol'], chart_img=chart_b64)
            
            processed_indices.add(i)
            processed_indices.add(sell_row.name)


    # Renderizar plantilla final
    final_html = HTML_TEMPLATE.format(
        strategy_name=strategy_name,
        params=params_str,
        metrics_cards=metrics_cards_html,
        equity_chart=equity_chart_b64 or "",
        heatmap_chart=heatmap_b64 or "",
        trade_log_table=trade_log_html,
        trade_charts=trade_charts_html
    )

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(final_html)
    
    print(f"Reporte HTML generado en: {output_path}")
