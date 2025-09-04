"""
Indicadores técnicos para análisis de mercado.
"""

import numpy as np
import pandas as pd
import talib
import logging
from typing import Dict, List, Optional, Tuple, Any

class TechnicalIndicators:
    """
    Clase para calcular indicadores técnicos.
    """
    
    def __init__(self):
        """
        Inicializa la clase de indicadores técnicos.
        """
        self.logger = logging.getLogger("technical_indicators")
    
    def sma(self, data: pd.Series, period: int) -> pd.Series:
        """
        Calcula la Media Móvil Simple (SMA).
        
        Args:
            data (pd.Series): Serie de precios
            period (int): Período para el cálculo
            
        Returns:
            pd.Series: SMA calculada
        """
        try:
            return talib.SMA(data.values, timeperiod=period)
        except Exception as e:
            self.logger.error(f"Error calculando SMA: {str(e)}")
            return pd.Series(index=data.index, dtype=float)
    
    def ema(self, data: pd.Series, period: int) -> pd.Series:
        """
        Calcula la Media Móvil Exponencial (EMA).
        
        Args:
            data (pd.Series): Serie de precios
            period (int): Período para el cálculo
            
        Returns:
            pd.Series: EMA calculada
        """
        try:
            return talib.EMA(data.values, timeperiod=period)
        except Exception as e:
            self.logger.error(f"Error calculando EMA: {str(e)}")
            return pd.Series(index=data.index, dtype=float)
    
    def rsi(self, data: pd.Series, period: int = 14) -> pd.Series:
        """
        Calcula el Índice de Fuerza Relativa (RSI).
        
        Args:
            data (pd.Series): Serie de precios
            period (int): Período para el cálculo (default: 14)
            
        Returns:
            pd.Series: RSI calculado
        """
        try:
            return talib.RSI(data.values, timeperiod=period)
        except Exception as e:
            self.logger.error(f"Error calculando RSI: {str(e)}")
            return pd.Series(index=data.index, dtype=float)
    
    def macd(self, data: pd.Series, fast_period: int = 12, 
             slow_period: int = 26, signal_period: int = 9) -> Dict[str, pd.Series]:
        """
        Calcula el MACD (Moving Average Convergence Divergence).
        
        Args:
            data (pd.Series): Serie de precios
            fast_period (int): Período rápido (default: 12)
            slow_period (int): Período lento (default: 26)
            signal_period (int): Período de señal (default: 9)
            
        Returns:
            Dict[str, pd.Series]: Diccionario con MACD, señal e histograma
        """
        try:
            macd_line, signal_line, histogram = talib.MACD(
                data.values, 
                fastperiod=fast_period,
                slowperiod=slow_period, 
                signalperiod=signal_period
            )
            
            return {
                'macd': pd.Series(macd_line, index=data.index),
                'signal': pd.Series(signal_line, index=data.index),
                'histogram': pd.Series(histogram, index=data.index)
            }
        except Exception as e:
            self.logger.error(f"Error calculando MACD: {str(e)}")
            return {
                'macd': pd.Series(index=data.index, dtype=float),
                'signal': pd.Series(index=data.index, dtype=float),
                'histogram': pd.Series(index=data.index, dtype=float)
            }
    
    def bollinger_bands(self, data: pd.Series, period: int = 20, 
                       std_dev: float = 2.0) -> Dict[str, pd.Series]:
        """
        Calcula las Bandas de Bollinger.
        
        Args:
            data (pd.Series): Serie de precios
            period (int): Período para el cálculo (default: 20)
            std_dev (float): Desviaciones estándar (default: 2.0)
            
        Returns:
            Dict[str, pd.Series]: Diccionario con banda superior, media y inferior
        """
        try:
            upper, middle, lower = talib.BBANDS(
                data.values,
                timeperiod=period,
                nbdevup=std_dev,
                nbdevdn=std_dev,
                matype=0
            )
            
            return {
                'upper': pd.Series(upper, index=data.index),
                'middle': pd.Series(middle, index=data.index),
                'lower': pd.Series(lower, index=data.index)
            }
        except Exception as e:
            self.logger.error(f"Error calculando Bandas de Bollinger: {str(e)}")
            return {
                'upper': pd.Series(index=data.index, dtype=float),
                'middle': pd.Series(index=data.index, dtype=float),
                'lower': pd.Series(index=data.index, dtype=float)
            }
    
    def stochastic(self, high: pd.Series, low: pd.Series, close: pd.Series,
                   k_period: int = 14, d_period: int = 3) -> Dict[str, pd.Series]:
        """
        Calcula el Oscilador Estocástico.
        
        Args:
            high (pd.Series): Serie de precios máximos
            low (pd.Series): Serie de precios mínimos
            close (pd.Series): Serie de precios de cierre
            k_period (int): Período para %K (default: 14)
            d_period (int): Período para %D (default: 3)
            
        Returns:
            Dict[str, pd.Series]: Diccionario con %K y %D
        """
        try:
            k_percent, d_percent = talib.STOCH(
                high.values,
                low.values,
                close.values,
                fastk_period=k_period,
                slowk_period=d_period,
                slowd_period=d_period
            )
            
            return {
                'k_percent': pd.Series(k_percent, index=close.index),
                'd_percent': pd.Series(d_percent, index=close.index)
            }
        except Exception as e:
            self.logger.error(f"Error calculando Estocástico: {str(e)}")
            return {
                'k_percent': pd.Series(index=close.index, dtype=float),
                'd_percent': pd.Series(index=close.index, dtype=float)
            }
    
    def fibonacci_retracements(self, high_price: float, low_price: float) -> Dict[str, float]:
        """
        Calcula los niveles de retroceso de Fibonacci.
        
        Args:
            high_price (float): Precio máximo del movimiento
            low_price (float): Precio mínimo del movimiento
            
        Returns:
            Dict[str, float]: Diccionario con niveles de Fibonacci
        """
        try:
            price_range = high_price - low_price
            
            levels = {
                '0.0': high_price,
                '23.6': high_price - (price_range * 0.236),
                '38.2': high_price - (price_range * 0.382),
                '50.0': high_price - (price_range * 0.500),
                '61.8': high_price - (price_range * 0.618),
                '78.6': high_price - (price_range * 0.786),
                '100.0': low_price
            }
            
            return levels
            
        except Exception as e:
            self.logger.error(f"Error calculando retrocesos de Fibonacci: {str(e)}")
            return {}
    
    def fibonacci_extensions(self, high_price: float, low_price: float, 
                           retracement_price: float) -> Dict[str, float]:
        """
        Calcula las extensiones de Fibonacci.
        
        Args:
            high_price (float): Precio máximo del movimiento inicial
            low_price (float): Precio mínimo del movimiento inicial
            retracement_price (float): Precio del retroceso
            
        Returns:
            Dict[str, float]: Diccionario con extensiones de Fibonacci
        """
        try:
            initial_range = high_price - low_price
            retracement_range = retracement_price - low_price
            
            extensions = {
                '127.2': retracement_price + (initial_range * 0.272),
                '161.8': retracement_price + (initial_range * 0.618),
                '200.0': retracement_price + (initial_range * 1.000),
                '261.8': retracement_price + (initial_range * 1.618),
                '361.8': retracement_price + (initial_range * 2.618)
            }
            
            return extensions
            
        except Exception as e:
            self.logger.error(f"Error calculando extensiones de Fibonacci: {str(e)}")
            return {}
    
    def atr(self, high: pd.Series, low: pd.Series, close: pd.Series, 
            period: int = 14) -> pd.Series:
        """
        Calcula el Average True Range (ATR).
        
        Args:
            high (pd.Series): Serie de precios máximos
            low (pd.Series): Serie de precios mínimos
            close (pd.Series): Serie de precios de cierre
            period (int): Período para el cálculo (default: 14)
            
        Returns:
            pd.Series: ATR calculado
        """
        try:
            return talib.ATR(high.values, low.values, close.values, timeperiod=period)
        except Exception as e:
            self.logger.error(f"Error calculando ATR: {str(e)}")
            return pd.Series(index=close.index, dtype=float)
    
    def williams_r(self, high: pd.Series, low: pd.Series, close: pd.Series,
                   period: int = 14) -> pd.Series:
        """
        Calcula el Williams %R.
        
        Args:
            high (pd.Series): Serie de precios máximos
            low (pd.Series): Serie de precios mínimos
            close (pd.Series): Serie de precios de cierre
            period (int): Período para el cálculo (default: 14)
            
        Returns:
            pd.Series: Williams %R calculado
        """
        try:
            return talib.WILLR(high.values, low.values, close.values, timeperiod=period)
        except Exception as e:
            self.logger.error(f"Error calculando Williams %R: {str(e)}")
            return pd.Series(index=close.index, dtype=float)
    
    def calculate_all_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcula todos los indicadores técnicos para un DataFrame.
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            
        Returns:
            pd.DataFrame: DataFrame con todos los indicadores agregados
        """
        try:
            result_df = df.copy()
            
            # Medias móviles
            result_df['sma_20'] = self.sma(df['close'], 20)
            result_df['sma_50'] = self.sma(df['close'], 50)
            result_df['ema_12'] = self.ema(df['close'], 12)
            result_df['ema_26'] = self.ema(df['close'], 26)
            
            # RSI
            result_df['rsi'] = self.rsi(df['close'])
            
            # MACD
            macd_data = self.macd(df['close'])
            result_df['macd'] = macd_data['macd']
            result_df['macd_signal'] = macd_data['signal']
            result_df['macd_histogram'] = macd_data['histogram']
            
            # Bandas de Bollinger
            bb_data = self.bollinger_bands(df['close'])
            result_df['bb_upper'] = bb_data['upper']
            result_df['bb_middle'] = bb_data['middle']
            result_df['bb_lower'] = bb_data['lower']
            
            # Estocástico
            stoch_data = self.stochastic(df['high'], df['low'], df['close'])
            result_df['stoch_k'] = stoch_data['k_percent']
            result_df['stoch_d'] = stoch_data['d_percent']
            
            # ATR
            result_df['atr'] = self.atr(df['high'], df['low'], df['close'])
            
            # Williams %R
            result_df['williams_r'] = self.williams_r(df['high'], df['low'], df['close'])
            
            self.logger.info("Todos los indicadores técnicos calculados exitosamente")
            return result_df
            
        except Exception as e:
            self.logger.error(f"Error calculando indicadores: {str(e)}")
            return df

