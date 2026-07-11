"""
tests/test_intents.py
----------------------
Pruebas unitarias para el motor de detección de intención de
intents.py: cada frase de ejemplo del enunciado debe mapear a la
intención correcta, y un mensaje sin sentido debe devolver None.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import intents  # noqa: E402


class TestIntentDetection(unittest.TestCase):
    def test_datetime(self) -> None:
        self.assertEqual(intents.detect_intent("¿qué hora es?"), "datetime")
        self.assertEqual(intents.detect_intent("qué fecha es"), "datetime")

    def test_calculate_with_keyword(self) -> None:
        self.assertEqual(intents.detect_intent("calcula 5 + 3"), "calculate")
        self.assertEqual(intents.detect_intent("cuánto es 10 * 2"), "calculate")

    def test_calculate_loose_expression(self) -> None:
        self.assertEqual(intents.detect_intent("3 + 4"), "calculate")

    def test_add_expense(self) -> None:
        self.assertEqual(
            intents.detect_intent("registra un gasto: 50, comida, almuerzo"), "add_expense"
        )

    def test_list_expenses(self) -> None:
        self.assertEqual(intents.detect_intent("mis gastos"), "list_expenses")
        self.assertEqual(intents.detect_intent("lista de gastos"), "list_expenses")
        self.assertEqual(intents.detect_intent("gastos de comida"), "list_expenses")

    def test_expense_summary(self) -> None:
        self.assertEqual(intents.detect_intent("resumen de gastos"), "expense_summary")
        self.assertEqual(intents.detect_intent("cómo voy con mis gastos"), "expense_summary")

    def test_set_budget(self) -> None:
        self.assertEqual(
            intents.detect_intent("define presupuesto de comida en 300"), "set_budget"
        )

    def test_check_budget(self) -> None:
        self.assertEqual(
            intents.detect_intent("cómo voy con el presupuesto de comida"), "check_budget"
        )

    def test_add_savings_goal(self) -> None:
        self.assertEqual(
            intents.detect_intent("crea una meta de ahorro: viaje, 1000"), "add_savings_goal"
        )

    def test_add_to_savings(self) -> None:
        self.assertEqual(
            intents.detect_intent("agrega a mi ahorro viaje: 100"), "add_to_savings"
        )

    def test_savings_progress(self) -> None:
        self.assertEqual(
            intents.detect_intent("progreso de mi ahorro viaje"), "savings_progress"
        )
        self.assertEqual(
            intents.detect_intent("cómo va mi ahorro viaje"), "savings_progress"
        )

    def test_random_finance_tip(self) -> None:
        self.assertEqual(intents.detect_intent("consejo financiero"), "random_finance_tip")
        self.assertEqual(intents.detect_intent("dame un tip de dinero"), "random_finance_tip")

    def test_help(self) -> None:
        self.assertEqual(intents.detect_intent("ayuda"), "help")

    def test_greeting(self) -> None:
        self.assertEqual(intents.detect_intent("hola"), "greeting")

    def test_nonsense_returns_none(self) -> None:
        self.assertIsNone(intents.detect_intent("asdkjqwoe zzz plok"))

    def test_empty_string_returns_none(self) -> None:
        self.assertIsNone(intents.detect_intent(""))
        self.assertIsNone(intents.detect_intent("   "))


if __name__ == "__main__":
    unittest.main()
