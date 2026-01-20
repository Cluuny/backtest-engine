import pandas as pd
from typing import List, Dict, Any
from .parameter_space import ParameterSpace
from ..engine.backtest_engine import BacktestEngine
from ..data.market_data import MarketData
from .results_store import ResultsStore


class GridRunner:
    """
    Ejecuta un grid search de parámetros para una estrategia dada.
    """

    def __init__(
        self,
        parameter_space: ParameterSpace,
        market_data: MarketData,
        initial_capital: float,
        max_drawdown_pct: float,
        commission_pct: float,
    ):
        self.parameter_space = parameter_space
        self.market_data = market_data
        self.initial_capital = initial_capital
        self.max_drawdown_pct = max_drawdown_pct
        self.commission_pct = commission_pct
        self.results_store = ResultsStore()
        self.detailed_reports = [] # Para guardar los reportes completos

    def run(self) -> pd.DataFrame:
        """
        Ejecuta el grid search completo.
        """
        combinations = self.parameter_space.get_combinations()
        
        for i, params in enumerate(combinations):
            print(f"Ejecutando combinación {i+1}/{len(combinations)}: {params}")
            
            strategy = self.parameter_space.strategy_class(params)
            
            engine = BacktestEngine(
                strategy=strategy,
                market_data=self.market_data,
                initial_capital=self.initial_capital,
                max_drawdown_pct=self.max_drawdown_pct,
                commission_pct=self.commission_pct,
            )
            
            full_results = engine.run()
            
            # Guardar el reporte completo con todos los datos necesarios para la visualización
            report = {
                "params": params,
                "metrics": {k: v for k, v in full_results.items() if not isinstance(v, pd.Series) and not isinstance(v, pd.DataFrame)},
                "equity_curve": full_results['equity_curve'],
                "trade_log": full_results['trade_log']
            }
            self.detailed_reports.append(report)

            # Aplanar solo las métricas para el DataFrame de resumen
            flat_metrics = report['metrics']
            flat_metrics.update(params)
            self.results_store.add_result(flat_metrics)
            
        return self.results_store.get_results()

    def get_best_report(self, metric="total_return_pct", ascending=False):
        """
        Devuelve el reporte detallado de la mejor (o peor) ejecución.
        """
        if not self.detailed_reports:
            return None
        
        self.detailed_reports.sort(
            key=lambda x: x['metrics'].get(metric, 0),
            reverse=not ascending
        )
        return self.detailed_reports[0]
