"""
Conector específico para IQ Option usando la API no oficial.
"""

import time
import logging
from typing import Dict, List, Optional, Any
from .base_connector import BaseConnector

try:
    from iqoptionapi.stable_api import IQ_Option
    IQ_OPTION_AVAILABLE = True
except ImportError:
    IQ_OPTION_AVAILABLE = False
    logging.warning("iqoptionapi no está instalada. Instalar con: pip install git+https://github.com/Lu-Yi-Hsun/iqoptionapi.git")

class IQOptionConnector(BaseConnector):
    """
    Conector específico para IQ Option.
    """
    
    def __init__(self):
        """
        Inicializa el conector de IQ Option.
        """
        super().__init__("iqoption")
        self.api = None
        self.assets_list = []
        
        if not IQ_OPTION_AVAILABLE:
            raise ImportError("La librería iqoptionapi no está disponible")
    
    def connect(self) -> bool:
        """
        Establece conexión con IQ Option.
        
        Returns:
            bool: True si la conexión fue exitosa, False en caso contrario
        """
        try:
            if not self.credentials:
                self.load_credentials()
            
            if not self.credentials.get('username') or not self.credentials.get('password'):
                self.logger.error("Credenciales no disponibles")
                return False
            
            # Crear instancia de la API
            self.api = IQ_Option(
                self.credentials['username'], 
                self.credentials['password']
            )
            
            # Intentar conectar
            check, reason = self.api.connect()
            
            if check:
                self.is_connected = True
                self.logger.info("Conexión exitosa a IQ Option")
                
                # Obtener lista de activos disponibles
                self._load_assets()
                
                return True
            else:
                self.logger.error(f"Error al conectar con IQ Option: {reason}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error en la conexión: {str(e)}")
            return False
    
    def disconnect(self) -> bool:
        """
        Cierra la conexión con IQ Option.
        
        Returns:
            bool: True si la desconexión fue exitosa, False en caso contrario
        """
        try:
            if self.api:
                # La API no tiene un método explícito de desconexión
                # pero podemos marcar como desconectado
                self.is_connected = False
                self.api = None
                self.logger.info("Desconectado de IQ Option")
                return True
            return True
            
        except Exception as e:
            self.logger.error(f"Error al desconectar: {str(e)}")
            return False
    
    def get_balance(self) -> float:
        """
        Obtiene el balance actual de la cuenta.
        
        Returns:
            float: Balance actual
        """
        try:
            if not self.validate_connection():
                return 0.0
            
            balance = self.api.get_balance()
            return float(balance)
            
        except Exception as e:
            self.logger.error(f"Error al obtener balance: {str(e)}")
            return 0.0
    
    def get_assets(self) -> List[str]:
        """
        Obtiene la lista de activos disponibles.
        
        Returns:
            List[str]: Lista de activos disponibles
        """
        return self.assets_list
    
    def _load_assets(self):
        """
        Carga la lista de activos disponibles desde IQ Option.
        """
        try:
            # Lista básica de activos comunes en IQ Option
            # En una implementación real, esto se obtendría dinámicamente
            self.assets_list = [
                "EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD",
                "EURJPY", "EURGBP", "GBPJPY", "AUDJPY", "NZDUSD",
                "GOLD", "SILVER", "OIL", "BITCOIN", "ETHEREUM"
            ]
            
            self.logger.info(f"Cargados {len(self.assets_list)} activos")
            
        except Exception as e:
            self.logger.error(f"Error al cargar activos: {str(e)}")
    
    def get_candles(self, asset: str, timeframe: int, count: int) -> List[Dict]:
        """
        Obtiene datos de velas históricas.
        
        Args:
            asset (str): Nombre del activo
            timeframe (int): Timeframe en segundos
            count (int): Número de velas a obtener
            
        Returns:
            List[Dict]: Lista de velas con formato OHLCV
        """
        try:
            if not self.validate_connection():
                return []
            
            # Obtener timestamp actual
            end_time = time.time()
            
            # Obtener velas desde la API
            candles = self.api.get_candles(asset, timeframe, count, end_time)
            
            if not candles:
                self.logger.warning(f"No se obtuvieron velas para {asset}")
                return []
            
            # Convertir al formato estándar
            formatted_candles = []
            for candle in candles:
                formatted_candle = {
                    'timestamp': candle['from'],
                    'open': float(candle['open']),
                    'high': float(candle['max']),
                    'low': float(candle['min']),
                    'close': float(candle['close']),
                    'volume': float(candle.get('volume', 0))
                }
                formatted_candles.append(formatted_candle)
            
            self.logger.info(f"Obtenidas {len(formatted_candles)} velas para {asset}")
            return formatted_candles
            
        except Exception as e:
            self.logger.error(f"Error al obtener velas: {str(e)}")
            return []
    
    def place_order(self, asset: str, amount: float, direction: str, expiration: int) -> Dict:
        """
        Coloca una orden de opciones binarias.
        
        Args:
            asset (str): Nombre del activo
            amount (float): Monto de la inversión
            direction (str): Dirección de la operación ('call' o 'put')
            expiration (int): Tiempo de expiración en segundos
            
        Returns:
            Dict: Información de la orden colocada
        """
        try:
            if not self.validate_connection():
                return {'success': False, 'error': 'No conectado'}
            
            # Convertir dirección al formato de la API
            api_direction = direction.lower()
            if api_direction not in ['call', 'put']:
                return {'success': False, 'error': 'Dirección inválida'}
            
            # Colocar la orden
            check, order_id = self.api.buy(amount, asset, api_direction, expiration)
            
            if check:
                order_info = {
                    'success': True,
                    'order_id': order_id,
                    'asset': asset,
                    'amount': amount,
                    'direction': direction,
                    'expiration': expiration,
                    'timestamp': time.time()
                }
                
                self.logger.info(f"Orden colocada exitosamente: {order_id}")
                return order_info
            else:
                return {'success': False, 'error': 'Error al colocar orden'}
                
        except Exception as e:
            self.logger.error(f"Error al colocar orden: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def get_order_status(self, order_id: str) -> Dict:
        """
        Obtiene el estado de una orden.
        
        Args:
            order_id (str): ID de la orden
            
        Returns:
            Dict: Estado de la orden
        """
        try:
            if not self.validate_connection():
                return {'success': False, 'error': 'No conectado'}
            
            # Obtener resultado de la orden
            result = self.api.check_win_v3(order_id)
            
            if result is not None:
                return {
                    'success': True,
                    'order_id': order_id,
                    'result': result,
                    'status': 'completed' if result != 0 else 'pending'
                }
            else:
                return {
                    'success': True,
                    'order_id': order_id,
                    'status': 'pending'
                }
                
        except Exception as e:
            self.logger.error(f"Error al obtener estado de orden: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def validate_connection(self) -> bool:
        """
        Valida que la conexión esté activa.
        
        Returns:
            bool: True si la conexión es válida, False en caso contrario
        """
        if not self.is_connected or not self.api:
            return False
        
        try:
            # Verificar conexión usando el método de la API
            return self.api.check_connect()
        except:
            return False

