"""
Pruebas de integración del sistema completo.
"""

import unittest
import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Agregar el directorio de módulos al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from modules.connectivity.demo_connector import DemoConnector
from modules.market_data.data_collector import DataCollector
from modules.market_data.technical_indicators import TechnicalIndicators
from modules.market_data.pattern_recognition import PatternRecognition
from modules.strategies.fibonacci_strategy import FibonacciStrategy
from modules.strategies.strategy_manager import StrategyManager
from modules.execution.trade_executor import TradeExecutor
from modules.risk_management.risk_manager import RiskManager
from modules.backtesting.backtest_engine import BacktestEngine

class TestSystemIntegration(unittest.TestCase):
    """
    Pruebas de integración del sistema completo.
    """
    
    def setUp(self):
        """
        Configuración inicial para las pruebas.
        """
        # Crear instancias de los módulos
        self.connector = DemoConnector()
        self.data_collector = DataCollector(self.connector)
        self.indicators = TechnicalIndicators()
        self.pattern_recognition = PatternRecognition()
        self.fibonacci_strategy = FibonacciStrategy()
        self.strategy_manager = StrategyManager()
        self.trade_executor = TradeExecutor(self.connector)
        self.risk_manager = RiskManager()
        self.backtest_engine = BacktestEngine()
        
        # Datos de prueba
        self.test_data = self._generate_test_data()
    
    def _generate_test_data(self) -> pd.DataFrame:
        """
        Genera datos de prueba para las pruebas.
        
        Returns:
            pd.DataFrame: Datos de prueba OHLCV
        """
        # Generar 100 velas de prueba
        dates = pd.date_range(start='2024-01-01', periods=100, freq='5T')
        
        # Generar precios simulados
        np.random.seed(42)  # Para reproducibilidad
        base_price = 1.0850
        
        data = []
        current_price = base_price
        
        for i, date in enumerate(dates):
            # Generar variación aleatoria
            change = np.random.normal(0, 0.001)
            current_price *= (1 + change)
            
            # Generar OHLC
            open_price = current_price
            high_price = open_price * (1 + abs(np.random.normal(0, 0.0005)))
            low_price = open_price * (1 - abs(np.random.normal(0, 0.0005)))
            close_price = open_price + np.random.normal(0, 0.0003)
            volume = np.random.randint(100, 1000)
            
            data.append({
                'timestamp': int(date.timestamp()),
                'open': round(open_price, 5),
                'high': round(max(open_price, high_price, close_price), 5),
                'low': round(min(open_price, low_price, close_price), 5),
                'close': round(close_price, 5),
                'volume': volume
            })
            
            current_price = close_price
        
        df = pd.DataFrame(data)
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
        df.set_index('datetime', inplace=True)
        
        return df
    
    def test_connector_integration(self):
        """
        Prueba la integración del conector.
        """
        # Probar conexión
        self.assertTrue(self.connector.connect())
        self.assertTrue(self.connector.is_connected)
        
        # Probar obtención de balance
        balance = self.connector.get_balance()
        self.assertIsInstance(balance, float)
        self.assertGreater(balance, 0)
        
        # Probar obtención de activos
        assets = self.connector.get_assets()
        self.assertIsInstance(assets, list)
        self.assertGreater(len(assets), 0)
        
        # Probar obtención de velas
        candles = self.connector.get_candles("EURUSD", 60, 10)
        self.assertIsInstance(candles, list)
        self.assertGreater(len(candles), 0)
        
        # Probar desconexión
        self.assertTrue(self.connector.disconnect())
        self.assertFalse(self.connector.is_connected)
    
    def test_data_collector_integration(self):
        """
        Prueba la integración del recolector de datos.
        """
        # Conectar primero
        self.connector.connect()
        
        # Probar obtención de datos históricos
        data = self.data_collector.get_historical_data("EURUSD", 60, 20)
        self.assertIsInstance(data, pd.DataFrame)
        self.assertFalse(data.empty)
        
        # Verificar columnas
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        for col in required_columns:
            self.assertIn(col, data.columns)
        
        # Probar validación de datos
        self.assertTrue(self.data_collector.validate_data(data))
        
        # Probar datos en tiempo real
        realtime_data = self.data_collector.get_realtime_data("EURUSD")
        self.assertIsInstance(realtime_data, dict)
        self.assertIn('close', realtime_data)
    
    def test_indicators_integration(self):
        """
        Prueba la integración de indicadores técnicos.
        """
        # Calcular todos los indicadores
        data_with_indicators = self.indicators.calculate_all_indicators(self.test_data)
        
        # Verificar que se agregaron los indicadores
        expected_indicators = ['sma_20', 'ema_12', 'rsi', 'macd', 'bb_upper']
        for indicator in expected_indicators:
            self.assertIn(indicator, data_with_indicators.columns)
        
        # Verificar que no hay valores infinitos
        self.assertFalse(np.isinf(data_with_indicators.select_dtypes(include=[np.number])).any().any())
    
    def test_pattern_recognition_integration(self):
        """
        Prueba la integración del reconocimiento de patrones.
        """
        # Analizar patrones
        data_with_patterns = self.pattern_recognition.analyze_all_patterns(self.test_data)
        
        # Verificar que se agregaron los patrones
        expected_patterns = ['doji', 'hammer', 'engulfing', 'rejection_candles']
        for pattern in expected_patterns:
            self.assertIn(pattern, data_with_patterns.columns)
        
        # Verificar que los valores están en el rango esperado
        for pattern in expected_patterns:
            values = data_with_patterns[pattern].dropna()
            if len(values) > 0:
                self.assertTrue(all(v in [-100, -1, 0, 1, 100] for v in values))
    
    def test_strategy_integration(self):
        """
        Prueba la integración de estrategias.
        """
        # Activar estrategia de Fibonacci
        self.assertTrue(self.strategy_manager.activate_strategy('fibonacci'))
        
        # Analizar mercado
        results = self.strategy_manager.analyze_market(self.test_data, "EURUSD")
        
        # Verificar estructura de resultados
        self.assertIn('strategies', results)
        self.assertIn('signals', results)
        self.assertIn('summary', results)
        
        # Verificar que la estrategia de Fibonacci está presente
        self.assertIn('fibonacci', results['strategies'])
    
    def test_risk_management_integration(self):
        """
        Prueba la integración de gestión de riesgo.
        """
        # Crear señal de prueba
        test_signal = {
            'direction': 'call',
            'entry_price': 1.0850,
            'confidence': 0.7,
            'strategy': 'test'
        }
        
        # Evaluar riesgo
        risk_evaluation = self.risk_manager.evaluate_signal(
            test_signal, 1000.0, []
        )
        
        # Verificar estructura de respuesta
        self.assertIn('approved', risk_evaluation)
        self.assertIn('risk_level', risk_evaluation)
        self.assertIn('recommended_size', risk_evaluation)
        
        # Verificar que la señal fue aprobada (sin restricciones)
        self.assertTrue(risk_evaluation['approved'])
    
    def test_trade_execution_integration(self):
        """
        Prueba la integración de ejecución de operaciones.
        """
        # Conectar
        self.connector.connect()
        
        # Crear señal de prueba
        test_signal = {
            'direction': 'call',
            'entry_price': 1.0850,
            'confidence': 0.8,
            'strategy': 'test',
            'asset': 'EURUSD'
        }
        
        # Ejecutar señal
        execution_result = self.trade_executor.execute_signal(test_signal, amount=10.0)
        
        # Verificar resultado
        self.assertIn('success', execution_result)
        
        if execution_result['success']:
            self.assertIn('order_id', execution_result)
            self.assertIsNotNone(execution_result['order_id'])
            
            # Verificar que la orden está en las órdenes activas
            active_orders = self.trade_executor.get_active_orders()
            self.assertGreater(len(active_orders), 0)
    
    def test_backtesting_integration(self):
        """
        Prueba la integración del backtesting.
        """
        # Ejecutar backtesting
        results = self.backtest_engine.run_backtest(
            self.test_data, 
            self.fibonacci_strategy, 
            "EURUSD"
        )
        
        # Verificar que no hay errores
        self.assertNotIn('error', results)
        
        # Verificar métricas básicas
        expected_metrics = [
            'total_trades', 'winning_trades', 'losing_trades',
            'win_rate', 'total_return', 'max_drawdown'
        ]
        
        for metric in expected_metrics:
            self.assertIn(metric, results)
        
        # Verificar que las métricas son números válidos
        self.assertIsInstance(results['total_trades'], int)
        self.assertIsInstance(results['win_rate'], (int, float))
        self.assertIsInstance(results['total_return'], (int, float))
    
    def test_full_system_workflow(self):
        """
        Prueba el flujo completo del sistema.
        """
        # 1. Conectar
        self.assertTrue(self.connector.connect())
        
        # 2. Obtener datos
        data = self.data_collector.get_historical_data("EURUSD", 60, 50)
        self.assertIsNotNone(data)
        
        # 3. Activar estrategia
        self.assertTrue(self.strategy_manager.activate_strategy('fibonacci'))
        
        # 4. Analizar mercado
        analysis = self.strategy_manager.analyze_market(data, "EURUSD")
        self.assertIn('strategies', analysis)
        
        # 5. Si hay señales, evaluar riesgo
        if analysis['signals']:
            signal = analysis['signals'][0]
            risk_eval = self.risk_manager.evaluate_signal(signal, 1000.0, [])
            self.assertIn('approved', risk_eval)
            
            # 6. Si está aprobada, ejecutar
            if risk_eval['approved']:
                execution = self.trade_executor.execute_signal(
                    signal, 
                    amount=risk_eval.get('recommended_size', 10.0)
                )
                self.assertIn('success', execution)
        
        # 7. Obtener estadísticas
        stats = self.trade_executor.get_statistics()
        self.assertIn('total_orders', stats)
        
        # 8. Desconectar
        self.assertTrue(self.connector.disconnect())
    
    def test_error_handling(self):
        """
        Prueba el manejo de errores del sistema.
        """
        # Probar con datos inválidos
        invalid_data = pd.DataFrame()
        
        # El sistema debe manejar datos vacíos sin fallar
        try:
            results = self.strategy_manager.analyze_market(invalid_data, "EURUSD")
            # Debe retornar algo, aunque sea vacío o con error
            self.assertIsInstance(results, dict)
        except Exception as e:
            self.fail(f"El sistema no manejó correctamente datos inválidos: {str(e)}")
        
        # Probar señal inválida
        invalid_signal = {'invalid': 'signal'}
        
        try:
            execution = self.trade_executor.execute_signal(invalid_signal)
            self.assertFalse(execution['success'])
            self.assertIn('error', execution)
        except Exception as e:
            self.fail(f"El sistema no manejó correctamente señal inválida: {str(e)}")

def run_integration_tests():
    """
    Ejecuta todas las pruebas de integración.
    """
    # Configurar logging para las pruebas
    import logging
    logging.basicConfig(level=logging.WARNING)  # Reducir ruido en las pruebas
    
    # Crear suite de pruebas
    suite = unittest.TestLoader().loadTestsFromTestCase(TestSystemIntegration)
    
    # Ejecutar pruebas
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_integration_tests()
    exit(0 if success else 1)

