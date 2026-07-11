"""
agent.py
--------
Clase Agent: el "cerebro" de Kai.

- Mantiene un historial de la conversación en memoria (RAM).
- Usa intents.py para detectar la intención de cada mensaje.
- Extrae "slots" del texto libre (montos, categorías, nombres de
  metas, expresiones matemáticas) con expresiones regulares.
- Despacha cada intención a un handler a través de un diccionario
  (nada de cadenas de if/elif).
- Persiste en finance.json cuando corresponde (delegado a tools.py,
  que a su vez usa storage.py).
- Loggea cada interacción con el módulo logging estándar.

Agregar una intención nueva solo requiere: (a) la función en tools.py,
(b) el register_intent en intents.py, y (c) una entrada más en
self._handlers acá abajo.
"""

import logging
import re
from typing import Callable, Dict, List, Optional, Tuple

import config
import intents
import prompts
import tools

logging.basicConfig(
    filename=config.LOG_FILE,
    level=getattr(logging, config.LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(config.ASSISTANT_NAME)


class Agent:
    """Agente conversacional de finanzas personales, basado en reglas."""

    def __init__(self) -> None:
        # Historial en memoria: lista de tuplas (rol, texto)
        self.history: List[Tuple[str, str]] = []

        # Tabla de despacho: nombre de intención -> handler
        self._handlers: Dict[str, Callable[[str], str]] = {
            "datetime": self._handle_datetime,
            "calculate": self._handle_calculate,
            "add_expense": self._handle_add_expense,
            "list_expenses": self._handle_list_expenses,
            "expense_summary": self._handle_expense_summary,
            "set_budget": self._handle_set_budget,
            "check_budget": self._handle_check_budget,
            "add_savings_goal": self._handle_add_savings_goal,
            "add_to_savings": self._handle_add_to_savings,
            "savings_progress": self._handle_savings_progress,
            "random_finance_tip": self._handle_random_finance_tip,
            "help": self._handle_help,
            "greeting": self._handle_greeting,
        }

    # -------------------------------------------------------------
    # Punto de entrada público
    # -------------------------------------------------------------
    def handle(self, user_text: str) -> str:
        """Procesa un mensaje del usuario y devuelve la respuesta de
        Kai. Nunca lanza excepciones: cualquier error interno se
        convierte en un mensaje de fallback."""
        try:
            logger.info("Usuario: %s", user_text)
            intent_name = intents.detect_intent(user_text)
            logger.info("Intención detectada: %s", intent_name)

            handler = self._handlers.get(intent_name) if intent_name else None
            if handler is None:
                response = prompts.FALLBACK_MESSAGE
            else:
                response = handler(user_text)

            self._remember("user", user_text)
            self._remember("kai", response)
            logger.info("Kai: %s", response)
            return response
        except Exception as exc:  # defensivo: el agente nunca debe crashear
            logger.exception("Error inesperado manejando el mensaje")
            return f"Ups, algo salió mal procesando eso ({exc})."

    def _remember(self, role: str, text: str) -> None:
        """Agrega un turno al historial en RAM y lo recorta a
        config.MAX_HISTORY entradas."""
        self.history.append((role, text))
        if len(self.history) > config.MAX_HISTORY:
            self.history = self.history[-config.MAX_HISTORY :]

    # -------------------------------------------------------------
    # Handlers por intención
    # -------------------------------------------------------------
    def _handle_datetime(self, text: str) -> str:
        return tools.get_current_datetime()

    def _handle_calculate(self, text: str) -> str:
        expression = self._extract_expression(text)
        return tools.calculate(expression)

    def _handle_add_expense(self, text: str) -> str:
        amount, category, description = self._extract_expense_slots(text)
        if amount is None:
            return "No pude entender el monto del gasto. Probá: 'registra un gasto: 50, comida, almuerzo'."
        if not category:
            return "No pude entender la categoría del gasto. Probá: 'registra un gasto: 50, comida, almuerzo'."
        return tools.add_expense(amount, category, description)

    def _handle_list_expenses(self, text: str) -> str:
        category = self._extract_category_after(text, "gastos de")
        return tools.list_expenses(category)

    def _handle_expense_summary(self, text: str) -> str:
        return tools.expense_summary()

    def _handle_set_budget(self, text: str) -> str:
        match = re.search(r"presupuesto de (\w+) en\s+(.+)", text, re.IGNORECASE)
        if not match:
            return "No pude entender el presupuesto. Probá: 'define presupuesto de comida en 300'."
        category = match.group(1)
        amount = tools.extract_amount(match.group(2))
        if amount is None:
            return "No pude entender el monto del presupuesto."
        return tools.set_budget(category, amount)

    def _handle_check_budget(self, text: str) -> str:
        category = self._extract_category_after(text, "presupuesto de")
        if not category:
            return "No pude entender de qué categoría querés chequear el presupuesto."
        return tools.check_budget(category)

    def _handle_add_savings_goal(self, text: str) -> str:
        name, amount = self._extract_colon_pair(text)
        if not name:
            return "No pude entender el nombre de la meta de ahorro. Probá: 'crea una meta de ahorro: viaje, 1000'."
        if amount is None:
            return "No pude entender el monto objetivo de la meta de ahorro."
        return tools.add_savings_goal(name, amount)

    def _handle_add_to_savings(self, text: str) -> str:
        match = re.search(r"ahorro\s+(\w+)\s*:?\s*(.*)", text, re.IGNORECASE)
        if not match:
            return "No pude entender a qué meta de ahorro querés aportar."
        name = match.group(1)
        amount = tools.extract_amount(match.group(2))
        if amount is None:
            return "No pude entender el monto a aportar."
        return tools.add_to_savings(name, amount)

    def _handle_savings_progress(self, text: str) -> str:
        match = re.search(r"ahorro\s+(\w+)", text, re.IGNORECASE)
        if not match:
            return "No pude entender de qué meta de ahorro querés ver el progreso."
        return tools.savings_progress(match.group(1))

    def _handle_random_finance_tip(self, text: str) -> str:
        return tools.random_finance_tip()

    def _handle_help(self, text: str) -> str:
        return prompts.HELP_MESSAGE

    def _handle_greeting(self, text: str) -> str:
        return prompts.GREETING_MESSAGE

    # -------------------------------------------------------------
    # Extracción de "slots" desde texto libre
    # -------------------------------------------------------------
    @staticmethod
    def _extract_expression(text: str) -> str:
        """Extrae la expresión matemática de un mensaje: todo lo que
        sigue a 'calcula' / 'cuánto es', o el primer fragmento con
        pinta de operación aritmética suelta (ej. '5 + 3')."""
        match = re.search(r"calcula\s+(.*)", text, re.IGNORECASE)
        if match:
            return match.group(1).strip()

        match = re.search(r"cu[aá]nto es\s+(.*)", text, re.IGNORECASE)
        if match:
            return match.group(1).strip()

        match = re.search(
            r"-?\d+(?:\.\d+)?\s*[\+\-\*/]\s*-?\d+(?:\.\d+)?(?:\s*[\+\-\*/]\s*-?\d+(?:\.\d+)?)*",
            text,
        )
        if match:
            return match.group(0).strip()

        return text.strip()

    # Un único token de monto: símbolo de moneda opcional, dígitos, y a
    # lo sumo UN separador decimal (coma o punto) seguido de dígitos.
    # Al matchear como un solo token evitamos que una coma decimal
    # latina (ej. "45,50") se confunda con la coma que separa campos
    # en formatos como 'monto, categoría, descripción'.
    _MONEY_TOKEN = re.compile(r"[\$€]?\s*-?\d+(?:[.,]\d+)?")

    @classmethod
    def _extract_amount_and_rest(cls, payload: str) -> Tuple[Optional[float], str]:
        """Busca el primer token de dinero en `payload`, lo parsea y
        devuelve (monto, resto_del_texto_sin_ese_token). Si no
        encuentra ningún token, devuelve (None, payload)."""
        match = cls._MONEY_TOKEN.search(payload)
        if not match:
            return None, payload
        amount = tools.extract_amount(match.group(0))
        rest = payload[: match.start()] + payload[match.end() :]
        return amount, rest

    @classmethod
    def _extract_expense_slots(cls, text: str) -> Tuple[Optional[float], str, str]:
        """Extrae (monto, categoría, descripción) de un mensaje tipo
        'registra un gasto: 50, comida, almuerzo'. El monto se aísla
        ANTES de partir por comas, para no romperse con montos que
        usan coma decimal (ej. '45,50, comida, almuerzo')."""
        if ":" in text:
            payload = text.split(":", 1)[1]
        else:
            match = re.search(r"gasto\s+(.*)", text, re.IGNORECASE)
            payload = match.group(1) if match else text

        amount, rest = cls._extract_amount_and_rest(payload)
        # `rest` puede empezar con la coma que separaba el monto del
        # resto de los campos; la descartamos antes de volver a partir.
        rest = rest.strip()
        if rest.startswith(","):
            rest = rest[1:]

        parts = [p.strip() for p in rest.split(",")]
        category = parts[0] if parts and parts[0] else ""
        description = ", ".join(p for p in parts[1:] if p).strip()
        return amount, category, description

    @classmethod
    def _extract_colon_pair(cls, text: str) -> Tuple[str, Optional[float]]:
        """Extrae (nombre, monto) de un mensaje tipo
        'crea una meta de ahorro: viaje, 1000'. El monto se aísla
        ANTES de partir por comas, por la misma razón que en
        _extract_expense_slots."""
        if ":" in text:
            payload = text.split(":", 1)[1]
        else:
            payload = text

        amount, rest = cls._extract_amount_and_rest(payload)
        name = rest.strip().rstrip(",").strip()
        return name, amount

    @staticmethod
    def _extract_category_after(text: str, marker: str) -> Optional[str]:
        """Busca una palabra (categoría) inmediatamente después de un
        marcador textual, ej. marker='gastos de' en 'gastos de comida'."""
        pattern = re.escape(marker) + r"\s+(\w+)"
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1) if match else None
