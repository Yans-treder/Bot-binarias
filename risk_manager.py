"""
Gestor de riesgo para el bot de trading.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from enum import Enum

class RiskLevel(Enum):
    """Niveles de riesgo."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RiskManager:
    """
    Gestor de riesgo que controla y limita las operaciones de trading.
    """
    
    def __init__(self, config: Dict = None):
        """
        Inicializa el gestor de riesgo.
        
        Args:
            config (Dict): Configuración del gestor de riesgo
        """
        self.logger = logging.getLogger("risk_manager")
        
        # Configuración por defecto
        default_config = {
            # Límites diarios
            'daily_loss_limit': 100.0,      # Pérdida máxima diaria
            'daily_profit_target': 200.0,   # Objetivo de ganancia diaria
            'daily_trade_limit': 50,        # Máximo de operaciones por día
            
            # Límites por operación
            'max_trade_amount': 50.0,       # Monto máximo por operación
            'min_trade_amount': 1.0,        # Monto mínimo por operación
            'max_risk_per_trade': 0.02,     # Máximo 2% del balance por operación
            
            # Límites de exposición
            'max_concurrent_trades': 3,     # Máximo de operaciones simultáneas
            'max_exposure_per_asset': 100.0, # Exposición máxima por activo
            'max_total_exposure': 200.0,    # Exposición total máxima
            
            # Límites de tiempo
            'min_time_between_trades': 60,  # Tiempo mínimo entre operaciones (segundos)
            'trading_hours_start': 8,       # Hora de inicio de trading (24h)
            'trading_hours_end': 18,        # Hora de fin de trading (24h)
            'enable_weekend_trading': False, # Permitir trading en fines de semana
            
            # Gestión de drawdown
            'max_drawdown_percent': 20.0,   # Máximo drawdown permitido (%)
            'drawdown_recovery_factor': 0.5, # Factor de recuperación de drawdown
            
            # Configuración de volatilidad
            'high_volatility_threshold': 2.0, # Umbral de alta volatilidad
            'reduce_size_on_high_vol': True,  # Reducir tamaño en alta volatilidad
            'volatility_reduction_factor': 0.5, # Factor de reducción por volatilidad
            
            # Configuración de confianza
            'min_signal_confidence': 0.6,   # Confianza mínima para ejecutar
            'confidence_size_scaling': True, # Escalar tamaño según confianza
            
            # Configuración de emergencia
            'emergency_stop': False,        # Parada de emergencia
            'auto_stop_on_limit': True,     # Parar automáticamente al alcanzar límites
        }
        
        self.config = {**default_config, **(config or {})}
        
        # Estado interno
        self.daily_stats = {
            'date': datetime.now().date(),
            'total_profit': 0.0,
            'total_loss': 0.0,
            'trade_count': 0,
            'winning_trades': 0,
            'losing_trades': 0
        }
        
        self.current_exposure = {}  # Exposición actual por activo
        self.last_trade_time = {}   # Último tiempo de operación por activo
        self.peak_balance = 0.0     # Balance máximo alcanzado
        self.current_drawdown = 0.0 # Drawdown actual
        
    def evaluate_signal(self, signal: Dict, current_balance: float, 
                       active_trades: List[Dict]) -> Dict:
        """
        Evalúa una señal de trading desde la perspectiva de riesgo.
        
        Args:
            signal (Dict): Señal de trading a evaluar
            current_balance (float): Balance actual de la cuenta
            active_trades (List[Dict]): Lista de operaciones activas
            
        Returns:
            Dict: Resultado de la evaluación de riesgo
        """
        try:
            # Actualizar estadísticas diarias si es necesario
            self._update_daily_stats()
            
            # Actualizar balance máximo y drawdown
            self._update_drawdown(current_balance)
            
            # Realizar todas las verificaciones de riesgo
            risk_checks = [
                self._check_emergency_stop(),
                self._check_daily_limits(),
                self._check_signal_confidence(signal),
                self._check_trading_hours(),
                self._check_concurrent_trades(active_trades),
                self._check_exposure_limits(signal, active_trades),
                self._check_time_between_trades(signal),
                self._check_drawdown_limits(),
                self._check_balance_limits(current_balance)
            ]
            
            # Verificar si alguna verificación falló
            failed_checks = [check for check in risk_checks if not check['passed']]
            
            if failed_checks:
                # Hay restricciones de riesgo
                return {
                    'approved': False,
                    'risk_level': self._calculate_risk_level(failed_checks),
                    'restrictions': failed_checks,
                    'recommended_action': 'reject',
                    'message': self._generate_risk_message(failed_checks)
                }
            
            # Calcular tamaño de posición recomendado
            recommended_size = self._calculate_position_size(signal, current_balance)
            
            # Evaluar nivel de riesgo general
            risk_level = self._assess_overall_risk(signal, current_balance, active_trades)
            
            return {
                'approved': True,
                'risk_level': risk_level,
                'recommended_size': recommended_size,
                'restrictions': [],
                'recommended_action': 'execute',
                'message': f'Señal aprobada con riesgo {risk_level.value}',
                'risk_metrics': self._get_risk_metrics(current_balance, active_trades)
            }
            
        except Exception as e:
            self.logger.error(f"Error evaluando riesgo: {str(e)}")
            return {
                'approved': False,
                'risk_level': RiskLevel.CRITICAL,
                'restrictions': [{'type': 'system_error', 'message': str(e)}],
                'recommended_action': 'reject',
                'message': f'Error del sistema: {str(e)}'
            }
    
    def _check_emergency_stop(self) -> Dict:
        """
        Verifica si la parada de emergencia está activada.
        
        Returns:
            Dict: Resultado de la verificación
        """
        if self.config['emergency_stop']:
            return {
                'type': 'emergency_stop',
                'passed': False,
                'message': 'Parada de emergencia activada'
            }
        
        return {'type': 'emergency_stop', 'passed': True, 'message': 'OK'}
    
    def _check_daily_limits(self) -> Dict:
        """
        Verifica los límites diarios.
        
        Returns:
            Dict: Resultado de la verificación
        """
        # Verificar pérdida diaria
        if abs(self.daily_stats['total_loss']) >= self.config['daily_loss_limit']:
            return {
                'type': 'daily_loss_limit',
                'passed': False,
                'message': f"Límite de pérdida diaria alcanzado: {abs(self.daily_stats['total_loss'])}"
            }
        
        # Verificar objetivo de ganancia diaria
        if self.daily_stats['total_profit'] >= self.config['daily_profit_target']:
            return {
                'type': 'daily_profit_target',
                'passed': False,
                'message': f"Objetivo de ganancia diaria alcanzado: {self.daily_stats['total_profit']}"
            }
        
        # Verificar límite de operaciones diarias
        if self.daily_stats['trade_count'] >= self.config['daily_trade_limit']:
            return {
                'type': 'daily_trade_limit',
                'passed': False,
                'message': f"Límite de operaciones diarias alcanzado: {self.daily_stats['trade_count']}"
            }
        
        return {'type': 'daily_limits', 'passed': True, 'message': 'OK'}
    
    def _check_signal_confidence(self, signal: Dict) -> Dict:
        """
        Verifica la confianza de la señal.
        
        Args:
            signal (Dict): Señal a verificar
            
        Returns:
            Dict: Resultado de la verificación
        """
        confidence = signal.get('confidence', 0.0)
        
        if confidence < self.config['min_signal_confidence']:
            return {
                'type': 'signal_confidence',
                'passed': False,
                'message': f"Confianza de señal insuficiente: {confidence} < {self.config['min_signal_confidence']}"
            }
        
        return {'type': 'signal_confidence', 'passed': True, 'message': 'OK'}
    
    def _check_trading_hours(self) -> Dict:
        """
        Verifica si estamos dentro del horario de trading.
        
        Returns:
            Dict: Resultado de la verificación
        """
        now = datetime.now()
        current_hour = now.hour
        current_weekday = now.weekday()  # 0 = Lunes, 6 = Domingo
        
        # Verificar fin de semana
        if not self.config['enable_weekend_trading'] and current_weekday >= 5:  # Sábado o Domingo
            return {
                'type': 'weekend_trading',
                'passed': False,
                'message': 'Trading en fin de semana no permitido'
            }
        
        # Verificar horario de trading
        start_hour = self.config['trading_hours_start']
        end_hour = self.config['trading_hours_end']
        
        if not (start_hour <= current_hour < end_hour):
            return {
                'type': 'trading_hours',
                'passed': False,
                'message': f'Fuera del horario de trading ({start_hour}:00 - {end_hour}:00)'
            }
        
        return {'type': 'trading_hours', 'passed': True, 'message': 'OK'}
    
    def _check_concurrent_trades(self, active_trades: List[Dict]) -> Dict:
        """
        Verifica el límite de operaciones concurrentes.
        
        Args:
            active_trades (List[Dict]): Lista de operaciones activas
            
        Returns:
            Dict: Resultado de la verificación
        """
        active_count = len(active_trades)
        max_concurrent = self.config['max_concurrent_trades']
        
        if active_count >= max_concurrent:
            return {
                'type': 'concurrent_trades',
                'passed': False,
                'message': f'Límite de operaciones concurrentes alcanzado: {active_count}/{max_concurrent}'
            }
        
        return {'type': 'concurrent_trades', 'passed': True, 'message': 'OK'}
    
    def _check_exposure_limits(self, signal: Dict, active_trades: List[Dict]) -> Dict:
        """
        Verifica los límites de exposición.
        
        Args:
            signal (Dict): Señal a verificar
            active_trades (List[Dict]): Lista de operaciones activas
            
        Returns:
            Dict: Resultado de la verificación
        """
        asset = signal.get('asset', 'UNKNOWN')
        
        # Calcular exposición actual por activo
        asset_exposure = sum(trade.get('amount', 0) for trade in active_trades 
                           if trade.get('asset') == asset)
        
        # Calcular exposición total
        total_exposure = sum(trade.get('amount', 0) for trade in active_trades)
        
        # Verificar exposición por activo
        if asset_exposure >= self.config['max_exposure_per_asset']:
            return {
                'type': 'asset_exposure',
                'passed': False,
                'message': f'Límite de exposición por activo alcanzado para {asset}: {asset_exposure}'
            }
        
        # Verificar exposición total
        if total_exposure >= self.config['max_total_exposure']:
            return {
                'type': 'total_exposure',
                'passed': False,
                'message': f'Límite de exposición total alcanzado: {total_exposure}'
            }
        
        return {'type': 'exposure_limits', 'passed': True, 'message': 'OK'}
    
    def _check_time_between_trades(self, signal: Dict) -> Dict:
        """
        Verifica el tiempo mínimo entre operaciones.
        
        Args:
            signal (Dict): Señal a verificar
            
        Returns:
            Dict: Resultado de la verificación
        """
        asset = signal.get('asset', 'UNKNOWN')
        current_time = datetime.now().timestamp()
        
        if asset in self.last_trade_time:
            time_since_last = current_time - self.last_trade_time[asset]
            min_time = self.config['min_time_between_trades']
            
            if time_since_last < min_time:
                remaining_time = min_time - time_since_last
                return {
                    'type': 'time_between_trades',
                    'passed': False,
                    'message': f'Tiempo insuficiente desde última operación en {asset}: {remaining_time:.0f}s restantes'
                }
        
        return {'type': 'time_between_trades', 'passed': True, 'message': 'OK'}
    
    def _check_drawdown_limits(self) -> Dict:
        """
        Verifica los límites de drawdown.
        
        Returns:
            Dict: Resultado de la verificación
        """
        max_drawdown = self.config['max_drawdown_percent']
        
        if self.current_drawdown >= max_drawdown:
            return {
                'type': 'drawdown_limit',
                'passed': False,
                'message': f'Límite de drawdown alcanzado: {self.current_drawdown:.2f}% >= {max_drawdown}%'
            }
        
        return {'type': 'drawdown_limit', 'passed': True, 'message': 'OK'}
    
    def _check_balance_limits(self, current_balance: float) -> Dict:
        """
        Verifica los límites relacionados con el balance.
        
        Args:
            current_balance (float): Balance actual
            
        Returns:
            Dict: Resultado de la verificación
        """
        # Verificar balance mínimo (por ejemplo, 10% del balance inicial)
        min_balance = self.peak_balance * 0.1 if self.peak_balance > 0 else 10.0
        
        if current_balance < min_balance:
            return {
                'type': 'minimum_balance',
                'passed': False,
                'message': f'Balance por debajo del mínimo: {current_balance} < {min_balance}'
            }
        
        return {'type': 'balance_limits', 'passed': True, 'message': 'OK'}
    
    def _calculate_position_size(self, signal: Dict, current_balance: float) -> float:
        """
        Calcula el tamaño de posición recomendado.
        
        Args:
            signal (Dict): Señal de trading
            current_balance (float): Balance actual
            
        Returns:
            float: Tamaño de posición recomendado
        """
        try:
            # Tamaño base basado en el riesgo por operación
            base_size = current_balance * self.config['max_risk_per_trade']
            
            # Ajustar por confianza de la señal si está habilitado
            if self.config['confidence_size_scaling']:
                confidence = signal.get('confidence', 0.5)
                confidence_multiplier = 0.5 + (confidence * 0.5)  # Entre 0.5 y 1.0
                base_size *= confidence_multiplier
            
            # Ajustar por volatilidad si está habilitado
            if self.config['reduce_size_on_high_vol']:
                volatility = signal.get('volatility', 'medium')
                if volatility == 'high':
                    base_size *= self.config['volatility_reduction_factor']
            
            # Ajustar por drawdown
            if self.current_drawdown > 10.0:  # Si hay drawdown significativo
                drawdown_factor = 1.0 - (self.current_drawdown / 100.0) * self.config['drawdown_recovery_factor']
                base_size *= max(drawdown_factor, 0.1)  # Mínimo 10% del tamaño original
            
            # Aplicar límites mínimos y máximos
            recommended_size = max(self.config['min_trade_amount'], 
                                 min(base_size, self.config['max_trade_amount']))
            
            return round(recommended_size, 2)
            
        except Exception as e:
            self.logger.error(f"Error calculando tamaño de posición: {str(e)}")
            return self.config['min_trade_amount']
    
    def _calculate_risk_level(self, failed_checks: List[Dict]) -> RiskLevel:
        """
        Calcula el nivel de riesgo basado en las verificaciones fallidas.
        
        Args:
            failed_checks (List[Dict]): Lista de verificaciones fallidas
            
        Returns:
            RiskLevel: Nivel de riesgo calculado
        """
        critical_checks = ['emergency_stop', 'daily_loss_limit', 'drawdown_limit', 'minimum_balance']
        high_checks = ['daily_profit_target', 'daily_trade_limit', 'total_exposure']
        
        for check in failed_checks:
            if check['type'] in critical_checks:
                return RiskLevel.CRITICAL
        
        for check in failed_checks:
            if check['type'] in high_checks:
                return RiskLevel.HIGH
        
        return RiskLevel.MEDIUM
    
    def _assess_overall_risk(self, signal: Dict, current_balance: float, 
                           active_trades: List[Dict]) -> RiskLevel:
        """
        Evalúa el nivel de riesgo general.
        
        Args:
            signal (Dict): Señal de trading
            current_balance (float): Balance actual
            active_trades (List[Dict]): Operaciones activas
            
        Returns:
            RiskLevel: Nivel de riesgo general
        """
        risk_factors = 0
        
        # Factor de confianza
        confidence = signal.get('confidence', 0.5)
        if confidence < 0.7:
            risk_factors += 1
        
        # Factor de volatilidad
        volatility = signal.get('volatility', 'medium')
        if volatility == 'high':
            risk_factors += 1
        
        # Factor de drawdown
        if self.current_drawdown > 10.0:
            risk_factors += 1
        
        # Factor de exposición
        total_exposure = sum(trade.get('amount', 0) for trade in active_trades)
        exposure_ratio = total_exposure / current_balance if current_balance > 0 else 0
        if exposure_ratio > 0.1:  # Más del 10% del balance expuesto
            risk_factors += 1
        
        # Determinar nivel de riesgo
        if risk_factors >= 3:
            return RiskLevel.HIGH
        elif risk_factors >= 2:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def _generate_risk_message(self, failed_checks: List[Dict]) -> str:
        """
        Genera un mensaje descriptivo de los riesgos.
        
        Args:
            failed_checks (List[Dict]): Lista de verificaciones fallidas
            
        Returns:
            str: Mensaje de riesgo
        """
        if not failed_checks:
            return "Sin restricciones de riesgo"
        
        messages = [check['message'] for check in failed_checks]
        return "Restricciones: " + "; ".join(messages)
    
    def _update_daily_stats(self):
        """
        Actualiza las estadísticas diarias si es necesario.
        """
        current_date = datetime.now().date()
        
        if self.daily_stats['date'] != current_date:
            # Nuevo día, resetear estadísticas
            self.daily_stats = {
                'date': current_date,
                'total_profit': 0.0,
                'total_loss': 0.0,
                'trade_count': 0,
                'winning_trades': 0,
                'losing_trades': 0
            }
            self.logger.info("Estadísticas diarias reseteadas para nuevo día")
    
    def _update_drawdown(self, current_balance: float):
        """
        Actualiza el cálculo de drawdown.
        
        Args:
            current_balance (float): Balance actual
        """
        if current_balance > self.peak_balance:
            self.peak_balance = current_balance
            self.current_drawdown = 0.0
        elif self.peak_balance > 0:
            self.current_drawdown = ((self.peak_balance - current_balance) / self.peak_balance) * 100
    
    def _get_risk_metrics(self, current_balance: float, active_trades: List[Dict]) -> Dict:
        """
        Obtiene métricas de riesgo actuales.
        
        Args:
            current_balance (float): Balance actual
            active_trades (List[Dict]): Operaciones activas
            
        Returns:
            Dict: Métricas de riesgo
        """
        total_exposure = sum(trade.get('amount', 0) for trade in active_trades)
        exposure_ratio = (total_exposure / current_balance * 100) if current_balance > 0 else 0
        
        return {
            'current_balance': current_balance,
            'peak_balance': self.peak_balance,
            'current_drawdown': round(self.current_drawdown, 2),
            'total_exposure': total_exposure,
            'exposure_ratio': round(exposure_ratio, 2),
            'active_trades_count': len(active_trades),
            'daily_trades': self.daily_stats['trade_count'],
            'daily_profit': self.daily_stats['total_profit'],
            'daily_loss': self.daily_stats['total_loss']
        }
    
    def record_trade_result(self, trade_result: Dict):
        """
        Registra el resultado de una operación para actualizar estadísticas.
        
        Args:
            trade_result (Dict): Resultado de la operación
        """
        try:
            self._update_daily_stats()
            
            result = trade_result.get('result', 0.0)
            asset = trade_result.get('asset', 'UNKNOWN')
            
            # Actualizar estadísticas diarias
            self.daily_stats['trade_count'] += 1
            
            if result > 0:
                self.daily_stats['total_profit'] += result
                self.daily_stats['winning_trades'] += 1
            else:
                self.daily_stats['total_loss'] += abs(result)
                self.daily_stats['losing_trades'] += 1
            
            # Actualizar tiempo de última operación
            self.last_trade_time[asset] = datetime.now().timestamp()
            
            self.logger.info(f"Resultado de operación registrado: {result} para {asset}")
            
        except Exception as e:
            self.logger.error(f"Error registrando resultado de operación: {str(e)}")
    
    def set_emergency_stop(self, enabled: bool):
        """
        Activa o desactiva la parada de emergencia.
        
        Args:
            enabled (bool): True para activar, False para desactivar
        """
        self.config['emergency_stop'] = enabled
        status = "activada" if enabled else "desactivada"
        self.logger.warning(f"Parada de emergencia {status}")
    
    def get_daily_stats(self) -> Dict:
        """
        Obtiene las estadísticas diarias actuales.
        
        Returns:
            Dict: Estadísticas diarias
        """
        self._update_daily_stats()
        return self.daily_stats.copy()
    
    def reset_daily_stats(self):
        """
        Resetea manualmente las estadísticas diarias.
        """
        current_date = datetime.now().date()
        self.daily_stats = {
            'date': current_date,
            'total_profit': 0.0,
            'total_loss': 0.0,
            'trade_count': 0,
            'winning_trades': 0,
            'losing_trades': 0
        }
        self.logger.info("Estadísticas diarias reseteadas manualmente")

