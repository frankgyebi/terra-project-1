"""Dark desktop interface for the advanced scientific calculator."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox, ttk

from .calculator import CalculationError, ScientificCalculator
from .history import CalculationHistory, HistoryStorageError


BG = "#11161D"
PANEL = "#1A212B"
PANEL_ALT = "#222B37"
ACCENT = "#4D9CFF"
ACCENT_HOVER = "#6AAEFF"
TEXT = "#F4F7FB"
MUTED = "#8995A5"
OPERATOR = "#293748"
DANGER = "#783D49"


class RoundedButton(tk.Canvas):
    """A compact canvas button with a rounded shape and hover feedback."""

    def __init__(
        self,
        master: tk.Misc,
        text: str,
        command: Callable[[], None],
        *,
        background: str = PANEL_ALT,
        foreground: str = TEXT,
        hover: str = "#303D4D",
        font: tuple[str, int, str] = ("Segoe UI", 13, "normal"),
        height: int = 44,
    ) -> None:
        super().__init__(
            master,
            height=height,
            background=master.cget("background"),
            highlightthickness=0,
            borderwidth=0,
            cursor="hand2",
        )
        self.label = text
        self.command = command
        self.base_color = background
        self.hover_color = hover
        self.foreground = foreground
        self.font = font
        self._hovering = False
        self.bind("<Configure>", self._draw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _draw(self, _event: tk.Event | None = None) -> None:
        self.delete("all")
        width = max(self.winfo_width(), 2)
        height = max(self.winfo_height(), 2)
        radius = min(11, height // 2, width // 4)
        points = [
            radius, 0, width - radius, 0, width, 0, width, radius,
            width, height - radius, width, height, width - radius, height,
            radius, height, 0, height, 0, height - radius, 0, radius, 0, 0,
        ]
        self.create_polygon(
            points,
            smooth=True,
            splinesteps=12,
            fill=self.hover_color if self._hovering else self.base_color,
            outline="",
        )
        self.create_text(
            width / 2,
            height / 2,
            text=self.label,
            fill=self.foreground,
            font=self.font,
        )

    def _on_enter(self, _event: tk.Event) -> None:
        self._hovering = True
        self._draw()

    def _on_leave(self, _event: tk.Event) -> None:
        self._hovering = False
        self._draw()

    def _on_click(self, _event: tk.Event) -> None:
        self.command()


class CalculatorApp:
    """Owns calculator state, history, and all Tk widgets."""

    def __init__(
        self,
        root: tk.Tk,
        calculator: ScientificCalculator | None = None,
        history: CalculationHistory | None = None,
    ) -> None:
        self.root = root
        self.calculator = calculator or ScientificCalculator()
        self.history = history or CalculationHistory()
        self.expression = ""
        self.just_evaluated = False
        self.expression_var = tk.StringVar(value="Ready")
        self.result_var = tk.StringVar(value="0")
        self.angle_var = tk.StringVar(value=self.calculator.angle_mode)
        self._build_window()
        self._build_layout()
        self._bind_keyboard()
        self._refresh_history()

    def _build_window(self) -> None:
        self.root.title("Advanced Scientific Calculator")
        self.root.configure(background=BG)
        self.root.geometry("1120x760")
        self.root.minsize(850, 620)
        self.root.option_add("*Font", "Segoe UI 10")
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "History.Vertical.TScrollbar",
            background=PANEL_ALT,
            troughcolor=PANEL,
            bordercolor=PANEL,
            arrowcolor=MUTED,
        )

    def _build_layout(self) -> None:
        shell = tk.Frame(self.root, background=BG, padx=24, pady=20)
        shell.pack(fill="both", expand=True)
        shell.grid_columnconfigure(0, weight=1)
        shell.grid_columnconfigure(1, weight=0, minsize=265)
        shell.grid_rowconfigure(1, weight=1)

        header = tk.Frame(shell, background=BG)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 18))
        title_block = tk.Frame(header, background=BG)
        title_block.pack(side="left", fill="y")
        tk.Label(
            title_block,
            text="SCIENTIFIC CALCULATOR",
            background=BG,
            foreground=TEXT,
            font=("Segoe UI", 17, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_block,
            text="Precision for every calculation",
            background=BG,
            foreground=MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))

        settings = tk.Frame(header, background=BG)
        settings.pack(side="right", anchor="e")
        tk.Label(
            settings,
            text="ANGLE",
            background=BG,
            foreground=MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="left", padx=(0, 8))
        self.angle_button = RoundedButton(
            settings,
            self.angle_var.get(),
            self._toggle_angle_mode,
            background=OPERATOR,
            hover="#34465B",
            foreground=ACCENT_HOVER,
            font=("Segoe UI", 10, "bold"),
            height=36,
        )
        self.angle_button.configure(width=72)
        self.angle_button.pack(side="left")

        calculator_panel = tk.Frame(
            shell, background=PANEL, padx=18, pady=16, highlightthickness=1,
            highlightbackground="#26313E",
        )
        calculator_panel.grid(row=1, column=0, sticky="nsew", padx=(0, 16))
        calculator_panel.grid_columnconfigure(0, weight=1)
        calculator_panel.grid_rowconfigure(2, weight=1)

        display = tk.Frame(calculator_panel, background="#141A22", padx=20, pady=15)
        display.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        tk.Label(
            display,
            textvariable=self.expression_var,
            background="#141A22",
            foreground=MUTED,
            anchor="e",
            font=("Segoe UI", 11),
        ).pack(fill="x")
        tk.Label(
            display,
            textvariable=self.result_var,
            background="#141A22",
            foreground=TEXT,
            anchor="e",
            font=("Segoe UI", 34, "bold"),
        ).pack(fill="x", pady=(4, 0))

        science_panel = tk.Frame(calculator_panel, background=PANEL)
        science_panel.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        science_buttons = [
            ("sin", "sin("), ("cos", "cos("), ("tan", "tan("),
            ("sin⁻¹", "asin("), ("cos⁻¹", "acos("), ("tan⁻¹", "atan("),
            ("√", "sqrt("), ("∛", "cbrt("), ("x²", "**2"),
            ("xʸ", "**"), ("n!", "factorial"), ("ln", "ln("),
            ("log", "log("), ("eˣ", "exp("), ("π", "pi"),
            ("e", "e"), ("(", "("), (")", ")"),
        ]
        for column in range(6):
            science_panel.grid_columnconfigure(column, weight=1, uniform="science")
        for index, (label, token) in enumerate(science_buttons):
            button = RoundedButton(
                science_panel,
                label,
                lambda value=token: self._handle_key(value),
                background=OPERATOR,
                hover="#34465B",
                foreground="#DCE8F7",
                font=("Segoe UI", 11, "normal"),
                height=38,
            )
            button.grid(
                row=index // 6,
                column=index % 6,
                sticky="ew",
                padx=3,
                pady=3,
            )

        keypad = tk.Frame(calculator_panel, background=PANEL)
        keypad.grid(row=2, column=0, sticky="nsew")
        for column in range(5):
            keypad.grid_columnconfigure(column, weight=1, uniform="keypad")
        for row in range(5):
            keypad.grid_rowconfigure(row, weight=1, uniform="keyrow")

        keys = [
            [("⌫", "backspace", "utility"), ("C", "clear", "danger"),
             ("%", "percent", "operator"), ("mod", "%", "operator"),
             ("÷", "/", "operator")],
            [("7", "7", "number"), ("8", "8", "number"),
             ("9", "9", "number"), ("(", "(", "operator"),
             ("×", "*", "operator")],
            [("4", "4", "number"), ("5", "5", "number"),
             ("6", "6", "number"), (")", ")", "operator"),
             ("−", "-", "operator")],
            [("1", "1", "number"), ("2", "2", "number"),
             ("3", "3", "number"), ("±", "sign", "operator"),
             ("+", "+", "operator")],
            [("0", "0", "number"), (".", ".", "number"),
             ("Ans", "ans", "operator"), ("=", "equals", "equals")],
        ]
        for row_index, row in enumerate(keys):
            for column_index, (label, action, kind) in enumerate(row):
                if label == "=":
                    columnspan = 2
                else:
                    columnspan = 1
                style_options = {
                    "number": (PANEL_ALT, TEXT, "#303C4B"),
                    "operator": (OPERATOR, "#DCE8F7", "#34465B"),
                    "utility": (PANEL_ALT, MUTED, "#303C4B"),
                    "danger": (DANGER, "#FFDCE1", "#914B59"),
                    "equals": (ACCENT, "#FFFFFF", ACCENT_HOVER),
                }
                background, foreground, hover = style_options[kind]
                button = RoundedButton(
                    keypad,
                    label,
                    lambda value=action: self._handle_key(value),
                    background=background,
                    foreground=foreground,
                    hover=hover,
                    font=("Segoe UI", 14, "bold" if kind == "equals" else "normal"),
                    height=48,
                )
                button.grid(
                    row=row_index,
                    column=column_index,
                    columnspan=columnspan,
                    sticky="nsew",
                    padx=4,
                    pady=4,
                )

        self._build_history_panel(shell)

    def _build_history_panel(self, shell: tk.Frame) -> None:
        panel = tk.Frame(
            shell,
            background=PANEL,
            padx=14,
            pady=16,
            highlightthickness=1,
            highlightbackground="#26313E",
        )
        panel.grid(row=1, column=1, sticky="nsew")
        panel.grid_rowconfigure(1, weight=1)
        panel.grid_columnconfigure(0, weight=1)

        header = tk.Frame(panel, background=PANEL)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        tk.Label(
            header,
            text="History",
            background=PANEL,
            foreground=TEXT,
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left")
        clear_button = RoundedButton(
            header,
            "Clear",
            self._clear_history,
            background=PANEL_ALT,
            foreground=MUTED,
            hover="#35404E",
            font=("Segoe UI", 9, "normal"),
            height=30,
        )
        clear_button.configure(width=58)
        clear_button.pack(side="right")

        list_container = tk.Frame(panel, background=PANEL)
        list_container.grid(row=1, column=0, sticky="nsew")
        list_container.grid_rowconfigure(0, weight=1)
        list_container.grid_columnconfigure(0, weight=1)
        self.history_list = tk.Listbox(
            list_container,
            background=PANEL,
            foreground=TEXT,
            selectbackground=OPERATOR,
            selectforeground=TEXT,
            borderwidth=0,
            highlightthickness=0,
            activestyle="none",
            font=("Segoe UI", 10),
            relief="flat",
            spacing1=5,
            spacing3=10,
        )
        self.history_list.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            list_container,
            orient="vertical",
            command=self.history_list.yview,
            style="History.Vertical.TScrollbar",
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.history_list.configure(yscrollcommand=scrollbar.set)
        self.history_list.bind("<Double-Button-1>", self._load_selected_history)

        tk.Label(
            panel,
            text="Double-click an entry to reuse it",
            background=PANEL,
            foreground=MUTED,
            font=("Segoe UI", 8),
            anchor="w",
        ).grid(row=2, column=0, sticky="ew", pady=(12, 0))

    def _bind_keyboard(self) -> None:
        self.root.bind("<Key>", self._on_keypress)
        self.root.bind("<Return>", lambda _event: self._calculate())
        self.root.bind("<KP_Enter>", lambda _event: self._calculate())
        self.root.bind("<BackSpace>", lambda _event: self._handle_key("backspace"))
        self.root.bind("<Escape>", lambda _event: self._handle_key("clear"))

    def _on_keypress(self, event: tk.Event) -> None:
        character = event.char
        if character and character in "0123456789.+-*/()%":
            self._insert(character)
        elif character == "^":
            self._insert("**")

    def _toggle_angle_mode(self) -> None:
        self.calculator.angle_mode = "RAD" if self.calculator.angle_mode == "DEG" else "DEG"
        self.angle_var.set(self.calculator.angle_mode)
        self.angle_button.label = self.calculator.angle_mode
        self.angle_button._draw()

    def _handle_key(self, action: str) -> None:
        if action == "clear":
            self.expression = ""
            self.expression_var.set("Ready")
            self.result_var.set("0")
            self.just_evaluated = False
        elif action == "backspace":
            self._backspace()
        elif action == "sign":
            if self.expression:
                if self.expression.startswith("-(") and self.expression.endswith(")"):
                    self.expression = self.expression[2:-1]
                else:
                    self.expression = f"-({self.expression})"
                self._update_expression()
        elif action == "percent":
            self._apply_percent()
        elif action == "factorial":
            self._apply_factorial()
        elif action in {
            "sin(", "cos(", "tan(", "asin(", "acos(", "atan(",
            "sqrt(", "cbrt(", "ln(", "log(", "exp(",
        }:
            self._apply_function(action)
        elif action == "ans":
            self._insert("ans")
        elif action == "equals":
            self._calculate()
        else:
            self._insert(action)

    def _insert(self, token: str) -> None:
        if self.just_evaluated:
            if token not in {"+", "-", "*", "/", "%", "**"}:
                self.expression = ""
            self.just_evaluated = False
        self.expression += token
        self._update_expression()

    def _backspace(self) -> None:
        if self.just_evaluated:
            self.expression = self.result_var.get()
            self.just_evaluated = False
        self.expression = self.expression[:-1]
        self._update_expression()

    def _apply_percent(self) -> None:
        if self.just_evaluated:
            self.just_evaluated = False
        if self.expression:
            self.expression = f"percent({self.expression})"
            self._update_expression()

    def _apply_factorial(self) -> None:
        if self.just_evaluated:
            self.just_evaluated = False
        if self.expression:
            self.expression = f"factorial({self.expression})"
            self._update_expression()
        else:
            self._insert("factorial(")

    def _apply_function(self, function: str) -> None:
        stripped_expression = self.expression.rstrip()
        if stripped_expression and stripped_expression[-1] not in "+-*/%^(":
            self.expression = f"{function}{self.expression})"
            self.just_evaluated = False
            self._update_expression()
        else:
            self._insert(function)

    def _update_expression(self) -> None:
        self.expression_var.set(self.expression or "Ready")
        if not self.expression:
            self.result_var.set("0")

    def _calculate(self) -> None:
        if not self.expression.strip():
            return
        original_expression = self.expression
        try:
            result = self.calculator.evaluate(original_expression)
        except CalculationError as error:
            messagebox.showerror("Calculation error", str(error), parent=self.root)
            return

        result_text = self._format_result(result)
        self.expression_var.set(original_expression)
        self.result_var.set(result_text)
        self.expression = str(result)
        self.just_evaluated = True
        try:
            self.history.add(original_expression, result_text)
            self._refresh_history()
        except HistoryStorageError as error:
            messagebox.showerror("History error", str(error), parent=self.root)

    @staticmethod
    def _format_result(result: float | int) -> str:
        if isinstance(result, int):
            text = str(result)
            return text if len(text) <= 15 else f"{result:.12g}"
        return f"{result:.12g}"

    def _refresh_history(self) -> None:
        self.history_list.delete(0, tk.END)
        try:
            entries = self.history.load()
        except HistoryStorageError as error:
            messagebox.showerror("History error", str(error), parent=self.root)
            return
        for entry in entries:
            self.history_list.insert(
                tk.END,
                f"{entry['expression']}\n= {entry['result']}",
            )

    def _clear_history(self) -> None:
        try:
            self.history.clear()
            self._refresh_history()
        except HistoryStorageError as error:
            messagebox.showerror("History error", str(error), parent=self.root)

    def _load_selected_history(self, _event: tk.Event) -> None:
        selection = self.history_list.curselection()
        if not selection:
            return
        try:
            entry = self.history.load()[selection[0]]
        except (HistoryStorageError, IndexError) as error:
            messagebox.showerror("History error", str(error), parent=self.root)
            return
        self.expression = entry["expression"]
        self.expression_var.set(self.expression)
        self.result_var.set(entry["result"])
        self.just_evaluated = False
