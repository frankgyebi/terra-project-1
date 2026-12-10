# Advanced Scientific Calculator

A desktop calculator for everyday arithmetic and scientific work. It combines a clean dark-themed interface with a careful expression evaluator, so you can work with familiar calculator functions without handing input over to Python’s general-purpose code execution.

## What you can do

- Work with addition, subtraction, multiplication, division, modulus, and powers.
- Use trigonometric and inverse trigonometric functions.
- Calculate square roots, cube roots, logarithms, exponentials, and factorials.
- Switch between degree and radian angle modes.
- Reuse the previous answer with `ans`.
- Browse saved calculations, double-click an entry to reuse it, or clear the history.
- Enter expressions with the on-screen keypad or your keyboard.

## Get started

You’ll need Python with Tkinter available. From the repository’s root directory, launch the app with:

```bash
python -m calculator.main
```

If Tkinter is not installed with your Python distribution, install the Tkinter package provided for your operating system and Python version.

## A few examples

Try entering these expressions:

```text
2 + 3 * 4
sqrt(81)
sin(30)
2^8
factorial(5)
ln(e)
ans + 10
```

Trigonometric functions use degrees by default. Change the **ANGLE** setting to **RAD** when you want radians. Use `^` or `**` for powers.

## Keyboard shortcuts

| Key | Action |
|---|---|
| `Enter` | Calculate |
| `Backspace` | Remove the last character |
| `Escape` | Clear the current expression |

You can also use the calculator’s on-screen buttons. Double-click a saved history item to bring its expression back to the display.

## Functions and values

| Expression | Meaning |
|---|---|
| `sin(x)`, `cos(x)`, `tan(x)` | Trigonometric functions |
| `asin(x)`, `acos(x)`, `atan(x)` | Inverse trigonometric functions |
| `sqrt(x)`, `cbrt(x)` | Square root and cube root |
| `ln(x)`, `log(x)` | Natural and base-10 logarithms |
| `exp(x)` | Exponential function |
| `factorial(x)` | Factorial of a non-negative integer (up to 170) |
| `percent(x)` | Convert a number to its percentage fraction; for example, `percent(50)` is `0.5` |
| `pi`, `e`, `ans` | Pi, Euler’s number, and the previous answer |

Functions take one argument, such as `sqrt(25)`. Use parentheses to make the order of operations clear.

## Calculation history

The app stores successful calculations locally in `calculator/history.json` and keeps up to the latest 100 entries. Use **Clear** in the history panel to remove saved entries.

## Run the tests

From the repository’s root directory:

```bash
python -m unittest calculator.test_calculator
```

The tests cover arithmetic, scientific functions, angle modes, previous-answer behavior, invalid expressions, and history storage.

## How it’s put together

- `calculator.py` contains the scientific expression evaluator.
- `interface.py` builds the Tkinter desktop interface.
- `history.py` reads and writes local calculation history.
- `main.py` starts the application.
- `test_calculator.py` contains the unit tests.

## Safety note

Expressions are parsed and evaluated using a limited set of supported math operations and functions. Arbitrary Python expressions are not part of the calculator’s input language.
