# Guía de Instalación - Bot de Trading Automatizado

**Versión**: 1.0.0  
**Fecha**: Septiembre 2025  
**Autor**: Manus AI  

## Tabla de Contenidos

1. [Requisitos del Sistema](#requisitos-del-sistema)
2. [Instalación en Windows](#instalación-en-windows)
3. [Instalación en macOS](#instalación-en-macos)
4. [Instalación en Linux](#instalación-en-linux)
5. [Configuración Inicial](#configuración-inicial)
6. [Verificación de la Instalación](#verificación-de-la-instalación)
7. [Solución de Problemas](#solución-de-problemas)
8. [Actualización del Sistema](#actualización-del-sistema)

## Requisitos del Sistema

### Requisitos Mínimos

**Hardware:**
- Procesador: Intel Core i3 o AMD equivalente
- RAM: 4GB
- Espacio en disco: 2GB libres
- Conexión a internet: Banda ancha estable

**Software:**
- Sistema operativo: Windows 10, macOS 10.14, Ubuntu 18.04 (o versiones superiores)
- Python 3.11 o superior
- Navegador web moderno

### Requisitos Recomendados

**Hardware:**
- Procesador: Intel Core i5 o AMD Ryzen 5
- RAM: 8GB o más
- Espacio en disco: 5GB libres
- SSD para mejor rendimiento
- Conexión a internet: Fibra óptica o conexión estable >10Mbps

**Software:**
- Python 3.11.x (última versión estable)
- Git para actualizaciones
- Editor de texto para configuración

## Instalación en Windows

### Paso 1: Instalar Python

1. **Descargar Python:**
   - Visite [python.org](https://python.org)
   - Descargue Python 3.11.x para Windows
   - Elija la versión de 64-bit si su sistema lo soporta

2. **Ejecutar el Instalador:**
   - Ejecute el archivo descargado como administrador
   - **IMPORTANTE**: Marque "Add Python to PATH"
   - Seleccione "Install Now"
   - Espere a que complete la instalación

3. **Verificar la Instalación:**
   ```cmd
   python --version
   pip --version
   ```

### Paso 2: Descargar el Bot

1. **Crear Directorio:**
   ```cmd
   mkdir C:\TradingBot
   cd C:\TradingBot
   ```

2. **Descargar Archivos:**
   - Descargue el archivo ZIP del repositorio
   - Extraiga todo el contenido en `C:\TradingBot`

### Paso 3: Configurar Entorno Virtual

1. **Crear Entorno Virtual:**
   ```cmd
   cd C:\TradingBot
   python -m venv trading_bot_env
   ```

2. **Activar Entorno Virtual:**
   ```cmd
   trading_bot_env\Scripts\activate
   ```

3. **Actualizar pip:**
   ```cmd
   python -m pip install --upgrade pip
   ```

### Paso 4: Instalar Dependencias

1. **Instalar Dependencias Principales:**
   ```cmd
   pip install -r requirements.txt
   ```

2. **Configurar Interfaz Web:**
   ```cmd
   cd web_interface
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

### Paso 5: Configuración Inicial

1. **Crear Archivo de Configuración:**
   - Copie `config.example.json` a `config.json`
   - Edite con sus credenciales y preferencias

2. **Crear Directorios Necesarios:**
   ```cmd
   mkdir logs
   mkdir data
   mkdir backups
   ```

## Instalación en macOS

### Paso 1: Instalar Homebrew (si no está instalado)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Paso 2: Instalar Python

```bash
brew install python@3.11
brew install git
```

### Paso 3: Descargar el Bot

```bash
mkdir ~/TradingBot
cd ~/TradingBot
# Descargar y extraer archivos aquí
```

### Paso 4: Configurar Entorno Virtual

```bash
cd ~/TradingBot
python3.11 -m venv trading_bot_env
source trading_bot_env/bin/activate
pip install --upgrade pip
```

### Paso 5: Instalar Dependencias

```bash
pip install -r requirements.txt

# Configurar interfaz web
cd web_interface
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Paso 6: Configuración de Permisos

```bash
chmod +x scripts/*.sh
chmod +x start_bot.sh
```

## Instalación en Linux (Ubuntu/Debian)

### Paso 1: Actualizar Sistema

```bash
sudo apt update
sudo apt upgrade -y
```

### Paso 2: Instalar Dependencias del Sistema

```bash
sudo apt install -y python3.11 python3.11-venv python3.11-pip
sudo apt install -y git curl wget
sudo apt install -y build-essential
sudo apt install -y libta-lib0-dev  # Para TA-Lib
```

### Paso 3: Descargar el Bot

```bash
mkdir ~/TradingBot
cd ~/TradingBot
# Descargar y extraer archivos
```

### Paso 4: Configurar Entorno Virtual

```bash
cd ~/TradingBot
python3.11 -m venv trading_bot_env
source trading_bot_env/bin/activate
pip install --upgrade pip
```

### Paso 5: Instalar Dependencias

```bash
pip install -r requirements.txt

# Configurar interfaz web
cd web_interface
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Paso 6: Configurar Servicios (Opcional)

Para ejecutar como servicio del sistema:

```bash
sudo cp scripts/trading-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable trading-bot
```

## Configuración Inicial

### Archivo de Configuración Principal

Cree `config.json` basado en la plantilla:

```json
{
    "trading": {
        "mode": "demo",
        "auto_execution": false,
        "default_amount": 10.0,
        "max_simultaneous_trades": 3,
        "require_confirmation": true
    },
    "platforms": {
        "iq_option": {
            "enabled": true,
            "email": "su_email@ejemplo.com",
            "password": "su_password_seguro",
            "demo": true,
            "timeout": 30
        }
    },
    "risk_management": {
        "daily_loss_limit": 100.0,
        "daily_profit_target": 200.0,
        "max_risk_per_trade": 0.02,
        "emergency_stop_loss": 500.0,
        "max_drawdown": 0.15
    },
    "strategies": {
        "fibonacci": {
            "enabled": true,
            "min_confidence": 0.7,
            "swing_detection_period": 20,
            "fibonacci_levels": [0.236, 0.382, 0.5, 0.618, 0.786]
        }
    },
    "database": {
        "type": "sqlite",
        "path": "data/trading_bot.db",
        "backup_interval": 3600
    },
    "logging": {
        "level": "INFO",
        "file": "logs/trading_bot.log",
        "max_file_size": "10MB",
        "backup_count": 5,
        "console_output": true
    },
    "web_interface": {
        "host": "127.0.0.1",
        "port": 5000,
        "debug": false,
        "auto_refresh": 5
    }
}
```

### Variables de Entorno (Recomendado)

Para mayor seguridad, use variables de entorno para credenciales:

**Windows:**
```cmd
set IQ_OPTION_EMAIL=su_email@ejemplo.com
set IQ_OPTION_PASSWORD=su_password
```

**macOS/Linux:**
```bash
export IQ_OPTION_EMAIL="su_email@ejemplo.com"
export IQ_OPTION_PASSWORD="su_password"
```

### Configuración de Base de Datos

Inicialice la base de datos:

```bash
# Activar entorno virtual
source trading_bot_env/bin/activate  # Linux/macOS
# o
trading_bot_env\Scripts\activate  # Windows

# Inicializar base de datos
python -c "from modules.database.db_manager import DatabaseManager; DatabaseManager().initialize_database()"
```

### Configuración de Logs

Cree la estructura de directorios para logs:

```bash
mkdir -p logs/archive
mkdir -p logs/errors
mkdir -p logs/trades
```

## Verificación de la Instalación

### Prueba del Sistema Principal

1. **Verificar Dependencias:**
   ```bash
   python -c "import pandas, numpy, talib, flask; print('Todas las dependencias instaladas correctamente')"
   ```

2. **Prueba de Conexión:**
   ```bash
   python main.py --test-connection
   ```

3. **Verificar Configuración:**
   ```bash
   python main.py --validate-config
   ```

### Prueba de la Interfaz Web

1. **Iniciar Interfaz Web:**
   ```bash
   cd web_interface
   source venv/bin/activate  # Linux/macOS
   # o
   venv\Scripts\activate  # Windows
   
   python src/main.py
   ```

2. **Verificar Acceso:**
   - Abra navegador en `http://localhost:5000`
   - Debe ver el dashboard sin errores
   - Verifique que todas las secciones cargan correctamente

### Prueba de Estrategias

```bash
python -c "
from modules.strategies.fibonacci_strategy import FibonacciStrategy
strategy = FibonacciStrategy()
print('Estrategia Fibonacci cargada correctamente')
"
```

### Prueba de Backtesting

```bash
python scripts/test_backtest.py
```

## Solución de Problemas

### Problemas Comunes en Windows

**Error: "python no se reconoce como comando"**
- Solución: Reinstale Python marcando "Add to PATH"
- Alternativa: Use `py` en lugar de `python`

**Error: "Microsoft Visual C++ 14.0 is required"**
- Solución: Instale Microsoft C++ Build Tools
- Descargue desde: https://visualstudio.microsoft.com/visual-cpp-build-tools/

**Error de permisos al instalar paquetes**
- Solución: Ejecute Command Prompt como administrador
- O use: `pip install --user package_name`

### Problemas Comunes en macOS

**Error: "command not found: python"**
- Solución: Use `python3` en lugar de `python`
- O cree un alias: `alias python=python3`

**Error al instalar TA-Lib**
- Solución: Instale dependencias con Homebrew:
  ```bash
  brew install ta-lib
  pip install TA-Lib
  ```

**Problemas de permisos**
- Solución: Use `sudo` solo cuando sea necesario
- Prefiera entornos virtuales para evitar conflictos

### Problemas Comunes en Linux

**Error: "No module named '_tkinter'"**
- Solución: `sudo apt install python3-tk`

**Error al compilar TA-Lib**
- Solución: 
  ```bash
  sudo apt install libta-lib0-dev
  pip install TA-Lib
  ```

**Problemas de memoria durante instalación**
- Solución: Aumente swap o instale paquetes uno por uno

### Problemas de Conectividad

**Error: "Connection refused"**
- Verifique configuración de firewall
- Confirme que el puerto 5000 esté disponible
- Revise configuración de proxy si aplica

**Timeout de conexión con IQ Option**
- Verifique credenciales en config.json
- Confirme que la cuenta esté activa
- Revise conexión a internet

### Problemas de Rendimiento

**Bot lento o consume mucha CPU**
- Reduzca frecuencia de análisis
- Limite número de activos monitoreados
- Verifique que no hay procesos duplicados

**Interfaz web lenta**
- Reduzca frecuencia de actualización
- Cierre pestañas innecesarias del navegador
- Verifique memoria RAM disponible

## Actualización del Sistema

### Actualización Manual

1. **Respaldar Configuración:**
   ```bash
   cp config.json config.json.backup
   cp -r data data_backup
   ```

2. **Descargar Nueva Versión:**
   - Descargue la nueva versión
   - Extraiga en directorio temporal

3. **Actualizar Archivos:**
   ```bash
   # Copiar nuevos archivos (preservando configuración)
   cp -r nueva_version/* ./
   # Restaurar configuración
   cp config.json.backup config.json
   ```

4. **Actualizar Dependencias:**
   ```bash
   source trading_bot_env/bin/activate
   pip install -r requirements.txt --upgrade
   ```

### Actualización con Git (Si está disponible)

```bash
git pull origin main
pip install -r requirements.txt --upgrade
```

### Migración de Base de Datos

Si hay cambios en la estructura de la base de datos:

```bash
python scripts/migrate_database.py
```

### Verificación Post-Actualización

1. **Verificar Configuración:**
   ```bash
   python main.py --validate-config
   ```

2. **Probar Funcionalidades:**
   ```bash
   python main.py --test
   ```

3. **Verificar Interfaz Web:**
   - Acceda al dashboard
   - Verifique que todas las funciones trabajen correctamente

### Rollback en Caso de Problemas

Si la actualización causa problemas:

1. **Restaurar Archivos:**
   ```bash
   # Restaurar desde backup
   cp -r backup_version/* ./
   ```

2. **Restaurar Base de Datos:**
   ```bash
   cp data_backup/trading_bot.db data/
   ```

3. **Reinstalar Dependencias Anteriores:**
   ```bash
   pip install -r requirements.txt.old
   ```

---

**Nota**: Mantenga siempre backups de su configuración y datos antes de realizar actualizaciones. Si encuentra problemas no cubiertos en esta guía, consulte la documentación técnica o reporte el issue en el repositorio oficial.

