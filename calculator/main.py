"""Application entry point: ``python -m calculator.main``."""

import tkinter as tk

from .interface import CalculatorApp


def main() -> None:
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
