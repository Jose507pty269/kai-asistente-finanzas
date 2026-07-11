"""
tests/test_tools.py
--------------------
Pruebas unitarias para tools.py: calculadora, gastos, presupuestos,
metas de ahorro y extracción de montos de texto libre.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import storage  # noqa: E402
import tools  # noqa: E402


class KaiTestCase(unittest.TestCase):
    """Clase base que aísla cada test con un finance.json temporal."""

    def setUp(self) -> None:
        import config

        self._original_data_file = config.DATA_FILE
        self._tmp_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), f"_test_finance_{id(self)}.json"
        )
        config.DATA_FILE = self._tmp_path
        storage.reset_cache()

    def tearDown(self) -> None:
        import config

        storage.reset_cache()
        config.DATA_FILE = self._original_data_file
        if os.path.exists(self._tmp_path):
            os.remove(self._tmp_path)


class TestCalculate(KaiTestCase):
    def test_addition(self) -> None:
        self.assertIn("8", tools.calculate("5 + 3"))

    def test_division_by_zero(self) -> None:
        result = tools.calculate("5 / 0")
        self.assertIn("división por cero", result.lower())

    def test_invalid_characters(self) -> None:
        result = tools.calculate("5 + import os")
        self.assertIn("no permitidos", result.lower())

    def test_empty_expression(self) -> None:
        result = tools.calculate("")
        self.assertIn("no recibí", result.lower())


class TestExpenses(KaiTestCase):
    def test_add_expense_success(self) -> None:
        result = tools.add_expense(50.0, "comida", "almuerzo")
        self.assertIn("registrado", result.lower())

    def test_add_expense_negative_amount_rejected(self) -> None:
        result = tools.add_expense(-10.0, "comida")
        self.assertIn("positivo", result.lower())

    def test_add_expense_zero_amount_rejected(self) -> None:
        result = tools.add_expense(0, "comida")
        self.assertIn("positivo", result.lower())

    def test_list_expenses_all(self) -> None:
        tools.add_expense(10, "comida")
        tools.add_expense(20, "transporte")
        result = tools.list_expenses()
        self.assertIn("comida", result)
        self.assertIn("transporte", result)

    def test_list_expenses_filtered_by_category(self) -> None:
        tools.add_expense(10, "comida")
        tools.add_expense(20, "transporte")
        result = tools.list_expenses("comida")
        self.assertIn("comida", result)
        self.assertNotIn("transporte", result)

    def test_list_expenses_empty(self) -> None:
        result = tools.list_expenses()
        self.assertIn("no hay gastos", result.lower())

    def test_expense_summary_ordering(self) -> None:
        tools.add_expense(10, "comida")
        tools.add_expense(50, "transporte")
        tools.add_expense(5, "comida")
        result = tools.expense_summary()
        lines = result.splitlines()
        # transporte (50) debe aparecer antes que comida (15)
        transporte_idx = next(i for i, l in enumerate(lines) if "transporte" in l)
        comida_idx = next(i for i, l in enumerate(lines) if "comida" in l)
        self.assertLess(transporte_idx, comida_idx)

    def test_expense_summary_empty(self) -> None:
        result = tools.expense_summary()
        self.assertIn("no hay gastos", result.lower())


class TestBudgets(KaiTestCase):
    def test_set_budget(self) -> None:
        result = tools.set_budget("comida", 300)
        self.assertIn("definido", result.lower())

    def test_set_budget_overwrites(self) -> None:
        tools.set_budget("comida", 300)
        tools.set_budget("comida", 500)
        data = storage.get_data()
        self.assertEqual(data["budgets"]["comida"], 500)

    def test_set_budget_negative_rejected(self) -> None:
        result = tools.set_budget("comida", -50)
        self.assertIn("positivo", result.lower())

    def test_check_budget_within_limit(self) -> None:
        tools.set_budget("comida", 300)
        tools.add_expense(100, "comida")
        result = tools.check_budget("comida")
        self.assertIn("vas bien", result.lower())

    def test_check_budget_exceeded(self) -> None:
        tools.set_budget("comida", 100)
        tools.add_expense(150, "comida")
        result = tools.check_budget("comida")
        self.assertIn("excediste", result.lower())

    def test_check_budget_not_defined(self) -> None:
        result = tools.check_budget("ocio")
        self.assertIn("no definiste", result.lower())


class TestSavingsGoals(KaiTestCase):
    def test_add_savings_goal(self) -> None:
        result = tools.add_savings_goal("viaje", 1000)
        self.assertIn("creada", result.lower())

    def test_add_to_savings(self) -> None:
        tools.add_savings_goal("viaje", 1000)
        result = tools.add_to_savings("viaje", 100)
        self.assertIn("100.00", result)

    def test_add_to_savings_nonexistent_goal(self) -> None:
        result = tools.add_to_savings("inexistente", 100)
        self.assertIn("no existe", result.lower())

    def test_savings_progress(self) -> None:
        tools.add_savings_goal("viaje", 1000)
        tools.add_to_savings("viaje", 250)
        result = tools.savings_progress("viaje")
        self.assertIn("25.0%", result)
        self.assertIn("750.00", result)

    def test_savings_progress_nonexistent_goal(self) -> None:
        result = tools.savings_progress("inexistente")
        self.assertIn("no existe", result.lower())

    def test_add_savings_goal_negative_target_rejected(self) -> None:
        result = tools.add_savings_goal("viaje", -1000)
        self.assertIn("positivo", result.lower())


class TestAmountParsing(KaiTestCase):
    """Casos de extracción de montos desde texto libre: el punto más
    frágil de este tipo de parser basado en reglas."""

    def test_parse_amount_plain_integer(self) -> None:
        self.assertEqual(tools.parse_amount("50"), 50.0)

    def test_parse_amount_with_dot_decimal(self) -> None:
        self.assertEqual(tools.parse_amount("50.5"), 50.5)

    def test_parse_amount_with_comma_decimal(self) -> None:
        self.assertEqual(tools.parse_amount("50,5"), 50.5)

    def test_parse_amount_with_currency_symbol(self) -> None:
        self.assertEqual(tools.parse_amount("$50"), 50.0)

    def test_parse_amount_with_thousands_separator(self) -> None:
        self.assertEqual(tools.parse_amount("1,234.56"), 1234.56)

    def test_extract_amount_from_sentence(self) -> None:
        self.assertEqual(tools.extract_amount("registra un gasto de 45.50 en comida"), 45.50)

    def test_extract_amount_returns_none_when_absent(self) -> None:
        self.assertIsNone(tools.extract_amount("no hay ningún número acá"))

    # --- Test de regresión ---
    # Bug encontrado durante la validación end-to-end: un monto con
    # símbolo de moneda pegado y coma decimal latina (ej. "$45,50")
    # se interpretaba mal porque la coma se confundía con separador de
    # miles. Se corrigió parse_amount para distinguir coma decimal de
    # coma de miles según la cantidad de dígitos que la siguen.
    def test_regression_currency_symbol_with_comma_decimal(self) -> None:
        self.assertEqual(tools.parse_amount("$45,50"), 45.50)

    def test_regression_extract_amount_currency_comma_decimal_in_sentence(self) -> None:
        amount = tools.extract_amount("gasté $45,50 en el almuerzo")
        self.assertEqual(amount, 45.50)


if __name__ == "__main__":
    unittest.main()
