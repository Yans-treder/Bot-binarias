"""
Estrategia de Fibonacci basada en el video de YouTube analizado.
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Optional, Tuple, Any
from ..market_data.technical_indicators import TechnicalIndicators

class FibonacciStrategy:
    """
    Estrategia basada en retrocesos de Fibonacci y puntos de cambio.
    
    Basada en el video analizado:
    - Identificar impulso claro (alcista o bajista)
    - Establecer punto de entrada en nivel clave (61.8% Fibonacci)
    - Operación original en primer toque
    - Variantes: retesteo y continuidad
    """
    
    def __init__(self, config: Dict = None):
        """
        Inicializa la estrategia de Fibonacci.
        
        Args:
            config (Dict): Configuración de la estrategia
        """
        self.logger = logging.getLogger("fibonacci_strategy")
        self.indicators = TechnicalIndicators()
        
        # Configuración por defecto
        default_config = {
            'fibonacci_level': 0.618,  # Nivel de Fibonacci principal (61.8%)
            'min_impulse_pips': 20,    # Mínimo impulso en pips para considerar válido
            'max_candles_since_impulse': 10,  # Máximo de velas desde el impulso
            'confirmation_period': 3,  # Período de confirmación
            'risk_reward_ratio': 1.8,  # Ratio riesgo/beneficio
            'enable_variants': True,   # Habilitar variantes (retesteo, continuidad)
            'max_variant_candles': 5   # Máximo de velas para variantes
        }
        
        self.config = {**default_config, **(config or {})}
        self.current_setup = None
        self.last_signals = []
    
    def identify_impulse(self, df: pd.DataFrame, lookback: int = 20) -> Optional[Dict]:
        """
        Identifica un impulso claro en el mercado.
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            lookback (int): Período de búsqueda hacia atrás
            
        Returns:
            Optional[Dict]: Información del impulso o None si no se encuentra
        """
        try:
            if len(df) < lookback:
                return None
            
            # Analizar las últimas velas
            recent_data = df.tail(lookback)
            
            # Encontrar máximos y mínimos locales
            highs = recent_data['high']
            lows = recent_data['low']
            
            # Identificar el máximo y mínimo más recientes
            max_idx = highs.idxmax()
            min_idx = lows.idxmin()
            
            max_price = highs[max_idx]
            min_price = lows[min_idx]
            
            # Calcular el rango del impulso
            impulse_range = abs(max_price - min_price)
            
            # Verificar si el impulso es suficientemente grande
            if impulse_range < self.config['min_impulse_pips'] * 0.0001:  # Convertir pips a precio
                return None
            
            # Determinar la dirección del impulso
            if max_idx > min_idx:
                # Impulso alcista (mínimo antes que máximo)
                direction = 'bullish'
                start_price = min_price
                end_price = max_price
                start_time = min_idx
                end_time = max_idx
            else:
                # Impulso bajista (máximo antes que mínimo)
                direction = 'bearish'
                start_price = max_price
                end_price = min_price
                start_time = max_idx
                end_time = min_idx
            
            # Verificar que el impulso sea reciente
            current_time = df.index[-1]
            candles_since_impulse = len(df.loc[end_time:current_time]) - 1
            
            if candles_since_impulse > self.config['max_candles_since_impulse']:
                return None
            
            impulse_info = {
                'direction': direction,
                'start_price': start_price,
                'end_price': end_price,
                'start_time': start_time,
                'end_time': end_time,
                'range': impulse_range,
                'candles_since': candles_since_impulse
            }
            
            self.logger.info(f"Impulso {direction} identificado: {start_price} -> {end_price}")
            return impulse_info
            
        except Exception as e:
            self.logger.error(f"Error identificando impulso: {str(e)}")
            return None
    
    def calculate_fibonacci_levels(self, impulse: Dict) -> Dict[str, float]:
        """
        Calcula los niveles de Fibonacci para el impulso.
        
        Args:
            impulse (Dict): Información del impulso
            
        Returns:
            Dict[str, float]: Niveles de Fibonacci
        """
        try:
            if impulse['direction'] == 'bullish':
                high_price = impulse['end_price']
                low_price = impulse['start_price']
            else:
                high_price = impulse['start_price']
                low_price = impulse['end_price']
            
            return self.indicators.fibonacci_retracements(high_price, low_price)
            
        except Exception as e:
            self.logger.error(f"Error calculando niveles de Fibonacci: {str(e)}")
            return {}
    
    def check_fibonacci_touch(self, df: pd.DataFrame, impulse: Dict, 
                            fib_levels: Dict) -> Optional[Dict]:
        """
        Verifica si el precio ha tocado el nivel de Fibonacci objetivo.
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            impulse (Dict): Información del impulso
            fib_levels (Dict): Niveles de Fibonacci
            
        Returns:
            Optional[Dict]: Información del toque o None si no hay toque
        """
        try:
            target_level = str(self.config['fibonacci_level'] * 100)
            if target_level not in fib_levels:
                return None
            
            target_price = fib_levels[target_level]
            
            # Analizar las velas desde el final del impulso
            impulse_end_idx = df.index.get_loc(impulse['end_time'])
            recent_data = df.iloc[impulse_end_idx:]
            
            # Verificar toques del nivel de Fibonacci
            for i, (idx, row) in enumerate(recent_data.iterrows()):
                if impulse['direction'] == 'bullish':
                    # En impulso alcista, buscamos que el precio baje al nivel de retroceso
                    if row['low'] <= target_price <= row['high']:
                        return {
                            'touch_time': idx,
                            'touch_price': target_price,
                            'candle_index': i,
                            'touch_type': 'original' if i == 0 else 'retest'
                        }
                else:
                    # En impulso bajista, buscamos que el precio suba al nivel de retroceso
                    if row['low'] <= target_price <= row['high']:
                        return {
                            'touch_time': idx,
                            'touch_price': target_price,
                            'candle_index': i,
                            'touch_type': 'original' if i == 0 else 'retest'
                        }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error verificando toque de Fibonacci: {str(e)}")
            return None
    
    def generate_signal(self, df: pd.DataFrame) -> Optional[Dict]:
        """
        Genera señal de trading basada en la estrategia de Fibonacci.
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            
        Returns:
            Optional[Dict]: Señal de trading o None si no hay señal
        """
        try:
            # Paso 1: Identificar impulso
            impulse = self.identify_impulse(df)
            if not impulse:
                return None
            
            # Paso 2: Calcular niveles de Fibonacci
            fib_levels = self.calculate_fibonacci_levels(impulse)
            if not fib_levels:
                return None
            
            # Paso 3: Verificar toque del nivel objetivo
            fib_touch = self.check_fibonacci_touch(df, impulse, fib_levels)
            if not fib_touch:
                return None
            
            # Paso 4: Generar señal
            current_price = df.iloc[-1]['close']
            target_level = str(self.config['fibonacci_level'] * 100)
            target_price = fib_levels[target_level]
            
            # Determinar dirección de la operación
            if impulse['direction'] == 'bullish':
                # Después del retroceso, esperamos continuación alcista
                signal_direction = 'call'
                entry_price = target_price
            else:
                # Después del retroceso, esperamos continuación bajista
                signal_direction = 'put'
                entry_price = target_price
            
            # Calcular stop loss y take profit
            impulse_range = impulse['range']
            stop_loss = entry_price + (impulse_range * 0.1 if signal_direction == 'put' else -impulse_range * 0.1)
            take_profit = entry_price + (impulse_range * 0.2 if signal_direction == 'call' else -impulse_range * 0.2)
            
            signal = {
                'strategy': 'fibonacci',
                'direction': signal_direction,
                'entry_price': entry_price,
                'current_price': current_price,
                'stop_loss': stop_loss,
                'take_profit': take_profit,
                'confidence': self._calculate_confidence(impulse, fib_touch),
                'setup_type': fib_touch['touch_type'],
                'impulse_info': impulse,
                'fibonacci_levels': fib_levels,
                'timestamp': df.index[-1]
            }
            
            # Guardar setup actual
            self.current_setup = signal
            
            self.logger.info(f"Señal generada: {signal_direction} en {entry_price} (setup: {fib_touch['touch_type']})")
            return signal
            
        except Exception as e:
            self.logger.error(f"Error generando señal: {str(e)}")
            return None
    
    def _calculate_confidence(self, impulse: Dict, fib_touch: Dict) -> float:
        """
        Calcula el nivel de confianza de la señal.
        
        Args:
            impulse (Dict): Información del impulso
            fib_touch (Dict): Información del toque de Fibonacci
            
        Returns:
            float: Nivel de confianza (0.0 - 1.0)
        """
        try:
            confidence = 0.5  # Base
            
            # Mayor confianza para impulsos más fuertes
            if impulse['range'] > self.config['min_impulse_pips'] * 0.0002:
                confidence += 0.2
            
            # Mayor confianza para toques originales
            if fib_touch['touch_type'] == 'original':
                confidence += 0.2
            else:
                confidence += 0.1  # Menor confianza para retesteos
            
            # Menor confianza si han pasado muchas velas
            if impulse['candles_since'] > 5:
                confidence -= 0.1
            
            return min(max(confidence, 0.0), 1.0)
            
        except Exception as e:
            self.logger.error(f"Error calculando confianza: {str(e)}")
            return 0.5
    
    def check_variants(self, df: pd.DataFrame) -> Optional[Dict]:
        """
        Verifica variantes de la estrategia (retesteo, continuidad).
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            
        Returns:
            Optional[Dict]: Señal de variante o None si no hay
        """
        try:
            if not self.config['enable_variants'] or not self.current_setup:
                return None
            
            # Implementar lógica de variantes aquí
            # Por ahora, retornamos None
            return None
            
        except Exception as e:
            self.logger.error(f"Error verificando variantes: {str(e)}")
            return None
    
    def analyze(self, df: pd.DataFrame) -> Dict:
        """
        Analiza el mercado y genera señales según la estrategia.
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            
        Returns:
            Dict: Resultado del análisis
        """
        try:
            result = {
                'strategy': 'fibonacci',
                'timestamp': df.index[-1] if not df.empty else None,
                'signal': None,
                'variant_signal': None,
                'market_analysis': {}
            }
            
            # Generar señal principal
            signal = self.generate_signal(df)
            if signal:
                result['signal'] = signal
            
            # Verificar variantes si está habilitado
            if self.config['enable_variants']:
                variant_signal = self.check_variants(df)
                if variant_signal:
                    result['variant_signal'] = variant_signal
            
            # Análisis adicional del mercado
            if len(df) > 0:
                current_price = df.iloc[-1]['close']
                result['market_analysis'] = {
                    'current_price': current_price,
                    'trend': self._analyze_trend(df),
                    'volatility': self._analyze_volatility(df)
                }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error en análisis: {str(e)}")
            return {'strategy': 'fibonacci', 'error': str(e)}
    
    def _analyze_trend(self, df: pd.DataFrame) -> str:
        """
        Analiza la tendencia actual del mercado.
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            
        Returns:
            str: Tendencia ('bullish', 'bearish', 'neutral')
        """
        try:
            if len(df) < 10:
                return 'neutral'
            
            # Usar EMAs para determinar tendencia
            ema_short = self.indicators.ema(df['close'], 5)
            ema_long = self.indicators.ema(df['close'], 10)
            
            if ema_short.iloc[-1] > ema_long.iloc[-1]:
                return 'bullish'
            elif ema_short.iloc[-1] < ema_long.iloc[-1]:
                return 'bearish'
            else:
                return 'neutral'
                
        except Exception as e:
            self.logger.error(f"Error analizando tendencia: {str(e)}")
            return 'neutral'
    
    def _analyze_volatility(self, df: pd.DataFrame) -> str:
        """
        Analiza la volatilidad actual del mercado.
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            
        Returns:
            str: Volatilidad ('high', 'medium', 'low')
        """
        try:
            if len(df) < 14:
                return 'medium'
            
            # Usar ATR para medir volatilidad
            atr = self.indicators.atr(df['high'], df['low'], df['close'])
            current_atr = atr.iloc[-1]
            avg_atr = atr.tail(14).mean()
            
            if current_atr > avg_atr * 1.5:
                return 'high'
            elif current_atr < avg_atr * 0.5:
                return 'low'
            else:
                return 'medium'
                
        except Exception as e:
            self.logger.error(f"Error analizando volatilidad: {str(e)}")
            return 'medium'

