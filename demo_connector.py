"""
Conector de demostración para pruebas sin conexión real a plataformas.
"""

import time
import random
import logging
from typing import Dict, List, Optional, Any
from .base_connector import BaseConnector

class DemoConnector(BaseConnector):
    """
    Conector de demostración que simula operaciones sin conexión real.
    """
    
    def __init__(self):
        """
        Inicializa el conector de demostración.
        """
        super().__init__("demo")
        self.demo_balance = 10000.0  # Balance inicial de demostración
        self.demo_orders = {}  # Almacén de órdenes simuladas
        self.order_counter = 1
        
        # Activos de demostración
        self.demo_assets = [
            "EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD",
            "EURJPY", "EURGBP", "GBPJPY", "AUDJPY", "NZDUSD",
            "GOLD", "SILVER", "OIL", "BITCOIN", "ETHEREUM"
        ]
        
        # Precios base simulados
        self.base_prices = {
            "EURUSD": 1.0850, "GBPUSD": 1.2650, "USDJPY": 149.50,
            "AUDUSD": 0.6750, "USDCAD": 1.3450, "EURJPY": 162.30,
            "EURGBP": 0.8580, "GBPJPY": 189.20, "AUDJPY": 100.90,
            "NZDUSD": 0.6150, "GOLD": 2050.00, "SILVER": 24.50,
            "OIL": 75.80, "BITCOIN": 43500.00, "ETHEREUM": 2650.00
        }
    
    def connect(self) -> bool:
        """
        Simula conexión exitosa.
        
        Returns:
            bool: Siempre True para demostración
        """
        try:
            time.sleep(0.5)  # Simular tiempo de conexión
            self.is_connected = True
            self.logger.info("Conectado al modo demostración")
            return True
            
        except Exception as e:
            self.logger.error(f"Error en conexión demo: {str(e)}")
            return False
    
    def disconnect(self) -> bool:
        """
        Simula desconexión.
        
        Returns:
            bool: Siempre True para demostración
        """
        try:
            self.is_connected = False
            self.logger.info("Desconectado del modo demostración")
            return True
            
        except Exception as e:
            self.logger.error(f"Error en desconexión demo: {str(e)}")
            return False
    
    def get_balance(self) -> float:
        """
        Retorna el balance simulado.
        
        Returns:
            float: Balance de demostración
        """
        return self.demo_balance
    
    def get_assets(self) -> List[str]:
        """
        Retorna la lista de activos de demostración.
        
        Returns:
            List[str]: Lista de activos simulados
        """
        return self.demo_assets.copy()
    
    def _generate_price(self, asset: str, timestamp: float) -> float:
        """
        Genera un precio simulado para un activo.
        
        Args:
            asset (str): Nombre del activo
            timestamp (float): Timestamp para el precio
            
        Returns:
            float: Precio simulado
        """
        base_price = self.base_prices.get(asset, 1.0)
        
        # Generar variación aleatoria (-0.5% a +0.5%)
        variation = random.uniform(-0.005, 0.005)
        
        # Agregar algo de tendencia basada en el tiempo
        time_factor = (timestamp % 3600) / 3600  # Factor basado en la hora
        trend = math.sin(time_factor * 2 * math.pi) * 0.002
        
        return base_price * (1 + variation + trend)
    
    def get_candles(self, asset: str, timeframe: int, count: int) -> List[Dict]:
        """
        Genera velas simuladas.
        
        Args:
            asset (str): Nombre del activo
            timeframe (int): Timeframe en segundos
            count (int): Número de velas a generar
            
        Returns:
            List[Dict]: Lista de velas simuladas
        """
        try:
            if asset not in self.demo_assets:
                self.logger.warning(f"Activo {asset} no disponible en demo")
                return []
            
            candles = []
            current_time = time.time()
            
            for i in range(count):
                candle_time = current_time - (count - i - 1) * timeframe
                
                # Generar precios OHLC
                open_price = self._generate_price(asset, candle_time)
                close_price = self._generate_price(asset, candle_time + timeframe)
                
                # High y Low basados en Open y Close
                high_price = max(open_price, close_price) * random.uniform(1.0, 1.002)
                low_price = min(open_price, close_price) * random.uniform(0.998, 1.0)
                
                candle = {
                    'timestamp': int(candle_time),
                    'open': round(open_price, 5),
                    'high': round(high_price, 5),
                    'low': round(low_price, 5),
                    'close': round(close_price, 5),
                    'volume': random.randint(100, 1000)
                }
                candles.append(candle)
            
            self.logger.info(f"Generadas {len(candles)} velas demo para {asset}")
            return candles
            
        except Exception as e:
            self.logger.error(f"Error al generar velas demo: {str(e)}")
            return []
    
    def place_order(self, asset: str, amount: float, direction: str, expiration: int) -> Dict:
        """
        Simula colocación de orden.
        
        Args:
            asset (str): Nombre del activo
            amount (float): Monto de la inversión
            direction (str): Dirección de la operación ('call' o 'put')
            expiration (int): Tiempo de expiración en segundos
            
        Returns:
            Dict: Información de la orden simulada
        """
        try:
            if not self.validate_connection():
                return {'success': False, 'error': 'No conectado'}
            
            if asset not in self.demo_assets:
                return {'success': False, 'error': 'Activo no disponible'}
            
            if amount > self.demo_balance:
                return {'success': False, 'error': 'Balance insuficiente'}
            
            if direction.lower() not in ['call', 'put']:
                return {'success': False, 'error': 'Dirección inválida'}
            
            # Generar ID de orden
            order_id = f"DEMO_{self.order_counter:06d}"
            self.order_counter += 1
            
            # Precio de entrada simulado
            entry_price = self._generate_price(asset, time.time())
            
            # Crear orden simulada
            order_info = {
                'success': True,
                'order_id': order_id,
                'asset': asset,
                'amount': amount,
                'direction': direction.lower(),
                'expiration': expiration,
                'entry_price': entry_price,
                'timestamp': time.time(),
                'status': 'active'
            }
            
            # Almacenar orden
            self.demo_orders[order_id] = order_info
            
            # Reducir balance
            self.demo_balance -= amount
            
            self.logger.info(f"Orden demo colocada: {order_id} - {asset} {direction} ${amount}")
            return order_info
            
        except Exception as e:
            self.logger.error(f"Error al colocar orden demo: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def get_order_status(self, order_id: str) -> Dict:
        """
        Simula obtención de estado de orden.
        
        Args:
            order_id (str): ID de la orden
            
        Returns:
            Dict: Estado simulado de la orden
        """
        try:
            if order_id not in self.demo_orders:
                return {'success': False, 'error': 'Orden no encontrada'}
            
            order = self.demo_orders[order_id]
            current_time = time.time()
            
            # Verificar si la orden ha expirado
            if current_time >= order['timestamp'] + order['expiration']:
                if order['status'] == 'active':
                    # Simular resultado de la orden
                    exit_price = self._generate_price(order['asset'], current_time)
                    
                    # Determinar si ganó o perdió (simulado)
                    if order['direction'] == 'call':
                        won = exit_price > order['entry_price']
                    else:  # put
                        won = exit_price < order['entry_price']
                    
                    # Calcular payout (simulado 80% de ganancia)
                    if won:
                        payout = order['amount'] * 1.8
                        self.demo_balance += payout
                        result = payout - order['amount']  # Ganancia neta
                    else:
                        result = -order['amount']  # Pérdida total
                    
                    # Actualizar orden
                    order.update({
                        'status': 'completed',
                        'exit_price': exit_price,
                        'result': result,
                        'won': won
                    })
                    
                    self.logger.info(f"Orden demo completada: {order_id} - {'WON' if won else 'LOST'} ${result}")
            
            return {
                'success': True,
                'order_id': order_id,
                **order
            }
            
        except Exception as e:
            self.logger.error(f"Error al obtener estado de orden demo: {str(e)}")
            return {'success': False, 'error': str(e)}

# Importar math para la función sin
import math

