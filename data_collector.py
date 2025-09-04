"""
Recolector de datos de mercado para el bot de trading.
"""

import time
import logging
import pandas as pd
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

class DataCollector:
    """
    Clase para recopilar y gestionar datos de mercado.
    """
    
    def __init__(self, connector):
        """
        Inicializa el recolector de datos.
        
        Args:
            connector: Instancia del conector de la plataforma
        """
        self.connector = connector
        self.logger = logging.getLogger("data_collector")
        self.data_cache = {}  # Cache de datos por activo
        self.cache_duration = 300  # 5 minutos de cache
        
    def get_current_price(self, asset: str) -> Optional[float]:
        """
        Obtiene el precio actual de un activo.
        
        Args:
            asset (str): Nombre del activo
            
        Returns:
            Optional[float]: Precio actual o None si hay error
        """
        try:
            # Obtener la vela más reciente
            candles = self.connector.get_candles(asset, 60, 1)  # 1 vela de 1 minuto
            
            if candles and len(candles) > 0:
                return candles[-1]['close']
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error al obtener precio actual de {asset}: {str(e)}")
            return None
    
    def get_historical_data(self, asset: str, timeframe: int, count: int, 
                          use_cache: bool = True) -> Optional[pd.DataFrame]:
        """
        Obtiene datos históricos de un activo.
        
        Args:
            asset (str): Nombre del activo
            timeframe (int): Timeframe en segundos
            count (int): Número de velas a obtener
            use_cache (bool): Si usar cache o no
            
        Returns:
            Optional[pd.DataFrame]: DataFrame con datos OHLCV o None si hay error
        """
        try:
            cache_key = f"{asset}_{timeframe}_{count}"
            current_time = time.time()
            
            # Verificar cache si está habilitado
            if use_cache and cache_key in self.data_cache:
                cached_data, cache_time = self.data_cache[cache_key]
                if current_time - cache_time < self.cache_duration:
                    self.logger.debug(f"Usando datos en cache para {asset}")
                    return cached_data
            
            # Obtener datos del conector
            candles = self.connector.get_candles(asset, timeframe, count)
            
            if not candles:
                self.logger.warning(f"No se obtuvieron datos para {asset}")
                return None
            
            # Convertir a DataFrame
            df = pd.DataFrame(candles)
            
            # Asegurar que las columnas estén en el orden correcto
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            
            # Convertir timestamp a datetime
            df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
            df.set_index('datetime', inplace=True)
            
            # Ordenar por fecha
            df.sort_index(inplace=True)
            
            # Guardar en cache
            if use_cache:
                self.data_cache[cache_key] = (df.copy(), current_time)
            
            self.logger.info(f"Obtenidos {len(df)} registros para {asset} (timeframe: {timeframe}s)")
            return df
            
        except Exception as e:
            self.logger.error(f"Error al obtener datos históricos: {str(e)}")
            return None
    
    def get_realtime_data(self, asset: str, timeframe: int = 60) -> Optional[Dict]:
        """
        Obtiene datos en tiempo real de un activo.
        
        Args:
            asset (str): Nombre del activo
            timeframe (int): Timeframe en segundos (default: 60)
            
        Returns:
            Optional[Dict]: Datos de la vela actual o None si hay error
        """
        try:
            # Obtener las últimas 2 velas para comparar
            candles = self.connector.get_candles(asset, timeframe, 2)
            
            if not candles or len(candles) < 1:
                return None
            
            current_candle = candles[-1]
            
            # Agregar información adicional
            realtime_data = {
                'asset': asset,
                'timeframe': timeframe,
                'timestamp': current_candle['timestamp'],
                'datetime': datetime.fromtimestamp(current_candle['timestamp']),
                'open': current_candle['open'],
                'high': current_candle['high'],
                'low': current_candle['low'],
                'close': current_candle['close'],
                'volume': current_candle['volume']
            }
            
            # Calcular cambio si hay vela anterior
            if len(candles) > 1:
                prev_candle = candles[-2]
                price_change = current_candle['close'] - prev_candle['close']
                price_change_pct = (price_change / prev_candle['close']) * 100
                
                realtime_data.update({
                    'price_change': price_change,
                    'price_change_pct': price_change_pct,
                    'trend': 'up' if price_change > 0 else 'down' if price_change < 0 else 'neutral'
                })
            
            return realtime_data
            
        except Exception as e:
            self.logger.error(f"Error al obtener datos en tiempo real: {str(e)}")
            return None
    
    def get_multiple_assets_data(self, assets: List[str], timeframe: int, 
                               count: int) -> Dict[str, pd.DataFrame]:
        """
        Obtiene datos históricos para múltiples activos.
        
        Args:
            assets (List[str]): Lista de activos
            timeframe (int): Timeframe en segundos
            count (int): Número de velas a obtener
            
        Returns:
            Dict[str, pd.DataFrame]: Diccionario con datos por activo
        """
        results = {}
        
        for asset in assets:
            try:
                data = self.get_historical_data(asset, timeframe, count)
                if data is not None:
                    results[asset] = data
                else:
                    self.logger.warning(f"No se pudieron obtener datos para {asset}")
                    
                # Pequeña pausa para no sobrecargar la API
                time.sleep(0.1)
                
            except Exception as e:
                self.logger.error(f"Error al obtener datos para {asset}: {str(e)}")
        
        self.logger.info(f"Obtenidos datos para {len(results)} de {len(assets)} activos")
        return results
    
    def validate_data(self, df: pd.DataFrame) -> bool:
        """
        Valida que los datos estén completos y sean consistentes.
        
        Args:
            df (pd.DataFrame): DataFrame a validar
            
        Returns:
            bool: True si los datos son válidos, False en caso contrario
        """
        try:
            if df is None or df.empty:
                return False
            
            # Verificar columnas requeridas
            required_columns = ['open', 'high', 'low', 'close', 'volume']
            if not all(col in df.columns for col in required_columns):
                self.logger.error("Faltan columnas requeridas en los datos")
                return False
            
            # Verificar que no haya valores nulos
            if df[required_columns].isnull().any().any():
                self.logger.warning("Se encontraron valores nulos en los datos")
                return False
            
            # Verificar consistencia OHLC
            invalid_ohlc = (
                (df['high'] < df['open']) | 
                (df['high'] < df['close']) |
                (df['low'] > df['open']) | 
                (df['low'] > df['close']) |
                (df['high'] < df['low'])
            )
            
            if invalid_ohlc.any():
                self.logger.warning("Se encontraron inconsistencias en datos OHLC")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error al validar datos: {str(e)}")
            return False
    
    def clear_cache(self):
        """
        Limpia el cache de datos.
        """
        self.data_cache.clear()
        self.logger.info("Cache de datos limpiado")
    
    def get_cache_info(self) -> Dict:
        """
        Obtiene información sobre el estado del cache.
        
        Returns:
            Dict: Información del cache
        """
        current_time = time.time()
        cache_info = {
            'total_entries': len(self.data_cache),
            'entries': []
        }
        
        for key, (data, cache_time) in self.data_cache.items():
            age = current_time - cache_time
            cache_info['entries'].append({
                'key': key,
                'age_seconds': age,
                'expired': age > self.cache_duration,
                'rows': len(data) if data is not None else 0
            })
        
        return cache_info

