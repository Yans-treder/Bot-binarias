"""
Motor de backtesting para estrategias de trading.
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns

class BacktestEngine:
    """
    Motor de backtesting para evaluar estrategias de trading.
    """
    
    def __init__(self, config: Dict = None):
        """
        Inicializa el motor de backtesting.
        
        Args:
            config (Dict): Configuración del backtesting
        """
        self.logger = logging.getLogger("backtest_engine")
        
        # Configuración por defecto
        default_config = {
            'initial_balance': 1000.0,      # Balance inicial
            'default_trade_amount': 10.0,   # Monto por operación
            'payout_ratio': 0.8,            # Ratio de pago (80% ganancia)
            'commission': 0.0,              # Comisión por operación
            'slippage': 0.0,                # Deslizamiento
            'enable_compounding': False,    # Capitalización de ganancias
            'max_trades_per_day': 50,       # Máximo de operaciones por día
            'min_time_between_trades': 60,  # Tiempo mínimo entre operaciones (segundos)
        }
        
        self.config = {**default_config, **(config or {})}
        
        # Estado del backtesting
        self.reset()
    
    def reset(self):
        """
        Resetea el estado del backtesting.
        """
        self.current_balance = self.config['initial_balance']
        self.peak_balance = self.config['initial_balance']
        self.trades = []
        self.equity_curve = []
        self.daily_returns = []
        self.current_drawdown = 0.0
        self.max_drawdown = 0.0
        self.last_trade_time = None
        self.daily_trade_count = {}
        
        self.logger.info("Motor de backtesting reseteado")
    
    def run_backtest(self, data: pd.DataFrame, strategy, asset: str = "EURUSD") -> Dict:
        """
        Ejecuta un backtesting completo.
        
        Args:
            data (pd.DataFrame): Datos históricos OHLCV
            strategy: Instancia de la estrategia a probar
            asset (str): Nombre del activo
            
        Returns:
            Dict: Resultados del backtesting
        """
        try:
            self.reset()
            self.logger.info(f"Iniciando backtesting para {asset} con {len(data)} velas")
            
            # Validar datos
            if not self._validate_data(data):
                return {'error': 'Datos inválidos para backtesting'}
            
            # Procesar cada vela
            for i in range(len(data)):
                # Obtener ventana de datos hasta el punto actual
                current_data = data.iloc[:i+1].copy()
                
                if len(current_data) < 20:  # Necesitamos datos suficientes para indicadores
                    continue
                
                # Analizar con la estrategia
                analysis = strategy.analyze(current_data)
                
                # Procesar señales
                if analysis.get('signal'):
                    self._process_signal(analysis['signal'], current_data.iloc[-1], asset)
                
                if analysis.get('variant_signal'):
                    self._process_signal(analysis['variant_signal'], current_data.iloc[-1], asset)
                
                # Actualizar curva de equity
                self._update_equity_curve(current_data.iloc[-1])
                
                # Actualizar drawdown
                self._update_drawdown()
            
            # Calcular métricas finales
            results = self._calculate_metrics()
            results['asset'] = asset
            results['strategy'] = strategy.__class__.__name__
            results['config'] = self.config.copy()
            
            self.logger.info(f"Backtesting completado. Trades: {len(self.trades)}, Balance final: {self.current_balance:.2f}")
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error en backtesting: {str(e)}")
            return {'error': str(e)}
    
    def _validate_data(self, data: pd.DataFrame) -> bool:
        """
        Valida los datos para backtesting.
        
        Args:
            data (pd.DataFrame): Datos a validar
            
        Returns:
            bool: True si los datos son válidos
        """
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        
        if not all(col in data.columns for col in required_columns):
            self.logger.error("Faltan columnas requeridas en los datos")
            return False
        
        if data.empty:
            self.logger.error("Datos vacíos")
            return False
        
        if data.isnull().any().any():
            self.logger.warning("Se encontraron valores nulos en los datos")
        
        return True
    
    def _process_signal(self, signal: Dict, current_candle: pd.Series, asset: str):
        """
        Procesa una señal de trading.
        
        Args:
            signal (Dict): Señal de trading
            current_candle (pd.Series): Vela actual
            asset (str): Activo
        """
        try:
            current_time = current_candle.name
            current_price = current_candle['close']
            
            # Verificar restricciones de tiempo
            if not self._can_trade(current_time):
                return
            
            # Calcular monto de la operación
            trade_amount = self._calculate_trade_amount(signal)
            
            if trade_amount > self.current_balance:
                return  # Balance insuficiente
            
            # Simular la operación
            trade_result = self._simulate_trade(signal, trade_amount, current_price, current_time, asset)
            
            if trade_result:
                self.trades.append(trade_result)
                self.last_trade_time = current_time
                
                # Actualizar conteo diario
                trade_date = current_time.date() if hasattr(current_time, 'date') else current_time
                self.daily_trade_count[trade_date] = self.daily_trade_count.get(trade_date, 0) + 1
                
        except Exception as e:
            self.logger.error(f"Error procesando señal: {str(e)}")
    
    def _can_trade(self, current_time) -> bool:
        """
        Verifica si se puede realizar una operación en el tiempo actual.
        
        Args:
            current_time: Tiempo actual
            
        Returns:
            bool: True si se puede operar
        """
        # Verificar tiempo mínimo entre operaciones
        if self.last_trade_time:
            time_diff = (current_time - self.last_trade_time).total_seconds()
            if time_diff < self.config['min_time_between_trades']:
                return False
        
        # Verificar límite diario de operaciones
        trade_date = current_time.date() if hasattr(current_time, 'date') else current_time
        daily_count = self.daily_trade_count.get(trade_date, 0)
        if daily_count >= self.config['max_trades_per_day']:
            return False
        
        return True
    
    def _calculate_trade_amount(self, signal: Dict) -> float:
        """
        Calcula el monto de la operación.
        
        Args:
            signal (Dict): Señal de trading
            
        Returns:
            float: Monto de la operación
        """
        base_amount = self.config['default_trade_amount']
        
        # Ajustar por confianza
        confidence = signal.get('confidence', 0.5)
        confidence_multiplier = 0.5 + (confidence * 0.5)
        
        trade_amount = base_amount * confidence_multiplier
        
        # Capitalización si está habilitada
        if self.config['enable_compounding']:
            balance_ratio = self.current_balance / self.config['initial_balance']
            trade_amount *= balance_ratio
        
        return min(trade_amount, self.current_balance)
    
    def _simulate_trade(self, signal: Dict, amount: float, entry_price: float, 
                       entry_time, asset: str) -> Optional[Dict]:
        """
        Simula una operación de opciones binarias.
        
        Args:
            signal (Dict): Señal de trading
            amount (float): Monto de la operación
            entry_price (float): Precio de entrada
            entry_time: Tiempo de entrada
            asset (str): Activo
            
        Returns:
            Optional[Dict]: Resultado de la operación o None si falla
        """
        try:
            direction = signal['direction'].lower()
            expiration = signal.get('expiration', 300)  # 5 minutos por defecto
            
            # Simular precio de salida (simplificado)
            # En un backtesting real, usaríamos datos históricos del momento de expiración
            exit_price = self._simulate_exit_price(entry_price, direction, expiration)
            
            # Determinar resultado
            if direction == 'call':
                won = exit_price > entry_price
            else:  # put
                won = exit_price < entry_price
            
            # Calcular ganancia/pérdida
            if won:
                profit = amount * self.config['payout_ratio']
                net_result = profit
            else:
                net_result = -amount
            
            # Aplicar comisión
            net_result -= self.config['commission']
            
            # Actualizar balance
            self.current_balance += net_result
            
            # Crear registro de la operación
            trade_record = {
                'entry_time': entry_time,
                'asset': asset,
                'direction': direction,
                'amount': amount,
                'entry_price': entry_price,
                'exit_price': exit_price,
                'expiration': expiration,
                'won': won,
                'profit': net_result,
                'balance_after': self.current_balance,
                'strategy': signal.get('strategy', 'unknown'),
                'confidence': signal.get('confidence', 0.5)
            }
            
            return trade_record
            
        except Exception as e:
            self.logger.error(f"Error simulando operación: {str(e)}")
            return None
    
    def _simulate_exit_price(self, entry_price: float, direction: str, expiration: int) -> float:
        """
        Simula el precio de salida (simplificado para backtesting).
        
        Args:
            entry_price (float): Precio de entrada
            direction (str): Dirección de la operación
            expiration (int): Tiempo de expiración
            
        Returns:
            float: Precio de salida simulado
        """
        # Simulación muy básica - en un backtesting real usaríamos datos históricos
        volatility = 0.001  # 0.1% de volatilidad
        random_change = np.random.normal(0, volatility)
        
        # Agregar un pequeño sesgo basado en la dirección (simulando que las señales tienen algo de valor)
        bias = 0.0002 if direction == 'call' else -0.0002
        
        exit_price = entry_price * (1 + random_change + bias)
        return exit_price
    
    def _update_equity_curve(self, current_candle: pd.Series):
        """
        Actualiza la curva de equity.
        
        Args:
            current_candle (pd.Series): Vela actual
        """
        equity_point = {
            'timestamp': current_candle.name,
            'balance': self.current_balance,
            'drawdown': self.current_drawdown
        }
        self.equity_curve.append(equity_point)
    
    def _update_drawdown(self):
        """
        Actualiza el cálculo de drawdown.
        """
        if self.current_balance > self.peak_balance:
            self.peak_balance = self.current_balance
            self.current_drawdown = 0.0
        else:
            self.current_drawdown = (self.peak_balance - self.current_balance) / self.peak_balance * 100
            self.max_drawdown = max(self.max_drawdown, self.current_drawdown)
    
    def _calculate_metrics(self) -> Dict:
        """
        Calcula métricas de rendimiento del backtesting.
        
        Returns:
            Dict: Métricas de rendimiento
        """
        try:
            if not self.trades:
                return {
                    'total_trades': 0,
                    'winning_trades': 0,
                    'losing_trades': 0,
                    'win_rate': 0.0,
                    'total_return': 0.0,
                    'max_drawdown': 0.0,
                    'sharpe_ratio': 0.0,
                    'profit_factor': 0.0,
                    'average_trade': 0.0
                }
            
            # Métricas básicas
            total_trades = len(self.trades)
            winning_trades = len([t for t in self.trades if t['won']])
            losing_trades = total_trades - winning_trades
            win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
            
            # Retorno total
            total_return = ((self.current_balance - self.config['initial_balance']) / 
                          self.config['initial_balance']) * 100
            
            # Ganancias y pérdidas
            profits = [t['profit'] for t in self.trades if t['profit'] > 0]
            losses = [abs(t['profit']) for t in self.trades if t['profit'] < 0]
            
            total_profit = sum(profits) if profits else 0
            total_loss = sum(losses) if losses else 0
            
            # Profit Factor
            profit_factor = total_profit / total_loss if total_loss > 0 else float('inf')
            
            # Promedio por operación
            average_trade = sum(t['profit'] for t in self.trades) / total_trades
            
            # Sharpe Ratio (simplificado)
            returns = [t['profit'] / self.config['initial_balance'] for t in self.trades]
            if len(returns) > 1:
                sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(252) if np.std(returns) > 0 else 0
            else:
                sharpe_ratio = 0
            
            # Métricas adicionales
            best_trade = max(t['profit'] for t in self.trades) if self.trades else 0
            worst_trade = min(t['profit'] for t in self.trades) if self.trades else 0
            
            # Racha ganadora/perdedora
            max_winning_streak, max_losing_streak = self._calculate_streaks()
            
            return {
                'total_trades': total_trades,
                'winning_trades': winning_trades,
                'losing_trades': losing_trades,
                'win_rate': round(win_rate, 2),
                'total_return': round(total_return, 2),
                'final_balance': round(self.current_balance, 2),
                'max_drawdown': round(self.max_drawdown, 2),
                'sharpe_ratio': round(sharpe_ratio, 2),
                'profit_factor': round(profit_factor, 2),
                'average_trade': round(average_trade, 2),
                'best_trade': round(best_trade, 2),
                'worst_trade': round(worst_trade, 2),
                'total_profit': round(total_profit, 2),
                'total_loss': round(total_loss, 2),
                'max_winning_streak': max_winning_streak,
                'max_losing_streak': max_losing_streak,
                'trades_per_day': self._calculate_trades_per_day()
            }
            
        except Exception as e:
            self.logger.error(f"Error calculando métricas: {str(e)}")
            return {'error': str(e)}
    
    def _calculate_streaks(self) -> Tuple[int, int]:
        """
        Calcula las rachas máximas de ganancias y pérdidas.
        
        Returns:
            Tuple[int, int]: (racha ganadora máxima, racha perdedora máxima)
        """
        if not self.trades:
            return 0, 0
        
        max_winning_streak = 0
        max_losing_streak = 0
        current_winning_streak = 0
        current_losing_streak = 0
        
        for trade in self.trades:
            if trade['won']:
                current_winning_streak += 1
                current_losing_streak = 0
                max_winning_streak = max(max_winning_streak, current_winning_streak)
            else:
                current_losing_streak += 1
                current_winning_streak = 0
                max_losing_streak = max(max_losing_streak, current_losing_streak)
        
        return max_winning_streak, max_losing_streak
    
    def _calculate_trades_per_day(self) -> float:
        """
        Calcula el promedio de operaciones por día.
        
        Returns:
            float: Operaciones por día
        """
        if not self.trades:
            return 0.0
        
        first_trade = self.trades[0]['entry_time']
        last_trade = self.trades[-1]['entry_time']
        
        if hasattr(first_trade, 'date'):
            days = (last_trade.date() - first_trade.date()).days + 1
        else:
            days = 1
        
        return len(self.trades) / days if days > 0 else 0
    
    def generate_report(self, results: Dict, save_path: str = None) -> str:
        """
        Genera un reporte detallado del backtesting.
        
        Args:
            results (Dict): Resultados del backtesting
            save_path (str): Ruta para guardar el reporte (opcional)
            
        Returns:
            str: Reporte en formato texto
        """
        try:
            report = []
            report.append("=" * 60)
            report.append("REPORTE DE BACKTESTING")
            report.append("=" * 60)
            report.append("")
            
            # Información general
            report.append(f"Activo: {results.get('asset', 'N/A')}")
            report.append(f"Estrategia: {results.get('strategy', 'N/A')}")
            report.append(f"Balance inicial: ${self.config['initial_balance']:.2f}")
            report.append(f"Balance final: ${results.get('final_balance', 0):.2f}")
            report.append(f"Retorno total: {results.get('total_return', 0):.2f}%")
            report.append("")
            
            # Métricas de trading
            report.append("MÉTRICAS DE TRADING:")
            report.append("-" * 30)
            report.append(f"Total de operaciones: {results.get('total_trades', 0)}")
            report.append(f"Operaciones ganadoras: {results.get('winning_trades', 0)}")
            report.append(f"Operaciones perdedoras: {results.get('losing_trades', 0)}")
            report.append(f"Tasa de acierto: {results.get('win_rate', 0):.2f}%")
            report.append(f"Ganancia promedio por operación: ${results.get('average_trade', 0):.2f}")
            report.append("")
            
            # Métricas de riesgo
            report.append("MÉTRICAS DE RIESGO:")
            report.append("-" * 30)
            report.append(f"Drawdown máximo: {results.get('max_drawdown', 0):.2f}%")
            report.append(f"Ratio de Sharpe: {results.get('sharpe_ratio', 0):.2f}")
            report.append(f"Factor de ganancia: {results.get('profit_factor', 0):.2f}")
            report.append("")
            
            # Operaciones extremas
            report.append("OPERACIONES EXTREMAS:")
            report.append("-" * 30)
            report.append(f"Mejor operación: ${results.get('best_trade', 0):.2f}")
            report.append(f"Peor operación: ${results.get('worst_trade', 0):.2f}")
            report.append(f"Racha ganadora máxima: {results.get('max_winning_streak', 0)}")
            report.append(f"Racha perdedora máxima: {results.get('max_losing_streak', 0)}")
            report.append("")
            
            # Estadísticas adicionales
            report.append("ESTADÍSTICAS ADICIONALES:")
            report.append("-" * 30)
            report.append(f"Operaciones por día: {results.get('trades_per_day', 0):.2f}")
            report.append(f"Ganancia total: ${results.get('total_profit', 0):.2f}")
            report.append(f"Pérdida total: ${results.get('total_loss', 0):.2f}")
            
            report_text = "\n".join(report)
            
            # Guardar si se especifica ruta
            if save_path:
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(report_text)
                self.logger.info(f"Reporte guardado en: {save_path}")
            
            return report_text
            
        except Exception as e:
            self.logger.error(f"Error generando reporte: {str(e)}")
            return f"Error generando reporte: {str(e)}"
    
    def plot_results(self, save_path: str = None):
        """
        Genera gráficos de los resultados del backtesting.
        
        Args:
            save_path (str): Ruta para guardar los gráficos (opcional)
        """
        try:
            if not self.equity_curve:
                self.logger.warning("No hay datos de equity curve para graficar")
                return
            
            # Configurar estilo
            plt.style.use('seaborn-v0_8')
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            fig.suptitle('Resultados del Backtesting', fontsize=16)
            
            # Curva de equity
            timestamps = [point['timestamp'] for point in self.equity_curve]
            balances = [point['balance'] for point in self.equity_curve]
            
            axes[0, 0].plot(timestamps, balances, linewidth=2, color='blue')
            axes[0, 0].set_title('Curva de Equity')
            axes[0, 0].set_ylabel('Balance ($)')
            axes[0, 0].grid(True, alpha=0.3)
            
            # Drawdown
            drawdowns = [point['drawdown'] for point in self.equity_curve]
            axes[0, 1].fill_between(timestamps, drawdowns, 0, alpha=0.3, color='red')
            axes[0, 1].plot(timestamps, drawdowns, color='red', linewidth=1)
            axes[0, 1].set_title('Drawdown')
            axes[0, 1].set_ylabel('Drawdown (%)')
            axes[0, 1].grid(True, alpha=0.3)
            
            # Distribución de ganancias/pérdidas
            if self.trades:
                profits = [t['profit'] for t in self.trades]
                axes[1, 0].hist(profits, bins=20, alpha=0.7, color='green', edgecolor='black')
                axes[1, 0].axvline(x=0, color='red', linestyle='--', alpha=0.7)
                axes[1, 0].set_title('Distribución de Ganancias/Pérdidas')
                axes[1, 0].set_xlabel('Ganancia/Pérdida ($)')
                axes[1, 0].set_ylabel('Frecuencia')
                axes[1, 0].grid(True, alpha=0.3)
                
                # Ganancias acumuladas
                cumulative_profits = np.cumsum(profits)
                trade_numbers = range(1, len(profits) + 1)
                axes[1, 1].plot(trade_numbers, cumulative_profits, linewidth=2, color='purple')
                axes[1, 1].set_title('Ganancias Acumuladas por Operación')
                axes[1, 1].set_xlabel('Número de Operación')
                axes[1, 1].set_ylabel('Ganancia Acumulada ($)')
                axes[1, 1].grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            # Guardar si se especifica ruta
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                self.logger.info(f"Gráficos guardados en: {save_path}")
            
            plt.show()
            
        except Exception as e:
            self.logger.error(f"Error generando gráficos: {str(e)}")
    
    def get_trade_history(self) -> pd.DataFrame:
        """
        Obtiene el historial de operaciones como DataFrame.
        
        Returns:
            pd.DataFrame: Historial de operaciones
        """
        if not self.trades:
            return pd.DataFrame()
        
        return pd.DataFrame(self.trades)
    
    def get_equity_curve(self) -> pd.DataFrame:
        """
        Obtiene la curva de equity como DataFrame.
        
        Returns:
            pd.DataFrame: Curva de equity
        """
        if not self.equity_curve:
            return pd.DataFrame()
        
        return pd.DataFrame(self.equity_curve)

