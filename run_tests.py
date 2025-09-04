#!/usr/bin/env python3
"""
Script para ejecutar las pruebas del bot de trading.
"""

import sys
import os
import unittest
import logging

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Configurar logging
logging.basicConfig(level=logging.WARNING)

def run_all_tests():
    """
    Ejecuta todas las pruebas del sistema.
    """
    print("Iniciando pruebas del sistema de trading...")
    print("=" * 50)
    
    # Descubrir y ejecutar todas las pruebas
    loader = unittest.TestLoader()
    start_dir = os.path.join(os.path.dirname(__file__), 'tests')
    suite = loader.discover(start_dir, pattern='test_*.py')
    
    # Ejecutar pruebas
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Mostrar resumen
    print("\n" + "=" * 50)
    print("RESUMEN DE PRUEBAS:")
    print(f"Pruebas ejecutadas: {result.testsRun}")
    print(f"Errores: {len(result.errors)}")
    print(f"Fallos: {len(result.failures)}")
    
    if result.errors:
        print("\nERRORES:")
        for test, error in result.errors:
            print(f"- {test}: {error}")
    
    if result.failures:
        print("\nFALLOS:")
        for test, failure in result.failures:
            print(f"- {test}: {failure}")
    
    success = result.wasSuccessful()
    print(f"\nResultado: {'ÉXITO' if success else 'FALLO'}")
    
    return success

if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)

