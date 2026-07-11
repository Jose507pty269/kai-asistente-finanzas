"""
storage.py
----------
Capa de persistencia de Kai. Guarda gastos, presupuestos y metas de
ahorro en un archivo JSON (config.DATA_FILE).

Implementa un patrón singleton a nivel de módulo: los datos se cargan
una sola vez en una variable de módulo (_data). Tanto agent.py como
tools.py importan get_data() y siempre reciben la MISMA referencia de
diccionario en memoria, de modo que no se pisan entre sí al guardar.
"""

import json
import os
from typing import Any, Dict, Optional

import config

# Caché a nivel de módulo (singleton). None hasta que se cargue por
# primera vez.
_data: Optional[Dict[str, Any]] = None

# Estructura por defecto de los datos financieros
_DEFAULT_DATA: Dict[str, Any] = {
    "expenses": [],       # lista de {amount, category, description, timestamp}
    "budgets": {},        # {categoria: monto_limite}
    "savings_goals": {},  # {nombre: {"target": float, "saved": float}}
}


def _load_from_disk() -> Dict[str, Any]:
    """Lee finance.json del disco. Si no existe o está corrupto,
    devuelve una copia de la estructura por defecto."""
    if not os.path.exists(config.DATA_FILE):
        return json.loads(json.dumps(_DEFAULT_DATA))  # deep copy simple
    try:
        with open(config.DATA_FILE, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        # Aseguramos que todas las claves esperadas existan, por si el
        # archivo en disco es de una versión anterior del esquema.
        for key, default_value in _DEFAULT_DATA.items():
            loaded.setdefault(key, json.loads(json.dumps(default_value)))
        return loaded
    except (json.JSONDecodeError, OSError):
        # Archivo corrupto o ilegible: no destruimos nada, simplemente
        # arrancamos con datos por defecto en memoria.
        return json.loads(json.dumps(_DEFAULT_DATA))


def get_data() -> Dict[str, Any]:
    """Devuelve la referencia única (singleton) al diccionario de datos
    financieros, cargándolo desde disco la primera vez que se llama."""
    global _data
    if _data is None:
        _data = _load_from_disk()
    return _data


def save_data() -> bool:
    """Persiste el estado actual del singleton a finance.json.

    Devuelve True si se guardó correctamente, False si ocurrió un error
    (nunca lanza la excepción hacia afuera).
    """
    global _data
    if _data is None:
        # Nada cargado todavía, no hay nada que guardar.
        return False
    try:
        with open(config.DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(_data, f, ensure_ascii=False, indent=2)
        return True
    except OSError:
        return False


def reset_cache() -> None:
    """Fuerza una recarga desde disco en la próxima llamada a get_data().

    Útil principalmente para pruebas automatizadas, donde queremos
    simular "cerrar y volver a abrir" el agente.
    """
    global _data
    _data = None
