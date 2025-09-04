"""
Reconocimiento de patrones de velas japonesas.
"""

import pandas as pd
import talib
import logging
from typing import Dict, List, Optional, Tuple, Any

class PatternRecognition:
    """
    Clase para reconocimiento de patrones de velas japonesas.
    """
    
    def __init__(self):
        """
        Inicializa la clase de reconocimiento de patrones.
        """
        self.logger = logging.getLogger("pattern_recognition")
    
    def doji(self, open_prices: pd.Series, high_prices: pd.Series, 
             low_prices: pd.Series, close_prices: pd.Series) -> pd.Series:
        """
        Detecta patrones Doji.
        
        Args:
            open_prices (pd.Series): Precios de apertura
            high_prices (pd.Series): Precios máximos
            low_prices (pd.Series): Precios mínimos
            close_prices (pd.Series): Precios de cierre
            
        Returns:
            pd.Series: Serie con valores 100 (doji alcista), -100 (doji bajista), 0 (no doji)
        """
        try:
            return talib.CDLDOJI(open_prices.values, high_prices.values, 
                               low_prices.values, close_prices.values)
        except Exception as e:
            self.logger.error(f"Error detectando Doji: {str(e)}")
            return pd.Series(0, index=close_prices.index)
    
    def hammer(self, open_prices: pd.Series, high_prices: pd.Series, 
               low_prices: pd.Series, close_prices: pd.Series) -> pd.Series:
        """
        Detecta patrones Hammer.
        
        Args:
            open_prices (pd.Series): Precios de apertura
            high_prices (pd.Series): Precios máximos
            low_prices (pd.Series): Precios mínimos
            close_prices (pd.Series): Precios de cierre
            
        Returns:
            pd.Series: Serie con valores 100 (hammer alcista), 0 (no hammer)
        """
        try:
            return talib.CDLHAMMER(open_prices.values, high_prices.values, 
                                 low_prices.values, close_prices.values)
        except Exception as e:
            self.logger.error(f"Error detectando Hammer: {str(e)}")
            return pd.Series(0, index=close_prices.index)
    
    def hanging_man(self, open_prices: pd.Series, high_prices: pd.Series, 
                    low_prices: pd.Series, close_prices: pd.Series) -> pd.Series:
        """
        Detecta patrones Hanging Man.
        
        Args:
            open_prices (pd.Series): Precios de apertura
            high_prices (pd.Series): Precios máximos
            low_prices (pd.Series): Precios mínimos
            close_prices (pd.Series): Precios de cierre
            
        Returns:
            pd.Series: Serie con valores -100 (hanging man bajista), 0 (no hanging man)
        """
        try:
            return talib.CDLHANGINGMAN(open_prices.values, high_prices.values, 
                                     low_prices.values, close_prices.values)
        except Exception as e:
            self.logger.error(f"Error detectando Hanging Man: {str(e)}")
            return pd.Series(0, index=close_prices.index)
    
    def engulfing(self, open_prices: pd.Series, high_prices: pd.Series, 
                  low_prices: pd.Series, close_prices: pd.Series) -> pd.Series:
        """
        Detecta patrones Engulfing (Envolvente).
        
        Args:
            open_prices (pd.Series): Precios de apertura
            high_prices (pd.Series): Precios máximos
            low_prices (pd.Series): Precios mínimos
            close_prices (pd.Series): Precios de cierre
            
        Returns:
            pd.Series: Serie con valores 100 (engulfing alcista), -100 (engulfing bajista), 0 (no engulfing)
        """
        try:
            return talib.CDLENGULFING(open_prices.values, high_prices.values, 
                                    low_prices.values, close_prices.values)
        except Exception as e:
            self.logger.error(f"Error detectando Engulfing: {str(e)}")
            return pd.Series(0, index=close_prices.index)
    
    def morning_star(self, open_prices: pd.Series, high_prices: pd.Series, 
                     low_prices: pd.Series, close_prices: pd.Series) -> pd.Series:
        """
        Detecta patrones Morning Star (Estrella de la Mañana).
        
        Args:
            open_prices (pd.Series): Precios de apertura
            high_prices (pd.Series): Precios máximos
            low_prices (pd.Series): Precios mínimos
            close_prices (pd.Series): Precios de cierre
            
        Returns:
            pd.Series: Serie con valores 100 (morning star alcista), 0 (no morning star)
        """
        try:
            return talib.CDLMORNINGSTAR(open_prices.values, high_prices.values, 
                                      low_prices.values, close_prices.values)
        except Exception as e:
            self.logger.error(f"Error detectando Morning Star: {str(e)}")
            return pd.Series(0, index=close_prices.index)
    
    def evening_star(self, open_prices: pd.Series, high_prices: pd.Series, 
                     low_prices: pd.Series, close_prices: pd.Series) -> pd.Series:
        """
        Detecta patrones Evening Star (Estrella de la Tarde).
        
        Args:
            open_prices (pd.Series): Precios de apertura
            high_prices (pd.Series): Precios máximos
            low_prices (pd.Series): Precios mínimos
            close_prices (pd.Series): Precios de cierre
            
        Returns:
            pd.Series: Serie con valores -100 (evening star bajista), 0 (no evening star)
        """
        try:
            return talib.CDLEVENINGSTAR(open_prices.values, high_prices.values, 
                                      low_prices.values, close_prices.values)
        except Exception as e:
            self.logger.error(f"Error detectando Evening Star: {str(e)}")
            return pd.Series(0, index=close_prices.index)
    
    def shooting_star(self, open_prices: pd.Series, high_prices: pd.Series, 
                      low_prices: pd.Series, close_prices: pd.Series) -> pd.Series:
        """
        Detecta patrones Shooting Star (Estrella Fugaz).
        
        Args:
            open_prices (pd.Series): Precios de apertura
            high_prices (pd.Series): Precios máximos
            low_prices (pd.Series): Precios mínimos
            close_prices (pd.Series): Precios de cierre
            
        Returns:
            pd.Series: Serie con valores -100 (shooting star bajista), 0 (no shooting star)
        """
        try:
            return talib.CDLSHOOTINGSTAR(open_prices.values, high_prices.values, 
                                       low_prices.values, close_prices.values)
        except Exception as e:
            self.logger.error(f"Error detectando Shooting Star: {str(e)}")
            return pd.Series(0, index=close_prices.index)
    
    def three_white_soldiers(self, open_prices: pd.Series, high_prices: pd.Series, 
                           low_prices: pd.Series, close_prices: pd.Series) -> pd.Series:
        """
        Detecta patrones Three White Soldiers (Tres Soldados Blancos).
        
        Args:
            open_prices (pd.Series): Precios de apertura
            high_prices (pd.Series): Precios máximos
            low_prices (pd.Series): Precios mínimos
            close_prices (pd.Series): Precios de cierre
            
        Returns:
            pd.Series: Serie con valores 100 (three white soldiers alcista), 0 (no pattern)
        """
        try:
            return talib.CDL3WHITESOLDIERS(open_prices.values, high_prices.values, 
                                         low_prices.values, close_prices.values)
        except Exception as e:
            self.logger.error(f"Error detectando Three White Soldiers: {str(e)}")
            return pd.Series(0, index=close_prices.index)
    
    def three_black_crows(self, open_prices: pd.Series, high_prices: pd.Series, 
                         low_prices: pd.Series, close_prices: pd.Series) -> pd.Series:
        """
        Detecta patrones Three Black Crows (Tres Cuervos Negros).
        
        Args:
            open_prices (pd.Series): Precios de apertura
            high_prices (pd.Series): Precios máximos
            low_prices (pd.Series): Precios mínimos
            close_prices (pd.Series): Precios de cierre
            
        Returns:
            pd.Series: Serie con valores -100 (three black crows bajista), 0 (no pattern)
        """
        try:
            return talib.CDL3BLACKCROWS(open_prices.values, high_prices.values, 
                                      low_prices.values, close_prices.values)
        except Exception as e:
            self.logger.error(f"Error detectando Three Black Crows: {str(e)}")
            return pd.Series(0, index=close_prices.index)
    
    def detect_rejection_candles(self, df: pd.DataFrame, 
                               rejection_ratio: float = 0.6) -> pd.Series:
        """
        Detecta velas de rechazo personalizadas.
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            rejection_ratio (float): Ratio mínimo para considerar rechazo (default: 0.6)
            
        Returns:
            pd.Series: Serie con valores 1 (rechazo alcista), -1 (rechazo bajista), 0 (no rechazo)
        """
        try:
            rejection_signals = pd.Series(0, index=df.index)
            
            for i in range(len(df)):
                open_price = df.iloc[i]['open']
                high_price = df.iloc[i]['high']
                low_price = df.iloc[i]['low']
                close_price = df.iloc[i]['close']
                
                # Calcular el rango total de la vela
                total_range = high_price - low_price
                
                if total_range == 0:
                    continue
                
                # Calcular el cuerpo de la vela
                body_size = abs(close_price - open_price)
                
                # Calcular las sombras
                upper_shadow = high_price - max(open_price, close_price)
                lower_shadow = min(open_price, close_price) - low_price
                
                # Detectar rechazo alcista (sombra inferior larga)
                if (lower_shadow / total_range >= rejection_ratio and 
                    body_size / total_range <= 0.4 and
                    close_price > open_price):
                    rejection_signals.iloc[i] = 1
                
                # Detectar rechazo bajista (sombra superior larga)
                elif (upper_shadow / total_range >= rejection_ratio and 
                      body_size / total_range <= 0.4 and
                      close_price < open_price):
                    rejection_signals.iloc[i] = -1
            
            return rejection_signals
            
        except Exception as e:
            self.logger.error(f"Error detectando velas de rechazo: {str(e)}")
            return pd.Series(0, index=df.index)
    
    def detect_pin_bars(self, df: pd.DataFrame, 
                       pin_bar_ratio: float = 0.7) -> pd.Series:
        """
        Detecta pin bars (velas con sombras largas y cuerpo pequeño).
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            pin_bar_ratio (float): Ratio mínimo para considerar pin bar (default: 0.7)
            
        Returns:
            pd.Series: Serie con valores 1 (pin bar alcista), -1 (pin bar bajista), 0 (no pin bar)
        """
        try:
            pin_bar_signals = pd.Series(0, index=df.index)
            
            for i in range(len(df)):
                open_price = df.iloc[i]['open']
                high_price = df.iloc[i]['high']
                low_price = df.iloc[i]['low']
                close_price = df.iloc[i]['close']
                
                # Calcular el rango total de la vela
                total_range = high_price - low_price
                
                if total_range == 0:
                    continue
                
                # Calcular el cuerpo de la vela
                body_size = abs(close_price - open_price)
                
                # Calcular las sombras
                upper_shadow = high_price - max(open_price, close_price)
                lower_shadow = min(open_price, close_price) - low_price
                
                # Pin bar alcista (sombra inferior larga)
                if (lower_shadow / total_range >= pin_bar_ratio and 
                    body_size / total_range <= 0.3):
                    pin_bar_signals.iloc[i] = 1
                
                # Pin bar bajista (sombra superior larga)
                elif (upper_shadow / total_range >= pin_bar_ratio and 
                      body_size / total_range <= 0.3):
                    pin_bar_signals.iloc[i] = -1
            
            return pin_bar_signals
            
        except Exception as e:
            self.logger.error(f"Error detectando pin bars: {str(e)}")
            return pd.Series(0, index=df.index)
    
    def analyze_all_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analiza todos los patrones de velas para un DataFrame.
        
        Args:
            df (pd.DataFrame): DataFrame con datos OHLCV
            
        Returns:
            pd.DataFrame: DataFrame con todos los patrones agregados
        """
        try:
            result_df = df.copy()
            
            # Patrones básicos de TA-Lib
            result_df['doji'] = self.doji(df['open'], df['high'], df['low'], df['close'])
            result_df['hammer'] = self.hammer(df['open'], df['high'], df['low'], df['close'])
            result_df['hanging_man'] = self.hanging_man(df['open'], df['high'], df['low'], df['close'])
            result_df['engulfing'] = self.engulfing(df['open'], df['high'], df['low'], df['close'])
            result_df['morning_star'] = self.morning_star(df['open'], df['high'], df['low'], df['close'])
            result_df['evening_star'] = self.evening_star(df['open'], df['high'], df['low'], df['close'])
            result_df['shooting_star'] = self.shooting_star(df['open'], df['high'], df['low'], df['close'])
            result_df['three_white_soldiers'] = self.three_white_soldiers(df['open'], df['high'], df['low'], df['close'])
            result_df['three_black_crows'] = self.three_black_crows(df['open'], df['high'], df['low'], df['close'])
            
            # Patrones personalizados
            result_df['rejection_candles'] = self.detect_rejection_candles(df)
            result_df['pin_bars'] = self.detect_pin_bars(df)
            
            self.logger.info("Análisis de patrones de velas completado exitosamente")
            return result_df
            
        except Exception as e:
            self.logger.error(f"Error analizando patrones: {str(e)}")
            return df

