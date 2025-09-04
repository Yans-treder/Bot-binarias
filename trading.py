"""
Rutas para el sistema de trading.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from flask import Blueprint, request, jsonify
import pandas as pd
import json
from datetime import datetime

from modules.connectivity.demo_connector import DemoConnector
from modules.market_data.data_collector import DataCollector
from modules.strategies.strategy_manager import StrategyManager
from modules.execution.trade_executor import TradeExecutor
from modules.risk_management.risk_manager import RiskManager
from modules.backtesting.backtest_engine import BacktestEngine

trading_bp = Blueprint('trading', __name__)

# Instancias globales (en producción, usar un patrón singleton o inyección de dependencias)
connector = DemoConnector()
data_collector = DataCollector(connector)
strategy_manager = StrategyManager()
trade_executor = TradeExecutor(connector)
risk_manager = RiskManager()
backtest_engine = BacktestEngine()

@trading_bp.route('/status', methods=['GET'])
def get_status():
    """
    Obtiene el estado general del sistema.
    """
    try:
        # Conectar si no está conectado
        if not connector.is_connected:
            connector.connect()
        
        balance = connector.get_balance()
        active_orders = trade_executor.get_active_orders()
        stats = trade_executor.get_statistics()
        daily_stats = risk_manager.get_daily_stats()
        
        return jsonify({
            'success': True,
            'status': {
                'connected': connector.is_connected,
                'balance': balance,
                'active_orders': len(active_orders),
                'total_trades': stats.get('total_orders', 0),
                'win_rate': stats.get('win_rate', 0),
                'daily_profit': daily_stats.get('total_profit', 0),
                'daily_loss': daily_stats.get('total_loss', 0),
                'daily_trades': daily_stats.get('trade_count', 0)
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/assets', methods=['GET'])
def get_assets():
    """
    Obtiene la lista de activos disponibles.
    """
    try:
        if not connector.is_connected:
            connector.connect()
        
        assets = connector.get_assets()
        return jsonify({
            'success': True,
            'assets': assets
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/market-data/<asset>', methods=['GET'])
def get_market_data(asset):
    """
    Obtiene datos de mercado para un activo.
    """
    try:
        timeframe = request.args.get('timeframe', 60, type=int)
        count = request.args.get('count', 50, type=int)
        
        if not connector.is_connected:
            connector.connect()
        
        data = data_collector.get_historical_data(asset, timeframe, count)
        
        # Convertir DataFrame a formato JSON
        data_json = []
        for index, row in data.iterrows():
            data_json.append({
                'timestamp': int(index.timestamp()),
                'open': float(row['open']),
                'high': float(row['high']),
                'low': float(row['low']),
                'close': float(row['close']),
                'volume': int(row['volume'])
            })
        
        return jsonify({
            'success': True,
            'data': data_json
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/strategies', methods=['GET'])
def get_strategies():
    """
    Obtiene información sobre las estrategias disponibles.
    """
    try:
        available = strategy_manager.get_available_strategies()
        active = strategy_manager.get_active_strategies()
        
        strategies_info = []
        for strategy_name in available:
            info = strategy_manager.get_strategy_info(strategy_name)
            if info:
                strategies_info.append(info)
        
        return jsonify({
            'success': True,
            'available_strategies': strategies_info,
            'active_strategies': active
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/strategies/<strategy_name>/activate', methods=['POST'])
def activate_strategy(strategy_name):
    """
    Activa una estrategia específica.
    """
    try:
        success = strategy_manager.activate_strategy(strategy_name)
        return jsonify({
            'success': success,
            'message': f'Estrategia {strategy_name} {"activada" if success else "no pudo ser activada"}'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/strategies/<strategy_name>/deactivate', methods=['POST'])
def deactivate_strategy(strategy_name):
    """
    Desactiva una estrategia específica.
    """
    try:
        success = strategy_manager.deactivate_strategy(strategy_name)
        return jsonify({
            'success': success,
            'message': f'Estrategia {strategy_name} {"desactivada" if success else "no pudo ser desactivada"}'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/analyze/<asset>', methods=['POST'])
def analyze_market(asset):
    """
    Analiza el mercado para un activo específico.
    """
    try:
        if not connector.is_connected:
            connector.connect()
        
        # Obtener parámetros
        timeframe = request.json.get('timeframe', 60)
        count = request.json.get('count', 50)
        
        # Obtener datos
        data = data_collector.get_historical_data(asset, timeframe, count)
        
        # Analizar con estrategias activas
        analysis = strategy_manager.analyze_market(data, asset)
        
        # Convertir timestamps a strings para JSON
        if 'timestamp' in analysis and analysis['timestamp']:
            analysis['timestamp'] = analysis['timestamp'].isoformat()
        
        for signal in analysis.get('signals', []):
            if 'timestamp' in signal and signal['timestamp']:
                signal['timestamp'] = signal['timestamp'].isoformat()
        
        return jsonify({
            'success': True,
            'analysis': analysis
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/execute-signal', methods=['POST'])
def execute_signal():
    """
    Ejecuta una señal de trading.
    """
    try:
        signal_data = request.json
        amount = signal_data.get('amount', 10.0)
        
        if not connector.is_connected:
            connector.connect()
        
        # Evaluar riesgo
        current_balance = connector.get_balance()
        active_orders = trade_executor.get_active_orders()
        
        risk_evaluation = risk_manager.evaluate_signal(
            signal_data, current_balance, active_orders
        )
        
        if not risk_evaluation['approved']:
            return jsonify({
                'success': False,
                'error': 'Señal rechazada por gestión de riesgo',
                'risk_evaluation': risk_evaluation
            }), 400
        
        # Ejecutar señal
        execution_result = trade_executor.execute_signal(
            signal_data, 
            amount=risk_evaluation.get('recommended_size', amount)
        )
        
        return jsonify({
            'success': execution_result['success'],
            'execution_result': execution_result,
            'risk_evaluation': risk_evaluation
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/orders', methods=['GET'])
def get_orders():
    """
    Obtiene las órdenes activas y el historial.
    """
    try:
        active_orders = trade_executor.get_active_orders()
        order_history = trade_executor.get_order_history(limit=50)
        
        # Convertir timestamps a strings
        for order in active_orders + order_history:
            if 'timestamp' in order and order['timestamp']:
                order['timestamp'] = order['timestamp'].isoformat()
            if 'completed_at' in order and order['completed_at']:
                order['completed_at'] = order['completed_at'].isoformat()
        
        return jsonify({
            'success': True,
            'active_orders': active_orders,
            'order_history': order_history
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/orders/<order_id>/cancel', methods=['POST'])
def cancel_order(order_id):
    """
    Cancela una orden específica.
    """
    try:
        success = trade_executor.cancel_order(order_id)
        return jsonify({
            'success': success,
            'message': f'Orden {"cancelada" if success else "no pudo ser cancelada"}'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """
    Obtiene estadísticas de trading.
    """
    try:
        stats = trade_executor.get_statistics()
        daily_stats = risk_manager.get_daily_stats()
        
        return jsonify({
            'success': True,
            'trading_stats': stats,
            'daily_stats': daily_stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/backtest', methods=['POST'])
def run_backtest():
    """
    Ejecuta un backtesting.
    """
    try:
        backtest_config = request.json
        asset = backtest_config.get('asset', 'EURUSD')
        strategy_name = backtest_config.get('strategy', 'fibonacci')
        timeframe = backtest_config.get('timeframe', 60)
        count = backtest_config.get('count', 1000)
        
        if not connector.is_connected:
            connector.connect()
        
        # Obtener datos históricos
        data = data_collector.get_historical_data(asset, timeframe, count)
        
        # Obtener estrategia
        if strategy_name not in strategy_manager.strategies:
            return jsonify({
                'success': False,
                'error': f'Estrategia {strategy_name} no encontrada'
            }), 400
        
        strategy = strategy_manager.strategies[strategy_name]
        
        # Configurar motor de backtesting
        if 'backtest_config' in backtest_config:
            backtest_engine.config.update(backtest_config['backtest_config'])
        
        # Ejecutar backtesting
        results = backtest_engine.run_backtest(data, strategy, asset)
        
        return jsonify({
            'success': True,
            'results': results
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/risk-config', methods=['GET'])
def get_risk_config():
    """
    Obtiene la configuración de gestión de riesgo.
    """
    try:
        return jsonify({
            'success': True,
            'config': risk_manager.config
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/risk-config', methods=['POST'])
def update_risk_config():
    """
    Actualiza la configuración de gestión de riesgo.
    """
    try:
        new_config = request.json
        risk_manager.config.update(new_config)
        
        return jsonify({
            'success': True,
            'message': 'Configuración de riesgo actualizada',
            'config': risk_manager.config
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@trading_bp.route('/emergency-stop', methods=['POST'])
def emergency_stop():
    """
    Activa/desactiva la parada de emergencia.
    """
    try:
        enabled = request.json.get('enabled', True)
        risk_manager.set_emergency_stop(enabled)
        
        return jsonify({
            'success': True,
            'message': f'Parada de emergencia {"activada" if enabled else "desactivada"}',
            'emergency_stop': enabled
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

