"""
tests/test_agent.py
--------------------
Pruebas para Agent: sobre todo la extracción de slots (monto,
categoría, descripción / nombre) desde texto libre, incluyendo el
caso de regresión donde el monto usa coma decimal y por lo tanto
comparte el mismo caracter que separa los campos.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import storage  # noqa: E402
from agent import Agent  # noqa: E402


class AgentTestCase(unittest.TestCase):
    def setUp(self) -> None:
        import config

        self._original_data_file = config.DATA_FILE
        self._tmp_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), f"_test_agent_finance_{id(self)}.json"
        )
        config.DATA_FILE = self._tmp_path
        storage.reset_cache()
        self.agent = Agent()

    def tearDown(self) -> None:
        import config

        storage.reset_cache()
        config.DATA_FILE = self._original_data_file
        if os.path.exists(self._tmp_path):
            os.remove(self._tmp_path)


class TestExpenseSlotExtraction(AgentTestCase):
    def test_simple_case(self) -> None:
        amount, category, description = Agent._extract_expense_slots(
            "registra un gasto: 50, comida, almuerzo"
        )
        self.assertEqual(amount, 50.0)
        self.assertEqual(category, "comida")
        self.assertEqual(description, "almuerzo")

    def test_amount_with_dot_decimal(self) -> None:
        amount, category, description = Agent._extract_expense_slots(
            "registra un gasto: 20.50, transporte, taxi"
        )
        self.assertEqual(amount, 20.50)
        self.assertEqual(category, "transporte")

    # --- Caso de regresión ---
    # Bug: un monto con coma decimal latina (ej. "45,50") dentro del
    # formato 'monto, categoría, descripción' se confundía con el
    # separador de campos, partiendo el monto en dos pedazos y
    # corriendo el resto de los campos. Se corrigió aislando el token
    # de dinero ANTES de partir por comas.
    def test_regression_comma_decimal_amount_does_not_shift_fields(self) -> None:
        amount, category, description = Agent._extract_expense_slots(
            "registra un gasto: 45,50, comida, almuerzo"
        )
        self.assertEqual(amount, 45.50)
        self.assertEqual(category, "comida")
        self.assertEqual(description, "almuerzo")

    def test_regression_via_full_agent_handle(self) -> None:
        response = self.agent.handle("registra un gasto: 45,50, comida, almuerzo")
        self.assertIn("45.50", response)
        self.assertIn("comida", response)
        summary = self.agent.handle("gastos de comida")
        self.assertIn("comida", summary)
        self.assertNotIn("no hay gastos", summary.lower())


class TestSavingsGoalSlotExtraction(AgentTestCase):
    def test_simple_case(self) -> None:
        name, amount = Agent._extract_colon_pair("crea una meta de ahorro: viaje, 1000")
        self.assertEqual(name, "viaje")
        self.assertEqual(amount, 1000.0)

    def test_regression_comma_decimal_amount(self) -> None:
        name, amount = Agent._extract_colon_pair(
            "crea una meta de ahorro: viaje, 1000,50"
        )
        self.assertEqual(name, "viaje")
        self.assertEqual(amount, 1000.50)


if __name__ == "__main__":
    unittest.main()
