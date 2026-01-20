import pandas as pd
import ccxt
from typing import List
import time

class CCXTDataLoader:
    """
    Un cargador de datos que utiliza la librería CCXT para descargar
    datos de mercado, implementando paginación para obtener rangos largos.
    """
    def __init__(self, exchange_id: str = 'binance'):
        try:
            exchange_class = getattr(ccxt, exchange_id)
            self.exchange = exchange_class({'rateLimit': 1200}) # Habilitar el rate limit de ccxt
        except (AttributeError, ccxt.ExchangeNotFound):
            raise ValueError(f"El exchange '{exchange_id}' no es soportado por CCXT o es inválido.")

    def fetch_data(self, symbol: str, timeframe: str, start_date_str: str, end_date_str: str) -> pd.DataFrame:
        """
        Descarga todos los datos OHLCV para un rango de fechas, manejando la paginación.
        """
        print(f"Iniciando descarga paginada para {symbol} desde {start_date_str} hasta {end_date_str}...")
        
        try:
            if not self.exchange.has['fetchOHLCV']:
                print(f"El exchange {self.exchange.id} no soporta la descarga de datos OHLCV.")
                return pd.DataFrame()

            since_timestamp = int(pd.to_datetime(start_date_str, format='%d-%m-%Y %H:%M').timestamp() * 1000)
            end_timestamp = int(pd.to_datetime(end_date_str, format='%d-%m-%Y %H:%M').timestamp() * 1000)
            
            all_ohlcv = []
            
            while since_timestamp < end_timestamp:
                # El rate limit de ccxt se encargará de esperar si es necesario
                ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, since=since_timestamp)
                
                if not ohlcv:
                    break # No hay más datos disponibles

                all_ohlcv.extend(ohlcv)
                
                # Actualizar el 'since' para la siguiente petición
                since_timestamp = ohlcv[-1][0] + 1
                
                # Imprimir progreso
                last_date_str = pd.to_datetime(ohlcv[-1][0], unit='ms').strftime('%Y-%m-%d %H:%M')
                print(f"  -> Descargado bloque hasta: {last_date_str} ({len(all_ohlcv)} velas en total)")

            if not all_ohlcv:
                print(f"No se pudieron descargar datos para {symbol} en el periodo solicitado.")
                return pd.DataFrame()

            df = pd.DataFrame(all_ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            # Filtrar una última vez para asegurar que no nos pasamos del end_date
            df = df[df.index <= end_date_str]

            print(f"Descarga paginada para {symbol} completada. Total de velas: {len(df)}")
            return df
            
        except Exception as e:
            print(f"Un error inesperado ocurrió durante la descarga paginada para {symbol}: {e}")
            return pd.DataFrame()
