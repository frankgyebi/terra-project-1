"""Safe scientific expression evaluation for the calculator."""

from __future__ import annotations

import ast
import math
import operator
from collections.abc import Callable


class CalculationError(ValueError):
    """Raised when an expression is invalid or cannot be evaluated."""


class ScientificCalculator:
    """Evaluate a deliberately limited set of mathematical expressions."""

    _binary_operators: dict[type[ast.operator], Callable[[float, float], float]] = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }
    _unary_operators: dict[type[ast.unaryop], Callable[[float], float]] = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def __init__(self) -> None:
        self.angle_mode = "DEG"
        self.last_answer = 0.0

    def evaluate(self, expression: str) -> float | int:
        """Evaluate expression text without executing arbitrary Python code."""
        try:
            tree = ast.parse(expression.replace("^", "**"), mode="eval")
            value = self._evaluate_node(tree.body)
        except (SyntaxError, ArithmeticError, OverflowError, TypeError, ValueError) as error:
            if isinstance(error, CalculationError):
                raise
            raise CalculationError(str(error) or "Invalid expression") from error

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise CalculationError("The result must be a real number")
        try:
            is_finite = math.isfinite(value)
        except OverflowError as error:
            raise CalculationError("The result is outside the supported numeric range") from error
        if not is_finite:
            raise CalculationError("The result is outside the supported numeric range")
        self.last_answer = value
        return value

    def _functions(self) -> dict[str, Callable[..., float | int]]:
        to_radians = math.radians if self.angle_mode == "DEG" else float
        from_radians = math.degrees if self.angle_mode == "DEG" else float
        return {
            "sin": lambda value: math.sin(to_radians(value)),
            "cos": lambda value: math.cos(to_radians(value)),
            "tan": lambda value: math.tan(to_radians(value)),
            "asin": lambda value: from_radians(math.asin(value)),
            "acos": lambda value: from_radians(math.acos(value)),
            "atan": lambda value: from_radians(math.atan(value)),
            "sqrt": math.sqrt,
            "cbrt": math.cbrt,
            "ln": math.log,
            "log": math.log10,
            "exp": math.exp,
            "abs": abs,
            "percent": lambda value: value / 100,
            "factorial": self._factorial,
        }

    @staticmethod
    def _factorial(value: float | int) -> int:
        if not isinstance(value, int) or value < 0:
            raise CalculationError("Factorial requires a non-negative integer")
        if value > 170:
            raise CalculationError("Factorial is limited to 170")
        return math.factorial(value)

    def _evaluate_node(self, node: ast.expr) -> float | int:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            if isinstance(node.value, bool):
                raise CalculationError("Boolean values are not supported")
            return node.value

        if isinstance(node, ast.Name):
            constants = {
                "pi": math.pi,
                "e": math.e,
                "ans": self.last_answer,
            }
            if node.id in constants:
                return constants[node.id]
            raise CalculationError(f"Unknown value: {node.id}")

        if isinstance(node, ast.BinOp) and type(node.op) in self._binary_operators:
            left = self._evaluate_node(node.left)
            right = self._evaluate_node(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 10_000:
                raise CalculationError("Exponent is too large")
            result = self._binary_operators[type(node.op)](left, right)
            if isinstance(result, complex):
                raise CalculationError("Complex results are not supported")
            return result

        if isinstance(node, ast.UnaryOp) and type(node.op) in self._unary_operators:
            return self._unary_operators[type(node.op)](self._evaluate_node(node.operand))

        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and not node.keywords
        ):
            functions = self._functions()
            function = functions.get(node.func.id)
            if function is None:
                raise CalculationError(f"Unknown function: {node.func.id}")
            if len(node.args) != 1:
                raise CalculationError(f"{node.func.id} expects one argument")
            return function(self._evaluate_node(node.args[0]))

        raise CalculationError("Unsupported expression")
