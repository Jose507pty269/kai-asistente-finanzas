"""
tools.py
--------
Herramientas de Kai. Cada función tiene una única responsabilidad,
type hints, docstring y manejo de errores propio: ninguna función de
este módulo debe dejar escapar una excepción hacia quien la llama.

Todas las funciones que leen o escriben datos financieros usan
storage.get_data() (el singleton) y llaman a storage.save_data() para
persistir los cambios.
"""

import random
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

import storage

# Caracteres permitidos en una expresión matemática para calculate().
_ALLOWED_CALC_CHARS = set("0123456789+-*/(). %")

# Consejos financieros locales, sin necesidad de internet.
_FINANCE_TIPS: List[str] = [
    "Antes de gastar, preguntate si eso es una necesidad o un impulso.",
    "Destiná al menos un 10% de tus ingresos al ahorro, aunque sea poco.",
    "Llevá un registro de gastos chicos: suelen sumar más de lo que pensás.",
    "Armá un fondo de emergencia equivalente a 3-6 meses de gastos.",
    "Revisá tus suscripciones cada tanto: es fácil pagar por cosas que no usás.",
    "Definí un presupuesto por categoría y revisalo cada semana.",
    "Evitá el interés de la tarjeta de crédito: pagá el total, no el mínimo.",
    "Automatizá tus ahorros para no depender de la fuerza de voluntad.",
    "Compará precios antes de compras grandes; 10 minutos pueden ahorrarte mucho.",
    "Ponete metas de ahorro concretas, con nombre y monto: son más fáciles de cumplir.",
]


# ---------------------------------------------------------------------
# Utilidad interna de parseo de montos de dinero (no es una "tool" en sí)
# ---------------------------------------------------------------------
def parse_amount(raw: str) -> float:
    """Convierte un string de dinero en float, tolerando símbolos de
    moneda ($, €), espacios, y separadores decimales con coma o punto.

    Ejemplos válidos: "50", "50.5", "50,5", "$50", "1,234.56", " 45 "

    Lanza ValueError si no puede interpretarse como número.
    """
    if raw is None:
        raise ValueError("Monto vacío")

    # Nos quedamos solo con dígitos, coma, punto y signo negativo.
    cleaned = re.sub(r"[^\d.,\-]", "", raw.strip())
    if not cleaned or cleaned in {"-", ".", ","}:
        raise ValueError(f"No se pudo interpretar '{raw}' como un monto")

    if "," in cleaned and "." in cleaned:
        # Asumimos coma como separador de miles y punto como decimal.
        cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        # Si hay una sola coma y 1-2 dígitos después, la tratamos como
        # separador decimal (formato latino: "45,50"). Si no, es un
        # separador de miles ("1,234").
        last_part = cleaned.split(",")[-1]
        if len(last_part) <= 2 and cleaned.count(",") == 1:
            cleaned = cleaned.replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")

    return float(cleaned)


def extract_amount(text: str) -> Optional[float]:
    """Busca el primer número con pinta de monto de dinero dentro de un
    texto libre (con o sin símbolo de moneda) y lo devuelve como float.

    Devuelve None si no encuentra ningún número parseable.
    """
    if not text:
        return None
    match = re.search(r"[\$€]?\s*-?\d[\d.,]*", text)
    if not match:
        return None
    try:
        return parse_amount(match.group(0))
    except ValueError:
        return None


# ---------------------------------------------------------------------
# 1. Fecha y hora
# ---------------------------------------------------------------------
def get_current_datetime() -> str:
    """Devuelve la fecha y hora actual del sistema, formateada en
    español legible."""
    try:
        now = datetime.now()
        return now.strftime("%A %d de %B de %Y, %H:%M:%S")
    except Exception:
        # Fallback ultra defensivo: nunca debería llegar acá.
        return str(datetime.now())


# ---------------------------------------------------------------------
# 2. Calculadora
# ---------------------------------------------------------------------
def calculate(expression: str) -> str:
    """Evalúa una expresión aritmética simple de forma segura.

    Solo permite los caracteres 0-9 + - * / ( ) . y espacios/porcentaje.
    No expone builtins de Python al eval. Maneja división por cero y
    caracteres inválidos con mensajes claros.
    """
    if not expression or not expression.strip():
        return "No recibí ninguna expresión para calcular."

    expr = expression.strip()

    invalid_chars = set(expr) - _ALLOWED_CALC_CHARS
    if invalid_chars:
        return f"La expresión tiene caracteres no permitidos: {''.join(sorted(invalid_chars))}"

    try:
        # eval restringido: sin acceso a builtins ni nombres externos.
        result = eval(expr, {"__builtins__": {}}, {})
    except ZeroDivisionError:
        return "Error: división por cero."
    except (SyntaxError, TypeError, ValueError):
        return "No pude interpretar esa expresión matemática."
    except Exception as exc:  # defensivo: cualquier otro fallo de eval
        return f"No pude calcular eso ({exc})."

    if isinstance(result, (int, float)):
        return f"El resultado es {result}"
    return "No pude interpretar esa expresión matemática."


# ---------------------------------------------------------------------
# 3. Registrar gasto
# ---------------------------------------------------------------------
def add_expense(amount: float, category: str, description: str = "") -> str:
    """Registra un nuevo gasto con timestamp. Valida que `amount` sea
    un número positivo y que `category` no esté vacía."""
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return "El monto del gasto no es un número válido."

    if amount <= 0:
        return "El monto del gasto debe ser un número positivo."

    category = (category or "").strip()
    if not category:
        return "Necesito una categoría para registrar el gasto."

    try:
        data = storage.get_data()
        data["expenses"].append(
            {
                "amount": amount,
                "category": category,
                "description": (description or "").strip(),
                "timestamp": datetime.now().isoformat(timespec="seconds"),
            }
        )
        storage.save_data()
        return f"Gasto registrado: {amount:.2f} en '{category}'."
    except Exception as exc:
        return f"No pude registrar el gasto ({exc})."


# ---------------------------------------------------------------------
# 4. Listar gastos
# ---------------------------------------------------------------------
def list_expenses(category: Optional[str] = None) -> str:
    """Lista los gastos registrados, opcionalmente filtrados por
    categoría (case-insensitive)."""
    try:
        data = storage.get_data()
        expenses = data.get("expenses", [])

        if category:
            category_norm = category.strip().lower()
            expenses = [e for e in expenses if e.get("category", "").lower() == category_norm]

        if not expenses:
            if category:
                return f"No hay gastos registrados en la categoría '{category}'."
            return "No hay gastos registrados todavía."

        lines = []
        for e in expenses:
            desc = f" ({e['description']})" if e.get("description") else ""
            lines.append(f"- {e['timestamp']}: {e['amount']:.2f} en '{e['category']}'{desc}")
        return "\n".join(lines)
    except Exception as exc:
        return f"No pude listar los gastos ({exc})."


# ---------------------------------------------------------------------
# 5. Resumen de gastos
# ---------------------------------------------------------------------
def expense_summary() -> str:
    """Devuelve el total gastado por categoría, ordenado de mayor a
    menor."""
    try:
        data = storage.get_data()
        expenses = data.get("expenses", [])
        if not expenses:
            return "No hay gastos registrados todavía."

        totals: Dict[str, float] = {}
        for e in expenses:
            cat = e.get("category", "sin categoría")
            totals[cat] = totals.get(cat, 0.0) + float(e.get("amount", 0.0))

        ordered = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
        lines = [f"- {cat}: {total:.2f}" for cat, total in ordered]
        grand_total = sum(totals.values())
        lines.append(f"Total general: {grand_total:.2f}")
        return "\n".join(lines)
    except Exception as exc:
        return f"No pude calcular el resumen de gastos ({exc})."


# ---------------------------------------------------------------------
# 6. Definir presupuesto
# ---------------------------------------------------------------------
def set_budget(category: str, amount: float) -> str:
    """Define (o sobreescribe) el límite de presupuesto mensual para
    una categoría."""
    category = (category or "").strip()
    if not category:
        return "Necesito una categoría para definir el presupuesto."

    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return "El monto del presupuesto no es un número válido."

    if amount <= 0:
        return "El presupuesto debe ser un número positivo."

    try:
        data = storage.get_data()
        data["budgets"][category] = amount
        storage.save_data()
        return f"Presupuesto de '{category}' definido en {amount:.2f}."
    except Exception as exc:
        return f"No pude guardar el presupuesto ({exc})."


# ---------------------------------------------------------------------
# 7. Verificar presupuesto
# ---------------------------------------------------------------------
def check_budget(category: str) -> str:
    """Compara lo gastado en una categoría contra su presupuesto
    definido y avisa si se excedió (y en qué porcentaje)."""
    category = (category or "").strip()
    if not category:
        return "Necesito saber de qué categoría querés chequear el presupuesto."

    try:
        data = storage.get_data()
        budget = data.get("budgets", {}).get(category)
        if budget is None:
            return f"No definiste un presupuesto para '{category}' todavía."

        spent = sum(
            float(e.get("amount", 0.0))
            for e in data.get("expenses", [])
            if e.get("category", "").lower() == category.lower()
        )

        percent = (spent / budget) * 100 if budget else 0.0

        if spent > budget:
            over_percent = percent - 100
            return (
                f"Te excediste del presupuesto de '{category}': gastaste {spent:.2f} "
                f"de {budget:.2f} ({over_percent:.1f}% por encima)."
            )
        return (
            f"Vas bien con '{category}': gastaste {spent:.2f} de {budget:.2f} "
            f"({percent:.1f}% usado)."
        )
    except Exception as exc:
        return f"No pude chequear el presupuesto ({exc})."


# ---------------------------------------------------------------------
# 8. Crear meta de ahorro
# ---------------------------------------------------------------------
def add_savings_goal(name: str, target_amount: float) -> str:
    """Crea una nueva meta de ahorro con un monto objetivo."""
    name = (name or "").strip()
    if not name:
        return "Necesito un nombre para la meta de ahorro."

    try:
        target_amount = float(target_amount)
    except (TypeError, ValueError):
        return "El monto objetivo no es un número válido."

    if target_amount <= 0:
        return "El monto objetivo debe ser un número positivo."

    try:
        data = storage.get_data()
        data["savings_goals"][name] = {"target": target_amount, "saved": 0.0}
        storage.save_data()
        return f"Meta de ahorro '{name}' creada con objetivo de {target_amount:.2f}."
    except Exception as exc:
        return f"No pude crear la meta de ahorro ({exc})."


# ---------------------------------------------------------------------
# 9. Aportar a una meta de ahorro
# ---------------------------------------------------------------------
def add_to_savings(name: str, amount: float) -> str:
    """Suma un aporte a una meta de ahorro existente."""
    name = (name or "").strip()
    if not name:
        return "Necesito el nombre de la meta de ahorro."

    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return "El monto a aportar no es un número válido."

    if amount <= 0:
        return "El aporte debe ser un número positivo."

    try:
        data = storage.get_data()
        goal = data.get("savings_goals", {}).get(name)
        if goal is None:
            return f"No existe una meta de ahorro llamada '{name}'."

        goal["saved"] = float(goal.get("saved", 0.0)) + amount
        storage.save_data()
        return f"Se agregaron {amount:.2f} a la meta '{name}'. Total ahorrado: {goal['saved']:.2f}."
    except Exception as exc:
        return f"No pude registrar el aporte ({exc})."


# ---------------------------------------------------------------------
# 10. Progreso de ahorro
# ---------------------------------------------------------------------
def savings_progress(name: str) -> str:
    """Muestra cuánto se ahorró, cuánto falta y el porcentaje de
    avance de una meta de ahorro."""
    name = (name or "").strip()
    if not name:
        return "Necesito el nombre de la meta de ahorro."

    try:
        data = storage.get_data()
        goal = data.get("savings_goals", {}).get(name)
        if goal is None:
            return f"No existe una meta de ahorro llamada '{name}'."

        target = float(goal.get("target", 0.0))
        saved = float(goal.get("saved", 0.0))
        remaining = max(target - saved, 0.0)
        percent = (saved / target) * 100 if target else 0.0

        return (
            f"Meta '{name}': ahorraste {saved:.2f} de {target:.2f} "
            f"({percent:.1f}%). Te faltan {remaining:.2f}."
        )
    except Exception as exc:
        return f"No pude calcular el progreso de ahorro ({exc})."


# ---------------------------------------------------------------------
# 11. Consejo financiero aleatorio
# ---------------------------------------------------------------------
def random_finance_tip() -> str:
    """Devuelve un consejo financiero aleatorio de una lista local
    fija (sin conexión a internet)."""
    try:
        return random.choice(_FINANCE_TIPS)
    except Exception:
        return "Ahorrá un poco cada mes: los pequeños hábitos suman."
