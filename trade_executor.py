"""
Ejecutor de operaciones de trading.
"""

import time
import uuid
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from enum import Enum

class OrderStatus(Enum):
    """Estados de las órdenes."""
    PENDING = "pending"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"

class OrderType(Enum):
    """Tipos de órdenes."""
    BINARY_OPTION = "binary_option"
    DIGITAL_OPTION = "digital_option"

class TradeExecutor:
    """
    Ejecutor principal de operaciones de trading.
    """
    
    def __init__(self, connector, config: Dict = None):
        """
        Inicializa el ejecutor de operaciones.
        
        Args:
            connector: Conector de la plataforma de trading
            config (Dict): Configuración del ejecutor
        """
        self.connector = connector
        self.logger = logging.getLogger("trade_executor")
        
        # Configuración por defecto
        default_config = {
            'default_expiration': 300,  # 5 minutos en segundos
            'min_amount': 1.0,          # Monto mínimo de inversión
            'max_amount': 1000.0,       # Monto máximo de inversión
            'max_concurrent_trades': 5,  # Máximo de operaciones simultáneas
            'enable_martingale': False,  # Habilitar Martingala
            'martingale_multiplier': 2.0, # Multiplicador de Martingala
            'max_martingale_steps': 3,   # Máximo de pasos de Martingala
            'enable_anti_martingale': False, # Habilitar Anti-Martingala
            'anti_martingale_multiplier': 1.5, # Multiplicador Anti-Martingala
            'execution_delay': 0.5,      # Retraso antes de ejecutar (segundos)
            'retry_attempts': 3,         # Intentos de reintento en caso de error
            'retry_delay': 1.0          # Retraso entre reintentos
        }
        
        self.config = {**default_config, **(config or {})}
        
        # Estado interno
        self.active_orders = {}
        self.order_history = []
        self.martingale_sequence = {}  # Secuencias de Martingala por activo
        self.last_execution_time = {}  # Último tiempo de ejecución por activo
        
    def execute_signal(self, signal: Dict, amount: float = None, 
                      expiration: int = None) -> Dict:
        """
        Ejecuta una señal de trading.
        
        Args:
            signal (Dict): Señal de trading generada por una estrategia
            amount (float): Monto de inversión (opcional)
            expiration (int): Tiempo de expiración en segundos (opcional)
            
        Returns:
            Dict: Resultado de la ejecución
        """
        try:
            # Validar señal
            validation_result = self._validate_signal(signal)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': validation_result['error'],
                    'order_id': None
                }
            
            # Determinar parámetros de la operación
            trade_amount = amount or self._calculate_trade_amount(signal)
            trade_expiration = expiration or self.config['default_expiration']
            
            # Validar parámetros
            param_validation = self._validate_trade_parameters(trade_amount, trade_expiration)
            if not param_validation['valid']:
                return {
                    'success': False,
                    'error': param_validation['error'],
                    'order_id': None
                }
            
            # Verificar límites de operaciones concurrentes
            if len(self.active_orders) >= self.config['max_concurrent_trades']:
                return {
                    'success': False,
                    'error': 'Límite de operaciones concurrentes alcanzado',
                    'order_id': None
                }
            
            # Aplicar retraso de ejecución si está configurado
            if self.config['execution_delay'] > 0:
                time.sleep(self.config['execution_delay'])
            
            # Ejecutar la operación
            execution_result = self._execute_trade(signal, trade_amount, trade_expiration)
            
            if execution_result['success']:
                # Registrar la operación
                self._register_order(execution_result['order_info'])
                
                self.logger.info(f"Operación ejecutada exitosamente: {execution_result['order_id']}")
                
                return {
                    'success': True,
                    'order_id': execution_result['order_id'],
                    'order_info': execution_result['order_info'],
                    'message': 'Operación ejecutada exitosamente'
                }
            else:
                return {
                    'success': False,
                    'error': execution_result['error'],
                    'order_id': None
                }
                
        except Exception as e:
            self.logger.error(f"Error ejecutando señal: {str(e)}")
            return {
                'success': False,
                'error': f"Error interno: {str(e)}",
                'order_id': None
            }
    
    def _validate_signal(self, signal: Dict) -> Dict:
        """
        Valida una señal de trading.
        
        Args:
            signal (Dict): Señal a validar
            
        Returns:
            Dict: Resultado de la validación
        """
        try:
            # Verificar campos requeridos
            required_fields = ['direction', 'entry_price', 'strategy']
            for field in required_fields:
                if field not in signal:
                    return {
                        'valid': False,
                        'error': f"Campo requerido faltante: {field}"
                    }
            
            # Validar dirección
            if signal['direction'].lower() not in ['call', 'put']:
                return {
                    'valid': False,
                    'error': "Dirección inválida. Debe ser 'call' o 'put'"
                }
            
            # Validar precio de entrada
            if not isinstance(signal['entry_price'], (int, float)) or signal['entry_price'] <= 0:
                return {
                    'valid': False,
                    'error': "Precio de entrada inválido"
                }
            
            # Validar confianza si está presente
            if 'confidence' in signal:
                confidence = signal['confidence']
                if not isinstance(confidence, (int, float)) or not (0 <= confidence <= 1):
                    return {
                        'valid': False,
                        'error': "Nivel de confianza inválido (debe estar entre 0 y 1)"
                    }
            
            return {'valid': True, 'error': None}
            
        except Exception as e:
            return {
                'valid': False,
                'error': f"Error validando señal: {str(e)}"
            }
    
    def _validate_trade_parameters(self, amount: float, expiration: int) -> Dict:
        """
        Valida los parámetros de una operación.
        
        Args:
            amount (float): Monto de inversión
            expiration (int): Tiempo de expiración
            
        Returns:
            Dict: Resultado de la validación
        """
        try:
            # Validar monto
            if not isinstance(amount, (int, float)) or amount <= 0:
                return {
                    'valid': False,
                    'error': "Monto de inversión inválido"
                }
            
            if amount < self.config['min_amount']:
                return {
                    'valid': False,
                    'error': f"Monto menor al mínimo permitido ({self.config['min_amount']})"
                }
            
            if amount > self.config['max_amount']:
                return {
                    'valid': False,
                    'error': f"Monto mayor al máximo permitido ({self.config['max_amount']})"
                }
            
            # Validar expiración
            if not isinstance(expiration, int) or expiration <= 0:
                return {
                    'valid': False,
                    'error': "Tiempo de expiración inválido"
                }
            
            # Verificar balance disponible
            try:
                current_balance = self.connector.get_balance()
                if current_balance < amount:
                    return {
                        'valid': False,
                        'error': f"Balance insuficiente. Disponible: {current_balance}, Requerido: {amount}"
                    }
            except Exception as e:
                self.logger.warning(f"No se pudo verificar balance: {str(e)}")
            
            return {'valid': True, 'error': None}
            
        except Exception as e:
            return {
                'valid': False,
                'error': f"Error validando parámetros: {str(e)}"
            }
    
    def _calculate_trade_amount(self, signal: Dict) -> float:
        """
        Calcula el monto de inversión basado en la señal y configuración.
        
        Args:
            signal (Dict): Señal de trading
            
        Returns:
            float: Monto de inversión calculado
        """
        try:
            # Monto base (puede ser configurado)
            base_amount = self.config.get('base_amount', 10.0)
            
            # Ajustar según confianza de la señal
            confidence = signal.get('confidence', 0.5)
            confidence_multiplier = 0.5 + (confidence * 0.5)  # Entre 0.5 y 1.0
            
            calculated_amount = base_amount * confidence_multiplier
            
            # Aplicar Martingala si está habilitada
            if self.config['enable_martingale']:
                asset = signal.get('asset', 'default')
                calculated_amount = self._apply_martingale(asset, calculated_amount)
            
            # Aplicar Anti-Martingala si está habilitada
            elif self.config['enable_anti_martingale']:
                asset = signal.get('asset', 'default')
                calculated_amount = self._apply_anti_martingale(asset, calculated_amount)
            
            # Asegurar que esté dentro de los límites
            calculated_amount = max(self.config['min_amount'], 
                                  min(calculated_amount, self.config['max_amount']))
            
            return round(calculated_amount, 2)
            
        except Exception as e:
            self.logger.error(f"Error calculando monto: {str(e)}")
            return self.config.get('base_amount', 10.0)
    
    def _apply_martingale(self, asset: str, base_amount: float) -> float:
        """
        Aplica la estrategia de Martingala.
        
        Args:
            asset (str): Activo
            base_amount (float): Monto base
            
        Returns:
            float: Monto ajustado por Martingala
        """
        try:
            if asset not in self.martingale_sequence:
                self.martingale_sequence[asset] = {'step': 0, 'base_amount': base_amount}
                return base_amount
            
            sequence = self.martingale_sequence[asset]
            
            # Verificar si la última operación fue perdedora
            last_order = self._get_last_order_for_asset(asset)
            if last_order and last_order.get('result', 0) < 0:
                # Incrementar paso de Martingala
                sequence['step'] = min(sequence['step'] + 1, self.config['max_martingale_steps'])
            else:
                # Resetear secuencia si ganó
                sequence['step'] = 0
            
            # Calcular monto con Martingala
            multiplier = self.config['martingale_multiplier'] ** sequence['step']
            return base_amount * multiplier
            
        except Exception as e:
            self.logger.error(f"Error aplicando Martingala: {str(e)}")
            return base_amount
    
    def _apply_anti_martingale(self, asset: str, base_amount: float) -> float:
        """
        Aplica la estrategia de Anti-Martingala.
        
        Args:
            asset (str): Activo
            base_amount (float): Monto base
            
        Returns:
            float: Monto ajustado por Anti-Martingala
        """
        try:
            # Anti-Martingala: aumentar monto después de ganar
            last_order = self._get_last_order_for_asset(asset)
            if last_order and last_order.get('result', 0) > 0:
                multiplier = self.config['anti_martingale_multiplier']
                return base_amount * multiplier
            
            return base_amount
            
        except Exception as e:
            self.logger.error(f"Error aplicando Anti-Martingala: {str(e)}")
            return base_amount
    
    def _execute_trade(self, signal: Dict, amount: float, expiration: int) -> Dict:
        """
        Ejecuta la operación en la plataforma.
        
        Args:
            signal (Dict): Señal de trading
            amount (float): Monto de inversión
            expiration (int): Tiempo de expiración
            
        Returns:
            Dict: Resultado de la ejecución
        """
        try:
            asset = signal.get('asset', 'EURUSD')
            direction = signal['direction'].lower()
            
            # Intentar ejecutar con reintentos
            for attempt in range(self.config['retry_attempts']):
                try:
                    # Ejecutar en el conector
                    result = self.connector.place_order(asset, amount, direction, expiration)
                    
                    if result.get('success'):
                        # Crear información completa de la orden
                        order_info = {
                            'order_id': result['order_id'],
                            'internal_id': str(uuid.uuid4()),
                            'asset': asset,
                            'direction': direction,
                            'amount': amount,
                            'expiration': expiration,
                            'entry_price': signal['entry_price'],
                            'strategy': signal['strategy'],
                            'confidence': signal.get('confidence', 0.5),
                            'timestamp': datetime.now(),
                            'status': OrderStatus.ACTIVE,
                            'signal_data': signal
                        }
                        
                        return {
                            'success': True,
                            'order_id': result['order_id'],
                            'order_info': order_info
                        }
                    else:
                        error_msg = result.get('error', 'Error desconocido')
                        if attempt < self.config['retry_attempts'] - 1:
                            self.logger.warning(f"Intento {attempt + 1} falló: {error_msg}. Reintentando...")
                            time.sleep(self.config['retry_delay'])
                            continue
                        else:
                            return {
                                'success': False,
                                'error': f"Error después de {self.config['retry_attempts']} intentos: {error_msg}"
                            }
                
                except Exception as e:
                    if attempt < self.config['retry_attempts'] - 1:
                        self.logger.warning(f"Excepción en intento {attempt + 1}: {str(e)}. Reintentando...")
                        time.sleep(self.config['retry_delay'])
                        continue
                    else:
                        raise e
            
            return {
                'success': False,
                'error': 'Todos los intentos de ejecución fallaron'
            }
            
        except Exception as e:
            self.logger.error(f"Error ejecutando operación: {str(e)}")
            return {
                'success': False,
                'error': f"Error interno: {str(e)}"
            }
    
    def _register_order(self, order_info: Dict):
        """
        Registra una orden en el sistema.
        
        Args:
            order_info (Dict): Información de la orden
        """
        try:
            order_id = order_info['order_id']
            self.active_orders[order_id] = order_info
            self.order_history.append(order_info.copy())
            
            # Actualizar tiempo de última ejecución
            asset = order_info['asset']
            self.last_execution_time[asset] = time.time()
            
            self.logger.info(f"Orden registrada: {order_id}")
            
        except Exception as e:
            self.logger.error(f"Error registrando orden: {str(e)}")
    
    def _get_last_order_for_asset(self, asset: str) -> Optional[Dict]:
        """
        Obtiene la última orden para un activo específico.
        
        Args:
            asset (str): Nombre del activo
            
        Returns:
            Optional[Dict]: Última orden o None si no existe
        """
        try:
            asset_orders = [order for order in self.order_history 
                          if order.get('asset') == asset]
            
            if asset_orders:
                return max(asset_orders, key=lambda x: x.get('timestamp', datetime.min))
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error obteniendo última orden: {str(e)}")
            return None
    
    def update_orders_status(self):
        """
        Actualiza el estado de todas las órdenes activas.
        """
        try:
            orders_to_remove = []
            
            for order_id, order_info in self.active_orders.items():
                try:
                    # Obtener estado actual de la orden
                    status_result = self.connector.get_order_status(order_id)
                    
                    if status_result.get('success'):
                        order_status = status_result.get('status', 'pending')
                        
                        if order_status == 'completed':
                            # Orden completada, actualizar resultado
                            result = status_result.get('result', 0)
                            order_info['result'] = result
                            order_info['status'] = OrderStatus.COMPLETED
                            order_info['completed_at'] = datetime.now()
                            
                            # Marcar para remover de órdenes activas
                            orders_to_remove.append(order_id)
                            
                            # Actualizar secuencia de Martingala
                            asset = order_info['asset']
                            if asset in self.martingale_sequence:
                                if result > 0:
                                    # Ganó, resetear secuencia
                                    self.martingale_sequence[asset]['step'] = 0
                                # Si perdió, la secuencia se actualizará en la próxima operación
                            
                            self.logger.info(f"Orden completada: {order_id}, Resultado: {result}")
                        
                        elif order_status == 'failed' or order_status == 'cancelled':
                            order_info['status'] = OrderStatus.FAILED if order_status == 'failed' else OrderStatus.CANCELLED
                            orders_to_remove.append(order_id)
                            
                            self.logger.warning(f"Orden {order_status}: {order_id}")
                    
                except Exception as e:
                    self.logger.error(f"Error actualizando estado de orden {order_id}: {str(e)}")
            
            # Remover órdenes completadas/fallidas de la lista activa
            for order_id in orders_to_remove:
                if order_id in self.active_orders:
                    del self.active_orders[order_id]
            
        except Exception as e:
            self.logger.error(f"Error actualizando estados de órdenes: {str(e)}")
    
    def get_active_orders(self) -> List[Dict]:
        """
        Obtiene todas las órdenes activas.
        
        Returns:
            List[Dict]: Lista de órdenes activas
        """
        return list(self.active_orders.values())
    
    def get_order_history(self, limit: int = None) -> List[Dict]:
        """
        Obtiene el historial de órdenes.
        
        Args:
            limit (int): Límite de órdenes a retornar (opcional)
            
        Returns:
            List[Dict]: Historial de órdenes
        """
        if limit:
            return self.order_history[-limit:]
        return self.order_history.copy()
    
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancela una orden activa.
        
        Args:
            order_id (str): ID de la orden a cancelar
            
        Returns:
            bool: True si se canceló exitosamente, False en caso contrario
        """
        try:
            if order_id in self.active_orders:
                # Marcar como cancelada
                self.active_orders[order_id]['status'] = OrderStatus.CANCELLED
                self.active_orders[order_id]['cancelled_at'] = datetime.now()
                
                # Remover de órdenes activas
                del self.active_orders[order_id]
                
                self.logger.info(f"Orden cancelada: {order_id}")
                return True
            else:
                self.logger.warning(f"Orden no encontrada para cancelar: {order_id}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error cancelando orden {order_id}: {str(e)}")
            return False
    
    def get_statistics(self) -> Dict:
        """
        Obtiene estadísticas de trading.
        
        Returns:
            Dict: Estadísticas de trading
        """
        try:
            completed_orders = [order for order in self.order_history 
                              if order.get('status') == OrderStatus.COMPLETED and 'result' in order]
            
            if not completed_orders:
                return {
                    'total_orders': len(self.order_history),
                    'completed_orders': 0,
                    'active_orders': len(self.active_orders),
                    'win_rate': 0.0,
                    'total_profit': 0.0,
                    'average_profit': 0.0
                }
            
            # Calcular estadísticas
            total_orders = len(self.order_history)
            completed_count = len(completed_orders)
            active_count = len(self.active_orders)
            
            winning_orders = [order for order in completed_orders if order['result'] > 0]
            win_rate = len(winning_orders) / completed_count if completed_count > 0 else 0.0
            
            total_profit = sum(order['result'] for order in completed_orders)
            average_profit = total_profit / completed_count if completed_count > 0 else 0.0
            
            return {
                'total_orders': total_orders,
                'completed_orders': completed_count,
                'active_orders': active_count,
                'winning_orders': len(winning_orders),
                'losing_orders': completed_count - len(winning_orders),
                'win_rate': round(win_rate * 100, 2),
                'total_profit': round(total_profit, 2),
                'average_profit': round(average_profit, 2),
                'best_trade': max(completed_orders, key=lambda x: x['result'])['result'] if completed_orders else 0,
                'worst_trade': min(completed_orders, key=lambda x: x['result'])['result'] if completed_orders else 0
            }
            
        except Exception as e:
            self.logger.error(f"Error calculando estadísticas: {str(e)}")
            return {'error': str(e)}

