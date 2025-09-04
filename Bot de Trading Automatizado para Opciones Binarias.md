# Bot de Trading Automatizado para Opciones Binarias

Un sistema completo de trading automatizado diseñado específicamente para opciones binarias, con análisis técnico avanzado, gestión de riesgo integrada e interfaz web intuitiva.

## 🚀 Características Principales

### Conectividad Multi-Plataforma
- **IQ Option**: Integración completa con API no oficial
- **Modo Demo**: Simulador integrado para pruebas seguras
- **Arquitectura Extensible**: Fácil adición de nuevas plataformas

### Análisis Técnico Avanzado
- **Indicadores Técnicos**: SMA, EMA, RSI, MACD, Bollinger Bands, Fibonacci
- **Reconocimiento de Patrones**: Detección automática de patrones de velas japonesas
- **Estrategias Modulares**: Sistema de estrategias intercambiables y configurables

### Gestión de Riesgo Inteligente
- **Stop Loss Diario**: Límites automáticos de pérdidas
- **Take Profit**: Objetivos de ganancia configurables
- **Martingala/Anti-Martingala**: Sistemas de gestión de capital opcionales
- **Parada de Emergencia**: Control total del sistema en tiempo real

### Interfaz Web Profesional
- **Dashboard en Tiempo Real**: Monitoreo completo del sistema
- **Análisis Visual**: Gráficos y métricas de rendimiento
- **Control Remoto**: Gestión completa desde cualquier dispositivo
- **Backtesting Integrado**: Pruebas históricas con métricas detalladas

## 📋 Requisitos del Sistema

### Software Requerido
- Python 3.11 o superior
- Node.js 20.x (para desarrollo frontend)
- Sistema operativo: Linux/Windows/macOS

### Dependencias Python
```
flask>=3.1.1
flask-cors>=6.0.0
pandas>=2.3.2
numpy>=2.3.2
TA-Lib>=0.6.6
matplotlib>=3.10.6
seaborn>=0.13.2
requests>=2.31.0
websocket-client>=1.6.0
```

## 🛠️ Instalación

### Instalación Rápida

1. **Clonar el repositorio**
```bash
git clone <repository-url>
cd binary_options_bot
```

2. **Configurar entorno virtual**
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# o
venv\\Scripts\\activate  # Windows
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Configurar la interfaz web**
```bash
cd web_interface
source venv/bin/activate
pip install -r requirements.txt
```

### Configuración Inicial

1. **Configurar credenciales** (archivo `config.json`):
```json
{
    "iq_option": {
        "email": "tu_email@ejemplo.com",
        "password": "tu_password",
        "demo": true
    },
    "risk_management": {
        "daily_loss_limit": 100.0,
        "daily_profit_target": 200.0,
        "max_simultaneous_trades": 3
    }
}
```

2. **Inicializar base de datos**
```bash
python -c "from modules.database.db_manager import DatabaseManager; DatabaseManager().initialize_database()"
```

## 🚀 Uso Rápido

### Iniciar el Sistema

1. **Ejecutar el bot principal**
```bash
python main.py
```

2. **Iniciar la interfaz web** (en otra terminal)
```bash
cd web_interface
source venv/bin/activate
python src/main.py
```

3. **Acceder a la interfaz**
Abrir navegador en: `http://localhost:5000`

### Operación Básica

1. **Verificar Conexión**: El dashboard mostrará el estado de conexión
2. **Activar Estrategias**: Seleccionar y activar las estrategias deseadas
3. **Configurar Riesgo**: Ajustar límites de pérdida y ganancia
4. **Iniciar Trading**: El sistema comenzará a analizar y operar automáticamente

## 📊 Estrategias Implementadas

### Estrategia Fibonacci
Basada en retrocesos de Fibonacci del 61.8% con confirmación de múltiples indicadores:

- **Señales de Entrada**: Retroceso al nivel 61.8% con confirmación RSI
- **Filtros**: Tendencia principal, volatilidad, volumen
- **Gestión**: Stop loss dinámico y take profit automático

### Extensibilidad
El sistema permite agregar nuevas estrategias fácilmente:

```python
from modules.strategies.base_strategy import BaseStrategy

class MiEstrategia(BaseStrategy):
    def analyze(self, data, asset):
        # Implementar lógica de análisis
        return signals
```

## 🧪 Backtesting

### Ejecutar Backtesting

```python
from modules.backtesting.backtest_engine import BacktestEngine

engine = BacktestEngine()
results = engine.run_backtest(data, strategy, asset)
```

### Métricas Disponibles
- **Retorno Total**: Ganancia/pérdida porcentual
- **Tasa de Acierto**: Porcentaje de operaciones exitosas
- **Ratio de Sharpe**: Relación riesgo-rendimiento
- **Drawdown Máximo**: Mayor pérdida consecutiva
- **Factor de Ganancia**: Ratio ganancia/pérdida

## 🔧 API Reference

### Endpoints Principales

#### Estado del Sistema
```
GET /api/trading/status
```
Retorna el estado actual del bot, balance, órdenes activas y estadísticas.

#### Análisis de Mercado
```
POST /api/trading/analyze/{asset}
```
Ejecuta análisis técnico completo para el activo especificado.

#### Gestión de Estrategias
```
GET /api/trading/strategies
POST /api/trading/strategies/{name}/activate
POST /api/trading/strategies/{name}/deactivate
```

#### Backtesting
```
POST /api/trading/backtest
```
Ejecuta backtesting con parámetros configurables.

## 📁 Estructura del Proyecto

```
binary_options_bot/
├── main.py                     # Punto de entrada principal
├── config.json                 # Configuración del sistema
├── requirements.txt            # Dependencias Python
├── modules/                    # Módulos principales
│   ├── connectivity/           # Conectores a plataformas
│   ├── market_data/           # Análisis técnico y datos
│   ├── strategies/            # Estrategias de trading
│   ├── execution/             # Motor de ejecución
│   ├── risk_management/       # Gestión de riesgo
│   └── backtesting/           # Sistema de backtesting
├── web_interface/             # Interfaz web Flask
│   ├── src/                   # Código fuente web
│   ├── static/                # Archivos estáticos
│   └── requirements.txt       # Dependencias web
├── tests/                     # Pruebas unitarias
├── docs/                      # Documentación detallada
└── logs/                      # Archivos de log
```

## ⚠️ Consideraciones Importantes

### Riesgos del Trading
- **Pérdida de Capital**: El trading de opciones binarias conlleva riesgo de pérdida total
- **Volatilidad**: Los mercados pueden ser impredecibles
- **Regulación**: Verificar la legalidad en tu jurisdicción

### Recomendaciones de Uso
- **Comenzar en Demo**: Siempre probar primero en modo demostración
- **Gestión de Riesgo**: Nunca arriesgar más del 2-5% del capital por operación
- **Monitoreo Constante**: Supervisar el sistema regularmente
- **Backtesting Extensivo**: Probar estrategias con datos históricos

## 🤝 Contribución

### Cómo Contribuir
1. Fork del repositorio
2. Crear rama para nueva funcionalidad
3. Implementar cambios con tests
4. Enviar pull request

### Áreas de Mejora
- Nuevas estrategias de trading
- Conectores adicionales para plataformas
- Mejoras en la interfaz de usuario
- Optimizaciones de rendimiento

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para más detalles.

## 📞 Soporte

### Documentación
- **Manual Técnico**: `docs/technical_manual.md`
- **Guía de Usuario**: `docs/user_guide.md`
- **API Documentation**: `docs/api_reference.md`

### Contacto
- **Issues**: Reportar problemas en GitHub Issues
- **Discusiones**: GitHub Discussions para preguntas generales

## 🔄 Changelog

### v1.0.0 (Actual)
- ✅ Sistema completo de trading automatizado
- ✅ Interfaz web profesional
- ✅ Estrategia Fibonacci implementada
- ✅ Backtesting completo
- ✅ Gestión de riesgo avanzada
- ✅ Conectividad IQ Option

### Próximas Versiones
- 🔄 Más estrategias de trading
- 🔄 Conectores adicionales
- 🔄 Machine Learning integrado
- 🔄 Notificaciones móviles

---

**⚠️ Disclaimer**: Este software es para fines educativos y de investigación. El trading de opciones binarias conlleva riesgos significativos. Los desarrolladores no se hacen responsables de las pérdidas financieras que puedan resultar del uso de este software.

