"""
config.py
---------
Constantes globales del asistente Kai: nombre, rutas de archivos
y límites de comportamiento. Ningún otro módulo debe hardcodear
estos valores; todos deben importarlos desde aquí.
"""

import os

# Nombre del asistente, usado en prompts.py y main.py
ASSISTANT_NAME: str = "Kai"

# Directorio base del proyecto (donde vive este archivo)
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))

# Archivo donde se persisten gastos, presupuestos y metas de ahorro
DATA_FILE: str = os.path.join(BASE_DIR, "finance.json")

# Archivo de log de la aplicación
LOG_FILE: str = os.path.join(BASE_DIR, "kai.log")

# Cantidad máxima de mensajes que el agente conserva en memoria (RAM)
MAX_HISTORY: int = 50

# Nivel de logging por defecto
LOG_LEVEL: str = "INFO"
