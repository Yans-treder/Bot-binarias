"""
Gestor de estrategias de trading.
"""

import logging
from typing import Dict, List, Optional, Any
from .fibonacci_strategy import FibonacciStrategy

class StrategyManager:
    """
    Gestor central para todas las estrategias de trading.
    """
    
    def __init__(self, config: Dict = None):
        """
        Inicializa el gestor de estrategias.
        
        Args:
            config (Dict): Configuración del gestor
        """
        self.logger = logging.getLogger("strategy_manager")
        self.config = config or {}
        self.strategies = {}
        self.active_strategies = []
        
        # Inicializar estrategias disponibles
        self._initialize_strategies()
    
    def _initialize_strategies(self):
        """
        Inicializa todas las estrategias disponibles.
        """
        try:
            # Estrategia de Fibonacci
            fibonacci_config = self.config.get('fibonacci', {})
            self.strategies['fibonacci'] = FibonacciStrategy(fibonacci_config)
            
            # Aquí se pueden agregar más estrategias en el futuro
            # self.strategies['rsi_divergence'] = RSIDivergenceStrategy()
            # self.strategies['breakout'] = BreakoutStrategy()
            
            self.logger.info(f"Inicializadas {len(self.strategies)} estrategias")
            
        except Exception as e:
            self.logger.error(f"Error inicializando estrategias: {str(e)}")
    
    def add_strategy(self, name: str, strategy_instance):
        """
        Agrega una nueva estrategia al gestor.
        
        Args:
            name (str): Nombre de la estrategia
            strategy_instance: Instancia de la estrategia
        """
        try:
            self.strategies[name] = strategy_instance
            self.logger.info(f"Estrategia '{name}' agregada exitosamente")
            
        except Exception as e:
            self.logger.error(f"Error agregando estrategia '{name}': {str(e)}")
    
    def activate_strategy(self, strategy_name: str) -> bool:
        """
        Activa una estrategia específica.
        
        Args:
            strategy_name (str): Nombre de la estrategia a activar
            
        Returns:
            bool: True si se activó exitosamente, False en caso contrario
        """
        try:
            if strategy_name not in self.strategies:
                self.logger.error(f"Estrategia '{strategy_name}' no encontrada")
                return False
            
            if strategy_name not in self.active_strategies:
                self.active_strategies.append(strategy_name)
                self.logger.info(f"Estrategia '{strategy_name}' activada")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error activando estrategia '{strategy_name}': {str(e)}")
            return False
    
    def deactivate_strategy(self, strategy_name: str) -> bool:
        """
        Desactiva una estrategia específica.
        
        Args:
            strategy_name (str): Nombre de la estrategia a desactivar
            
        Returns:
            bool: True si se desactivó exitosamente, False en caso contrario
        """
        try:
            if strategy_name in self.active_strategies:
                self.active_strategies.remove(strategy_name)
                self.logger.info(f"Estrategia '{strategy_name}' desactivada")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error desactivando estrategia '{strategy_name}': {str(e)}")
            return False
    
    def analyze_market(self, df, asset: str = None) -> Dict:
        """
        Analiza el mercado usando todas las estrategias activas.
        
        Args:
            df: DataFrame con datos de mercado
            asset (str): Nombre del activo (opcional)
            
        Returns:
            Dict: Resultados del análisis de todas las estrategias
        """
        try:
            results = {
                'timestamp': df.index[-1] if not df.empty else None,
                'asset': asset,
                'strategies': {},
                'signals': [],
                'summary': {}
            }
            
            # Analizar con cada estrategia activa
            for strategy_name in self.active_strategies:
                if strategy_name in self.strategies:
                    try:
                        strategy = self.strategies[strategy_name]
                        analysis = strategy.analyze(df)
                        results['strategies'][strategy_name] = analysis
                        
                        # Recopilar señales
                        if analysis.get('signal'):
                            signal = analysis['signal'].copy()
                            signal['strategy_name'] = strategy_name
                            results['signals'].append(signal)
                        
                        if analysis.get('variant_signal'):
                            variant_signal = analysis['variant_signal'].copy()
                            variant_signal['strategy_name'] = strategy_name
                            variant_signal['is_variant'] = True
                            results['signals'].append(variant_signal)
                            
                    except Exception as e:
                        self.logger.error(f"Error analizando con estrategia '{strategy_name}': {str(e)}")
                        results['strategies'][strategy_name] = {'error': str(e)}
            
            # Generar resumen
            results['summary'] = self._generate_summary(results)
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error en análisis de mercado: {str(e)}")
            return {'error': str(e)}
    
    def _generate_summary(self, results: Dict) -> Dict:
        """
        Genera un resumen del análisis de todas las estrategias.
        
        Args:
            results (Dict): Resultados del análisis
            
        Returns:
            Dict: Resumen del análisis
        """
        try:
            summary = {
                'total_strategies': len(self.active_strategies),
                'strategies_with_signals': 0,
                'total_signals': len(results['signals']),
                'signal_directions': {'call': 0, 'put': 0},
                'average_confidence': 0.0,
                'consensus': 'neutral'
            }
            
            if results['signals']:
                # Contar direcciones de señales
                confidences = []
                for signal in results['signals']:
                    direction = signal.get('direction', '').lower()
                    if direction in summary['signal_directions']:
                        summary['signal_directions'][direction] += 1
                    
                    confidence = signal.get('confidence', 0.0)
                    if confidence > 0:
                        confidences.append(confidence)
                
                # Calcular confianza promedio
                if confidences:
                    summary['average_confidence'] = sum(confidences) / len(confidences)
                
                # Determinar consenso
                call_signals = summary['signal_directions']['call']
                put_signals = summary['signal_directions']['put']
                
                if call_signals > put_signals:
                    summary['consensus'] = 'bullish'
                elif put_signals > call_signals:
                    summary['consensus'] = 'bearish'
                else:
                    summary['consensus'] = 'neutral'
                
                # Contar estrategias con señales
                strategies_with_signals = set()
                for signal in results['signals']:
                    strategies_with_signals.add(signal.get('strategy_name'))
                summary['strategies_with_signals'] = len(strategies_with_signals)
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error generando resumen: {str(e)}")
            return {}
    
    def get_best_signal(self, results: Dict) -> Optional[Dict]:
        """
        Obtiene la mejor señal basada en confianza y otros criterios.
        
        Args:
            results (Dict): Resultados del análisis
            
        Returns:
            Optional[Dict]: Mejor señal o None si no hay señales
        """
        try:
            signals = results.get('signals', [])
            if not signals:
                return None
            
            # Ordenar por confianza (descendente)
            sorted_signals = sorted(signals, 
                                  key=lambda x: x.get('confidence', 0.0), 
                                  reverse=True)
            
            # Preferir señales originales sobre variantes
            original_signals = [s for s in sorted_signals if not s.get('is_variant', False)]
            if original_signals:
                return original_signals[0]
            
            # Si solo hay variantes, tomar la de mayor confianza
            return sorted_signals[0]
            
        except Exception as e:
            self.logger.error(f"Error obteniendo mejor señal: {str(e)}")
            return None
    
    def get_active_strategies(self) -> List[str]:
        """
        Obtiene la lista de estrategias activas.
        
        Returns:
            List[str]: Lista de nombres de estrategias activas
        """
        return self.active_strategies.copy()
    
    def get_available_strategies(self) -> List[str]:
        """
        Obtiene la lista de todas las estrategias disponibles.
        
        Returns:
            List[str]: Lista de nombres de estrategias disponibles
        """
        return list(self.strategies.keys())
    
    def get_strategy_info(self, strategy_name: str) -> Optional[Dict]:
        """
        Obtiene información sobre una estrategia específica.
        
        Args:
            strategy_name (str): Nombre de la estrategia
            
        Returns:
            Optional[Dict]: Información de la estrategia o None si no existe
        """
        try:
            if strategy_name not in self.strategies:
                return None
            
            strategy = self.strategies[strategy_name]
            
            info = {
                'name': strategy_name,
                'active': strategy_name in self.active_strategies,
                'class': strategy.__class__.__name__,
                'config': getattr(strategy, 'config', {}),
                'description': getattr(strategy, '__doc__', 'Sin descripción disponible')
            }
            
            return info
            
        except Exception as e:
            self.logger.error(f"Error obteniendo información de estrategia '{strategy_name}': {str(e)}")
            return None
    
    def update_strategy_config(self, strategy_name: str, new_config: Dict) -> bool:
        """
        Actualiza la configuración de una estrategia.
        
        Args:
            strategy_name (str): Nombre de la estrategia
            new_config (Dict): Nueva configuración
            
        Returns:
            bool: True si se actualizó exitosamente, False en caso contrario
        """
        try:
            if strategy_name not in self.strategies:
                self.logger.error(f"Estrategia '{strategy_name}' no encontrada")
                return False
            
            strategy = self.strategies[strategy_name]
            if hasattr(strategy, 'config'):
                strategy.config.update(new_config)
                self.logger.info(f"Configuración de '{strategy_name}' actualizada")
                return True
            else:
                self.logger.warning(f"Estrategia '{strategy_name}' no soporta actualización de configuración")
                return False
                
        except Exception as e:
            self.logger.error(f"Error actualizando configuración de '{strategy_name}': {str(e)}")
            return False

