import pandas as pd
from typing import Dict, Iterator, Tuple, Optional


class MarketData:
    """
    Cargador y proveedor de datos de mercado OHLCV.
    Ahora soporta filtrado por rango de fechas.
    """

    def __init__(self, data: Dict[str, pd.DataFrame], start_date: Optional[str] = None, end_date: Optional[str] = None, date_format: str = '%d-%m-%Y %H:%M'):
        """
        Inicializa el proveedor de datos.

        Args:
            data (Dict[str, pd.DataFrame]): Diccionario de DataFrames de OHLCV.
            start_date (Optional[str]): Fecha de inicio para el backtest ('DD-MM-YYYY HH:MM').
            end_date (Optional[str]): Fecha de fin para el backtest ('DD-MM-YYYY HH:MM').
            date_format (str): Formato de las fechas de inicio y fin.
        """
        self._data = self._prepare_data(data, start_date, end_date, date_format)
        self.symbols = list(self._data.keys())
        self.timestamps = self._get_common_timestamps()

    def _prepare_data(self, data: Dict[str, pd.DataFrame], start_date: Optional[str], end_date: Optional[str], date_format: str) -> Dict[str, pd.DataFrame]:
        """
        Asegura que los DataFrames tengan el formato correcto y los filtra por fecha.
        """
        prepared_data = {}
        
        start_ts = pd.to_datetime(start_date, format=date_format) if start_date else None
        end_ts = pd.to_datetime(end_date, format=date_format) if end_date else None

        for symbol, df in data.items():
            if not isinstance(df.index, pd.DatetimeIndex):
                raise ValueError(f"El DataFrame para el símbolo {symbol} debe tener un DatetimeIndex.")
            
            df = df.sort_index()
            
            # Filtrar el DataFrame por el rango de fechas
            filtered_df = df.loc[start_ts:end_ts]
            
            if not filtered_df.empty:
                prepared_data[symbol] = filtered_df
        
        return prepared_data

    def _get_common_timestamps(self) -> pd.DatetimeIndex:
        """
        Obtiene una línea de tiempo común para todos los símbolos.
        """
        if not self._data:
            return pd.DatetimeIndex([])
        
        common_index = None
        for df in self._data.values():
            if common_index is None:
                common_index = df.index
            else:
                common_index = common_index.intersection(df.index)
        
        return common_index.sort_values()

    def iter_candles(self) -> Iterator[Tuple[pd.Timestamp, Dict[str, pd.Series]]]:
        """
        Iterador que devuelve las velas para cada timestamp.
        """
        for ts in self.timestamps:
            candles_at_ts = {
                symbol: df.loc[ts] for symbol, df in self._data.items() if ts in df.index
            }
            if candles_at_ts:
                yield ts, candles_at_ts
