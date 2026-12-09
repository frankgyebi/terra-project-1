"""Focused tests for scientific calculations and persistent history."""

import tempfile
import unittest
from pathlib import Path

from calculator import (
    CalculationError,
    CalculationHistory,
    ScientificCalculator,
)


class ScientificCalculatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.calculator = ScientificCalculator()

    def test_evaluates_precedence_modulus_and_power(self) -> None:
        self.assertEqual(self.calculator.evaluate("2 + 3 * 4"), 14)
        self.assertEqual(self.calculator.evaluate("17 % 5"), 2)
        self.assertEqual(self.calculator.evaluate("2^3"), 8)

    def test_evaluates_scientific_functions_and_percent(self) -> None:
        self.assertAlmostEqual(self.calculator.evaluate("sin(30)"), 0.5)
        self.assertEqual(
            self.calculator.evaluate(
                "sqrt(81) + cbrt(27) + ln(e) + log(100) + "
                "exp(0) + factorial(5) + percent(50)"
            ),
            136.5,
        )

    def test_angle_mode_and_answer_constant(self) -> None:
        self.calculator.angle_mode = "RAD"
        self.assertAlmostEqual(self.calculator.evaluate("sin(pi / 2)"), 1)
        self.assertAlmostEqual(self.calculator.evaluate("ans + 1"), 2)
        self.calculator.angle_mode = "DEG"
        self.assertAlmostEqual(self.calculator.evaluate("asin(1)"), 90)

    def test_rejects_invalid_and_unsafe_expressions(self) -> None:
        for expression in (
            "sqrt(-1)",
            "factorial(2.5)",
            "1 / 0",
            "__import__('os').system('echo unsafe')",
            "2 ** 10001",
            "9 ** 2000",
        ):
            with self.subTest(expression=expression):
                with self.assertRaises(CalculationError):
                    self.calculator.evaluate(expression)


class CalculationHistoryTests(unittest.TestCase):
    def test_add_load_and_clear(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            history = CalculationHistory(Path(directory) / "history.json")
            added = history.add("2 + 2", "4")
            self.assertEqual(history.load(), [added])
            self.assertTrue(added["timestamp"])
            history.clear()
            self.assertEqual(history.load(), [])


if __name__ == "__main__":
    unittest.main()
