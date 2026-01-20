import pandas as pd
from typing import List, Dict, Any


class ResultsStore:
    """
    Almacena los resultados de las ejecuciones de optimización en un DataFrame.
    """

    def __init__(self):
        self.results: List[Dict[str, Any]] = []

    def add_result(self, result: Dict[str, Any]):
        """
        Añade el resultado de una única ejecución de backtest.

        Args:
            result (Dict[str, Any]): Diccionario con métricas y parámetros.
        """
        self.results.append(result)

    def get_results(self) -> pd.DataFrame:
        """
        Convierte la lista de resultados en un DataFrame de pandas.

        Returns:
            pd.DataFrame: El DataFrame con todos los resultados.
        """
        if not self.results:
            return pd.DataFrame()
        return pd.DataFrame(self.results)

    def clear(self):
        """Limpia los resultados almacenados."""
        self.results = []
