"""
intents.py
----------
Motor de detección de intención basado en PUNTUACIÓN (no en cadenas de
if/elif). Cada intención se registra una vez con register_intent(...)
y detect_intent(text) devuelve el nombre de la intención con mayor
puntaje, o None si ninguna obtuvo puntaje positivo.

Puntuación:
    - Cada keyword que aparece como substring del texto (en minúsculas)
      suma `weight` puntos.
    - Cada patrón regex que hace match en el texto suma `weight * 3`
      puntos (los patrones son más específicos que una simple palabra
      suelta, por eso pesan más).
"""

import re
from typing import Dict, List, NamedTuple, Optional, Pattern

# Multiplicador extra que reciben los matches de regex sobre el peso
# base de la intención, dado que son más específicos que un keyword.
_PATTERN_BONUS = 3


class _IntentDef(NamedTuple):
    name: str
    keywords: List[str]
    compiled_patterns: List[Pattern]
    weight: int


# Registro global de intenciones: nombre -> definición
_REGISTRY: Dict[str, _IntentDef] = {}


def register_intent(
    name: str,
    keywords: Optional[List[str]] = None,
    patterns: Optional[List[str]] = None,
    weight: int = 1,
) -> None:
    """Registra una intención con sus palabras clave y patrones regex.

    Args:
        name: identificador único de la intención (ej. "add_expense").
        keywords: lista de substrings (case-insensitive) a buscar.
        patterns: lista de expresiones regulares (case-insensitive).
        weight: peso base de la intención, aplicado tanto a keywords
            como (multiplicado) a patrones.
    """
    keywords = [k.lower() for k in (keywords or [])]
    compiled = [re.compile(p, re.IGNORECASE) for p in (patterns or [])]
    _REGISTRY[name] = _IntentDef(name=name, keywords=keywords, compiled_patterns=compiled, weight=weight)


def detect_intent(text: str) -> Optional[str]:
    """Calcula un puntaje para cada intención registrada sobre `text`
    y devuelve el nombre de la que obtuvo mayor puntaje.

    Devuelve None si el texto está vacío o si todas las intenciones
    obtuvieron puntaje 0.
    """
    if not text or not text.strip():
        return None

    lowered = text.lower()
    best_name: Optional[str] = None
    best_score = 0

    for intent in _REGISTRY.values():
        score = 0
        for kw in intent.keywords:
            if kw in lowered:
                score += intent.weight
        for pattern in intent.compiled_patterns:
            if pattern.search(text):
                score += intent.weight * _PATTERN_BONUS

        if score > best_score:
            best_score = score
            best_name = intent.name

    return best_name if best_score > 0 else None


def registered_intents() -> List[str]:
    """Devuelve la lista de nombres de intenciones registradas (útil
    para debugging y para tests)."""
    return list(_REGISTRY.keys())


# ---------------------------------------------------------------------
# Registro de todas las intenciones que Kai reconoce.
# Agregar una intención nueva es tan simple como sumar una llamada más
# aquí abajo (y su handler correspondiente en agent.py).
# ---------------------------------------------------------------------

register_intent(
    "datetime",
    keywords=["hora", "fecha"],
    patterns=[r"qu[ée] hora es", r"qu[ée] fecha es"],
)

register_intent(
    "calculate",
    keywords=["calcula", "cuánto es", "cuanto es"],
    patterns=[
        r"calcula\s+.+",
        r"cu[aá]nto es\s+.+",
        r"-?\d+(\.\d+)?\s*[\+\-\*/]\s*-?\d+(\.\d+)?",
    ],
)

register_intent(
    "add_expense",
    keywords=["registra un gasto", "registrar gasto", "nuevo gasto"],
    patterns=[r"registra(r)? un gasto\s*:?\s*.+"],
)

register_intent(
    "list_expenses",
    keywords=["mis gastos", "lista de gastos", "gastos de"],
    patterns=[r"^mis gastos", r"^lista de gastos", r"gastos de \w+"],
)

register_intent(
    "expense_summary",
    keywords=["resumen de gastos"],
    patterns=[r"resumen de gastos", r"c[oó]mo voy con mis gastos"],
)

register_intent(
    "set_budget",
    keywords=["define presupuesto", "definir presupuesto", "establece presupuesto"],
    patterns=[r"defin(e|ir) presupuesto de \w+ en \d"],
)

register_intent(
    "check_budget",
    keywords=["presupuesto de"],
    patterns=[r"c[oó]mo voy con (el )?presupuesto de \w+", r"^presupuesto de \w+"],
)

register_intent(
    "add_savings_goal",
    keywords=["crea una meta", "crear meta", "nueva meta de ahorro"],
    patterns=[r"crea(r)? una meta de ahorro\s*:?\s*.+"],
)

register_intent(
    "add_to_savings",
    keywords=["agrega a mi ahorro", "aporta a mi ahorro", "sumar a mi ahorro"],
    patterns=[r"agrega(r)? a mi ahorro \w+"],
)

register_intent(
    "savings_progress",
    keywords=["progreso de mi ahorro", "cómo va mi ahorro", "como va mi ahorro"],
    patterns=[r"progreso de mi ahorro \w+", r"c[oó]mo va mi ahorro \w+"],
)

register_intent(
    "random_finance_tip",
    keywords=["consejo financiero", "tip de dinero", "consejo de dinero"],
    patterns=[r"consejo financiero", r"tip de dinero"],
)

register_intent(
    "help",
    keywords=["ayuda", "help"],
    patterns=[r"^ayuda$"],
)

register_intent(
    "greeting",
    keywords=["hola", "buenas", "hey"],
    patterns=[r"^hola\b"],
)
