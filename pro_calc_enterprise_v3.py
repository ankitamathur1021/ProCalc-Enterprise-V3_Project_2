"""
PRO CALC SUITE
Professional all-in-one desktop calculator built with Python Tkinter.

Features
- Scientific calculator with safe expression evaluation and calculation history
- BMI calculator with category guidance
- Age calculator (years, months, days)
- Statistics calculator (mean, median, mode, variance, standard deviation, quartiles)
- Function graph plotter (Matplotlib optional)
- Loan EMI calculator with total interest and amortization summary
- Unit converter: length, weight, temperature, area, volume, speed and time

Run:
    python pro_calc_enterprise_v3.py

Optional graph support:
    pip install matplotlib
"""

import ast
import calendar
import math
import operator
import queue
import statistics
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from urllib.parse import quote
from urllib.request import urlopen
import webbrowser

APP_TITLE = "ProCalc Enterprise V3"
BG = "#101827"
PANEL = "#182438"
PANEL_ALT = "#1E2D44"
TEXT = "#EAF0F8"
MUTED = "#9FB0C7"
ACCENT = "#38BDF8"
ACCENT_DARK = "#0EA5E9"
GREEN = "#34D399"
RED = "#FB7185"
INPUT_BG = "#0D1726"
_CURRENCY_CODES = (
    "AED", "ARS", "AUD", "BDT", "BHD", "BRL", "CAD", "CHF", "CLP", "CNY",
    "COP", "CZK", "DKK", "EGP", "EUR", "GBP", "HKD", "HUF", "IDR", "ILS",
    "INR", "JPY", "KES", "KRW", "KWD", "LKR", "MAD", "MXN", "MYR", "NGN",
    "NOK", "NPR", "NZD", "PHP", "PKR", "PLN", "QAR", "RON", "RUB", "SAR",
    "SEK", "SGD", "THB", "TRY", "TWD", "TZS", "UAH", "USD", "VND", "ZAR",
)
_LOAN_RATE_PRESETS = {
    "Home Loan": {
        "rate": "7.10", "updated": "October 2026",
        "url": "https://www.bankbazaar.com/home-loan-interest-rate.html",
    },
    "Personal Loan": {
        "rate": "8.75", "updated": "4 August 2026",
        "url": "https://www.bankbazaar.com/personal-loan-interest-rate.html",
    },
    "Car Loan": {
        "rate": "7.45", "updated": "17 December 2026",
        "url": "https://www.bankbazaar.com/car-loan-interest-rate.html",
    },
    "Education Loan": {
        "rate": "6.85", "updated": "17 December 2026",
        "url": "https://www.bankbazaar.com/education-loan-interest-rate.html",
    },
}
_LOAN_TENURE_PRESETS = {
    "Home Loan": ("5", "10", "15", "20", "25", "30"),
    "Personal Loan": ("1", "2", "3", "4", "5", "6"),
    "Car Loan": ("1", "2", "3", "4", "5", "6", "7", "8"),
    "Education Loan": ("1", "2", "3", "5", "7", "10", "12", "15"),
}
_LOAN_DEFAULT_TENURES = {
    "Home Loan": "5", "Personal Loan": "3",
    "Car Loan": "5", "Education Loan": "5",
}

# -------------------- Safe scientific expression evaluator --------------------

_ALLOWED_BINOPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
}
_ALLOWED_UNARYOPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_FUNCTIONS = {
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
    "log": math.log10, "ln": math.log, "exp": math.exp,
    "abs": abs, "floor": math.floor, "ceil": math.ceil,
    "factorial": math.factorial, "degrees": math.degrees,
    "radians": math.radians,
}
_CONSTANTS = {"pi": math.pi, "e": math.e, "tau": math.tau}


def safe_eval(expression):
    """Evaluate a restricted mathematical expression; no arbitrary Python execution."""
    expression = expression.replace("×", "*").replace("÷", "/").replace("^", "**")
    expression = expression.replace("π", "pi").replace("√", "sqrt")
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name):
            if node.id in _CONSTANTS:
                return _CONSTANTS[node.id]
            raise ValueError(f"Unknown value: {node.id}")
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent is too large")
            return _ALLOWED_BINOPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS:
            return _ALLOWED_UNARYOPS[type(node.op)](visit(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            if name not in _FUNCTIONS or node.keywords or len(node.args) != 1:
                raise ValueError("Unsupported function")
            return _FUNCTIONS[name](visit(node.args[0]))
        raise ValueError("Invalid expression")

    result = visit(tree)
    if isinstance(result, complex) or not math.isfinite(float(result)):
        raise ValueError("Result is not a finite real number")
    return result


def fmt(value, digits=8):
    if isinstance(value, int):
        return str(value)
    return f"{value:.{digits}g}"


def _validate_graph_expression(node, functions):
    if isinstance(node, ast.Expression):
        _validate_graph_expression(node.body, functions)
    elif isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("Only numeric constants are supported.")
    elif isinstance(node, ast.Name):
        if node.id not in {"x", "pi", "e", "tau"}:
            raise ValueError(f"Unknown graph value: {node.id}")
    elif isinstance(node, ast.BinOp) and type(node.op) in {
        ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Pow, ast.Mod,
    }:
        _validate_graph_expression(node.left, functions)
        _validate_graph_expression(node.right, functions)
    elif isinstance(node, ast.UnaryOp) and type(node.op) in {ast.UAdd, ast.USub}:
        _validate_graph_expression(node.operand, functions)
    elif isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in functions or node.keywords:
            raise ValueError("Use an approved math function.")
        expected_args = 2 if node.func.id in {
            "atan2", "hypot", "minimum", "maximum", "min", "max", "pow",
        } else 3 if node.func.id == "clip" else 1
        if len(node.args) != expected_args:
            raise ValueError(f"{node.func.id}() requires {expected_args} argument(s).")
        for argument in node.args:
            _validate_graph_expression(argument, functions)
    else:
        raise ValueError("Graph expression contains unsupported syntax.")


def _evaluate_graph_expression(expression, x, np):
    functions = {
        "sin": np.sin, "cos": np.cos, "tan": np.tan,
        "asin": np.arcsin, "acos": np.arccos, "atan": np.arctan,
        "arcsin": np.arcsin, "arccos": np.arccos, "arctan": np.arctan,
        "sinh": np.sinh, "cosh": np.cosh, "tanh": np.tanh,
        "asinh": np.arcsinh, "acosh": np.arccosh, "atanh": np.arctanh,
        "arcsinh": np.arcsinh, "arccosh": np.arccosh, "arctanh": np.arctanh,
        "sqrt": np.sqrt, "log": np.log, "ln": np.log, "log10": np.log10,
        "log2": np.log2, "log1p": np.log1p, "exp": np.exp, "expm1": np.expm1,
        "abs": np.abs, "floor": np.floor, "ceil": np.ceil, "round": np.round,
        "sign": np.sign, "sinc": np.sinc, "degrees": np.degrees,
        "radians": np.radians,
        "atan2": np.arctan2, "hypot": np.hypot, "minimum": np.minimum,
        "maximum": np.maximum, "min": np.minimum, "max": np.maximum,
        "pow": np.power, "clip": np.clip,
        "sec": lambda value: 1 / np.cos(value),
        "csc": lambda value: 1 / np.sin(value),
        "cot": lambda value: 1 / np.tan(value),
    }
    tree = ast.parse(expression, mode="eval")
    if len(list(ast.walk(tree))) > 100:
        raise ValueError("Graph expression is too complex.")
    _validate_graph_expression(tree, functions)
    namespace = {
        **functions, "x": x, "pi": np.pi, "e": np.e, "tau": 2 * np.pi,
    }
    with np.errstate(all="ignore"):
        result = eval(compile(tree, "<graph>", "eval"),
                      {"__builtins__": {}}, namespace)
    values = np.asarray(result, dtype=float)
    values = np.array(np.broadcast_to(values, x.shape), dtype=float, copy=True)
    values[~np.isfinite(values)] = np.nan
    return values


# -------------------- Main application --------------------

class ProCalcApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1120x760")
        self.minsize(940, 650)
        self.configure(bg=BG)
        self.history = []
        self._configure_style()
        self._build_shell()

    def _configure_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", font=("Segoe UI", 10))
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("Muted.TLabel", background=BG, foreground=MUTED)
        style.configure("Panel.TLabel", background=PANEL, foreground=TEXT)
        style.configure("Title.TLabel", background=BG, foreground=TEXT,
                        font=("Segoe UI Semibold", 23))
        style.configure("Sub.TLabel", background=BG, foreground=MUTED,
                        font=("Segoe UI", 10))
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL_ALT, foreground=MUTED,
                        padding=(8, 9), font=("Segoe UI Semibold", 9))
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT_DARK), ("active", ACCENT)],
                  foreground=[("selected", "#FFFFFF"), ("active", "#FFFFFF")],
                  padding=[("selected", (8, 9))])
        style.layout("TNotebook.Tab", [
            ("Notebook.tab", {"sticky": "nswe", "children": [
                ("Notebook.padding", {"side": "top", "sticky": "nswe", "children": [
                    ("Notebook.label", {"side": "top", "sticky": ""})
                ]})
            ]})
        ])
        style.configure("TEntry", fieldbackground=INPUT_BG, foreground=TEXT,
                        insertcolor=TEXT, padding=9)
        style.map("TEntry", fieldbackground=[("readonly", INPUT_BG)],
                  foreground=[("readonly", TEXT)])
        style.configure("TCombobox", fieldbackground=INPUT_BG, foreground=TEXT,
                        padding=7)
        style.map("TCombobox", fieldbackground=[("readonly", INPUT_BG)],
                  foreground=[("readonly", TEXT)])
        style.configure("Accent.TButton", background=ACCENT_DARK, foreground="white",
                        padding=(13, 9), borderwidth=0, font=("Segoe UI Semibold", 10))
        style.map("Accent.TButton", background=[("active", ACCENT)])
        style.configure("Soft.TButton", background=PANEL_ALT, foreground=TEXT,
                        padding=(12, 8), borderwidth=0)
        style.map("Soft.TButton", background=[("active", PANEL_ALT)])

    def _build_shell(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 14))
        left = tk.Frame(header, bg=BG)
        left.pack(side="left", fill="x", expand=True)
        tk.Label(left, text="PROCALC", bg=BG, fg=ACCENT,
                 font=("Segoe UI Semibold", 10)).pack(anchor="w")
        ttk.Label(left, text="All-in-One Calculator", style="Title.TLabel").pack(anchor="w")
        ttk.Label(left, text="A practical toolkit for calculations, analysis and planning",
                  style="Sub.TLabel").pack(anchor="w", pady=(2, 0))
        tk.Label(header, text="DESKTOP EDITION  •  PYTHON", bg=PANEL_ALT, fg=MUTED,
                 font=("Segoe UI Semibold", 9), padx=13, pady=9).pack(side="right", pady=8)
        tk.Button(header, text=self._theme_mode_label(), command=self._toggle_theme,
                  bg=PANEL_ALT, fg=TEXT, activebackground=ACCENT_DARK,
                  activeforeground="#FFFFFF", relief="flat", padx=12, pady=8
                  ).pack(side="right", padx=(0, 10), pady=8)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=24, pady=(0, 22))
        self._build_scientific_tab()
        self._build_bmi_tab()
        self._build_age_tab()
        self._build_statistics_tab()
        self._build_graph_tab()
        self._build_emi_tab()
        self._build_converter_tab()

    def _tab(self, name):
        frame = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(frame, text=name)
        return frame

    def _section_title(self, parent, title, subtitle=None):
        ttk.Label(parent, text=title, font=("Segoe UI Semibold", 17),
                  background=BG, foreground=TEXT).pack(anchor="w")
        if subtitle:
            ttk.Label(parent, text=subtitle, style="Sub.TLabel").pack(anchor="w", pady=(3, 15))
        else:
            ttk.Label(parent, text="", style="Sub.TLabel").pack(anchor="w", pady=(0, 10))

    def _result_card(self, parent, title="RESULT"):
        card = tk.Frame(parent, bg=PANEL, padx=18, pady=15)
        tk.Label(card, text=title, bg=PANEL, fg=MUTED,
                 font=("Segoe UI Semibold", 9)).pack(anchor="w")
        value = tk.Label(card, text="—", bg=PANEL, fg=GREEN,
                         font=("Segoe UI Semibold", 23))
        value.pack(anchor="w", pady=(5, 0))
        return card, value

    def _entry_row(self, parent, label, variable=None, width=24):
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", pady=7)
        tk.Label(row, text=label, bg=BG, fg=MUTED, width=19,
                 anchor="w").pack(side="left")
        entry = ttk.Entry(row, textvariable=variable, width=width)
        entry.pack(side="left", fill="x", expand=True)
        return entry

    def _show_error(self, exc):
        messagebox.showerror("Unable to calculate", str(exc), parent=self)

    # -------------------- Scientific calculator --------------------

    def _build_scientific_tab(self):
        tab = self._tab("Scientific")
        self._section_title(tab, "Scientific Calculator",
                            "Standard arithmetic, scientific functions and calculation history. Trigonometry uses radians.")
        body = tk.Frame(tab, bg=BG)
        body.pack(fill="both", expand=True)
        main = tk.Frame(body, bg=BG)
        main.pack(side="left", fill="both", expand=True, padx=(0, 18))
        side = tk.Frame(body, bg=PANEL, padx=14, pady=14, width=250)
        side.pack(side="right", fill="y")
        side.pack_propagate(False)

        self.calc_var = tk.StringVar()
        display = ttk.Entry(main, textvariable=self.calc_var, font=("Segoe UI", 23),
                            justify="right")
        self.calc_display = display
        display.pack(fill="x", ipady=12, pady=(0, 13))
        display.bind("<Return>", lambda e: self._calculate())
        display.bind("<KP_Enter>", lambda e: self._calculate())

        buttons = [
            ["C", "⌫", "(", ")", "÷"],
            ["7", "8", "9", "×", "sqrt("],
            ["4", "5", "6", "-", "^"],
            ["1", "2", "3", "+", "pi"],
            ["0", ".", "e", "%", "="],
            ["sin(", "cos(", "tan(", "log(", "ln("],
            ["asin(", "acos(", "atan(", "exp(", "factorial("],
        ]
        grid = tk.Frame(main, bg=BG)
        grid.pack(fill="both", expand=True)
        for r, row in enumerate(buttons):
            grid.rowconfigure(r, weight=1)
            for c, label in enumerate(row):
                grid.columnconfigure(c, weight=1)
                is_equal = label == "="
                btn = tk.Button(grid, text=label, relief="flat",
                                bg=ACCENT_DARK if is_equal else PANEL_ALT,
                                fg="white" if is_equal else TEXT,
                                activebackground=ACCENT, activeforeground="white",
                                font=("Segoe UI Semibold", 12), cursor="hand2",
                                command=lambda x=label: self._calc_press(x))
                btn.grid(row=r, column=c, sticky="nsew", padx=4, pady=4, ipady=8)

        tk.Label(side, text="HISTORY", bg=PANEL, fg=MUTED,
                 font=("Segoe UI Semibold", 10)).pack(anchor="w")
        self.history_list = tk.Listbox(side, bg=INPUT_BG, fg=TEXT,
                                       selectbackground=ACCENT_DARK,
                                       relief="flat", highlightthickness=0,
                                       font=("Consolas", 10), activestyle="none")
        self.history_list.pack(fill="both", expand=True, pady=10)
        tk.Button(side, text="Clear history", command=self._clear_history,
                  bg=PANEL_ALT, fg=TEXT, relief="flat", padx=10, pady=8).pack(fill="x")

    def _calc_press(self, key):
        if key == "C":
            self.calc_var.set("")
        elif key == "⌫":
            self.calc_var.set(self.calc_var.get()[:-1])
        elif key == "=":
            self._calculate()
            return
        else:
            self.calc_var.set(self.calc_var.get() + key)
        self.calc_display.icursor(tk.END)
        self.calc_display.focus_set()

    def _calculate(self):
        expression = self.calc_var.get().strip()
        if not expression:
            return
        try:
            result = safe_eval(expression)
            output = fmt(result)
            self.calc_var.set(output)
            self.calc_display.icursor(tk.END)
            self.calc_display.focus_set()
            record = f"{expression} = {output}"
            self.history.insert(0, record)
            self.history = self.history[:100]
            self._refresh_history()
        except Exception as exc:
            self._show_error(exc)

    def _refresh_history(self):
        self.history_list.delete(0, "end")
        for item in self.history:
            self.history_list.insert("end", item)

    def _clear_history(self):
        self.history.clear()
        self._refresh_history()

    # -------------------- BMI --------------------

    def _build_bmi_tab(self):
        tab = self._tab("BMI")
        self._section_title(tab, "BMI Calculator", "Calculate Body Mass Index using metric or imperial measurements.")
        content = tk.Frame(tab, bg=BG)
        content.pack(fill="both", expand=True)
        form = tk.Frame(content, bg=PANEL, padx=22, pady=20)
        form.pack(side="left", fill="y", padx=(0, 20))
        tk.Label(form, text="MEASUREMENTS", bg=PANEL, fg=MUTED,
                 font=("Segoe UI Semibold", 9)).pack(anchor="w", pady=(0, 12))
        self.bmi_unit = tk.StringVar(value="Metric (kg / cm)")
        ttk.Combobox(form, textvariable=self.bmi_unit,
                     values=["Metric (kg / cm)", "Imperial (lb / in)"],
                     state="readonly", width=25).pack(fill="x", pady=5)
        self.bmi_weight = tk.StringVar()
        self.bmi_height = tk.StringVar()
        for label, var in [("Weight", self.bmi_weight), ("Height", self.bmi_height)]:
            row = tk.Frame(form, bg=PANEL)
            row.pack(fill="x", pady=9)
            tk.Label(row, text=label, bg=PANEL, fg=TEXT, width=9, anchor="w").pack(side="left")
            ttk.Entry(row, textvariable=var, width=15).pack(side="left")
        ttk.Button(form, text="Calculate BMI", style="Accent.TButton",
                   command=self._calculate_bmi).pack(fill="x", pady=(15, 5))
        result_area = tk.Frame(content, bg=BG)
        result_area.pack(side="left", fill="both", expand=True)
        card, self.bmi_result = self._result_card(result_area, "YOUR BMI")
        card.pack(fill="x", pady=(0, 12))
        self.bmi_category = tk.Label(result_area, text="Enter your measurements to begin.",
                                     bg=BG, fg=MUTED, font=("Segoe UI", 12),
                                     justify="left", wraplength=500)
        self.bmi_category.pack(anchor="w", pady=10)
        tk.Label(result_area,
                 text="Adult BMI reference: Underweight < 18.5  •  Healthy 18.5–24.9  •  Overweight 25–29.9  •  Obesity ≥ 30",
                 bg=BG, fg=MUTED, wraplength=570, justify="left").pack(anchor="w", pady=15)

    def _calculate_bmi(self):
        try:
            weight, height = float(self.bmi_weight.get()), float(self.bmi_height.get())
            if weight <= 0 or height <= 0:
                raise ValueError("Weight and height must be greater than zero.")
            if self.bmi_unit.get().startswith("Metric"):
                bmi = weight / ((height / 100) ** 2)
            else:
                bmi = 703 * weight / (height ** 2)
            if bmi < 18.5:
                category = "Underweight"
            elif bmi < 25:
                category = "Healthy weight"
            elif bmi < 30:
                category = "Overweight"
            else:
                category = "Obesity range"
            self.bmi_result.config(text=f"{bmi:.1f}")
            self.bmi_category.config(text=f"Category: {category}\n\nBMI is a screening measure, not a diagnosis. Interpretation may differ for children, pregnant people, athletes and some populations.")
        except Exception as exc:
            self._show_error(exc)

    # -------------------- Age --------------------

    def _build_age_tab(self):
        tab = self._tab("Age")
        self._section_title(tab, "Age Calculator", "Find the exact age between a date of birth and a selected reference date.")
        panel = tk.Frame(tab, bg=PANEL, padx=22, pady=20)
        panel.pack(anchor="nw", fill="x")
        self.dob_var = tk.StringVar(value="2000-01-01")
        self.asof_var = tk.StringVar(value=date.today().isoformat())
        self._form_line(panel, "Date of birth (YYYY-MM-DD)", self.dob_var, with_calendar=True)
        self._form_line(panel, "Calculate age on (YYYY-MM-DD)", self.asof_var, with_calendar=True)
        ttk.Button(panel, text="Calculate age", style="Accent.TButton",
                   command=self._calculate_age).pack(anchor="w", pady=(14, 0))
        self.age_output = tk.Label(tab, text="Your age will appear here.",
                                   bg=BG, fg=GREEN, font=("Segoe UI Semibold", 20))
        self.age_output.pack(anchor="w", pady=25)

    def _form_line(self, parent, label, variable, with_calendar=False):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", pady=7)
        tk.Label(row, text=label, bg=PANEL, fg=TEXT, width=31, anchor="w").pack(side="left")
        entry = ttk.Entry(row, textvariable=variable, width=22)
        entry.pack(side="left")
        if with_calendar:
            ttk.Button(row, text="Calendar", style="Soft.TButton",
                       command=lambda: self._open_date_picker(variable, entry)
                       ).pack(side="left", padx=(8, 0))

    def _open_date_picker(self, variable, anchor):
        selected_date = date.today()
        for date_format in ("%Y-%m-%d", "%d-%m-%Y"):
            try:
                selected_date = datetime.strptime(variable.get(), date_format).date()
                break
            except ValueError:
                continue

        popup = tk.Toplevel(self)
        popup.title("Select date")
        popup.transient(self)
        popup.resizable(False, False)
        popup.configure(bg=PANEL)

        content = tk.Frame(popup, bg=PANEL, padx=12, pady=12)
        content.pack()
        header = tk.Frame(content, bg=PANEL)
        header.pack(fill="x")
        month_label = tk.Label(header, bg=PANEL, fg=TEXT,
                               font=("Segoe UI Semibold", 10), width=16)
        month_label.pack(side="left", expand=True)
        days_frame = tk.Frame(content, bg=PANEL)
        days_frame.pack(pady=(8, 0))
        displayed_month = [selected_date.year, selected_date.month]

        def select_day(day):
            variable.set(date(displayed_month[0], displayed_month[1], day).isoformat())
            popup.destroy()

        def render_month():
            year, month = displayed_month
            month_label.config(text=f"{calendar.month_name[month]} {year}")
            for child in days_frame.winfo_children():
                child.destroy()
            for column, weekday in enumerate(calendar.day_abbr):
                tk.Label(days_frame, text=weekday, bg=PANEL, fg=MUTED,
                         width=4).grid(row=0, column=column, padx=1, pady=1)
            for row, week in enumerate(calendar.monthcalendar(year, month), start=1):
                for column, day in enumerate(week):
                    if day:
                        is_selected = date(year, month, day) == selected_date
                        tk.Button(
                            days_frame,
                            text=str(day),
                            bg=ACCENT_DARK if is_selected else PANEL_ALT,
                            fg="#FFFFFF" if is_selected else TEXT,
                            activebackground=ACCENT,
                            activeforeground="#FFFFFF",
                            relief="flat",
                            width=3,
                            padx=2,
                            pady=3,
                            command=lambda selected_day=day: select_day(selected_day),
                        ).grid(row=row, column=column, padx=1, pady=1)
                    else:
                        tk.Label(days_frame, text="", bg=PANEL, width=4
                                 ).grid(row=row, column=column, padx=1, pady=1)

        def shift_month(months):
            month_index = displayed_month[0] * 12 + displayed_month[1] - 1 + months
            year, month_index = divmod(month_index, 12)
            if not 1 <= year <= 9999:
                return
            displayed_month[:] = [year, month_index + 1]
            render_month()

        nav_options = {
            "bg": PANEL_ALT,
            "fg": TEXT,
            "activebackground": ACCENT_DARK,
            "activeforeground": "#FFFFFF",
            "relief": "flat",
            "padx": 8,
            "pady": 4,
        }
        tk.Button(header, text="<<", command=lambda: shift_month(-12),
                  **nav_options).pack(side="left")
        tk.Button(header, text="<", command=lambda: shift_month(-1),
                  **nav_options).pack(side="left", padx=(4, 0))
        tk.Button(header, text=">>", command=lambda: shift_month(12),
                  **nav_options).pack(side="right")
        tk.Button(header, text=">", command=lambda: shift_month(1),
                  **nav_options).pack(side="right", padx=(0, 4))

        render_month()
        popup.update_idletasks()
        x = anchor.winfo_rootx()
        y = anchor.winfo_rooty() + anchor.winfo_height()
        popup_width = popup.winfo_reqwidth()
        popup_height = popup.winfo_reqheight()
        if x + popup_width > popup.winfo_screenwidth():
            x = popup.winfo_screenwidth() - popup_width
        if y + popup_height > popup.winfo_screenheight():
            y = anchor.winfo_rooty() - popup_height
        popup.geometry(f"+{max(0, x)}+{max(0, y)}")
        popup.bind("<Escape>", lambda _event: popup.destroy())
        popup.focus_set()

    def _calculate_age(self):
        try:
            born = datetime.strptime(self.dob_var.get(), "%Y-%m-%d").date()
            end = datetime.strptime(self.asof_var.get(), "%Y-%m-%d").date()
            if born > end:
                raise ValueError("Date of birth cannot be after the reference date.")
            years = end.year - born.year
            months = end.month - born.month
            days = end.day - born.day
            if days < 0:
                months -= 1
                previous_month = end.month - 1 or 12
                previous_year = end.year if end.month > 1 else end.year - 1
                days += (date(end.year, end.month, 1) - date(previous_year, previous_month, 1)).days
            if months < 0:
                years -= 1
                months += 12
            total_days = (end - born).days
            self.age_output.config(text=f"{years} years  •  {months} months  •  {days} days\n\nTotal days lived: {total_days:,}")
        except Exception as exc:
            self._show_error(exc)

    # -------------------- Statistics --------------------

    def _build_statistics_tab(self):
        tab = self._tab("Statistics")
        self._section_title(tab, "Statistics Calculator", "Paste numbers separated by commas, spaces or new lines.")
        self.stats_input = tk.Text(tab, height=5, bg=INPUT_BG, fg=TEXT,
                                   insertbackground=TEXT, relief="flat",
                                   font=("Consolas", 11), padx=12, pady=10)
        self.stats_input.pack(fill="x", pady=(0, 10))
        self.stats_input.insert("1.0", "12, 15, 18, 18, 20, 22, 25")
        ttk.Button(tab, text="Analyze data", style="Accent.TButton",
                   command=self._calculate_stats).pack(anchor="w", pady=(0, 15))
        self.stats_grid = tk.Frame(tab, bg=BG)
        self.stats_grid.pack(fill="both", expand=True)
        self.stats_values = {}
        metrics = ["Count", "Sum", "Mean", "Median", "Mode", "Minimum", "Maximum",
                   "Range", "Variance (population)", "Std. deviation (population)",
                   "Q1", "Q3"]
        for i, metric in enumerate(metrics):
            r, c = divmod(i, 3)
            card = tk.Frame(self.stats_grid, bg=PANEL, padx=13, pady=12)
            card.grid(row=r, column=c, sticky="nsew", padx=5, pady=5)
            self.stats_grid.columnconfigure(c, weight=1)
            self.stats_grid.rowconfigure(r, weight=1)
            tk.Label(card, text=metric.upper(), bg=PANEL, fg=MUTED,
                     font=("Segoe UI Semibold", 8)).pack(anchor="w")
            val = tk.Label(card, text="—", bg=PANEL, fg=TEXT,
                           font=("Segoe UI Semibold", 15))
            val.pack(anchor="w", pady=(5, 0))
            self.stats_values[metric] = val
        self._calculate_stats()

    def _calculate_stats(self):
        try:
            raw = self.stats_input.get("1.0", "end").replace(",", " ").split()
            data = [float(x) for x in raw]
            if not data:
                raise ValueError("Enter at least one number.")
            ordered = sorted(data)
            mode_text = ", ".join(fmt(x) for x in statistics.multimode(data))
            q1 = statistics.median(ordered[:len(ordered)//2]) if len(ordered) > 1 else ordered[0]
            q3 = statistics.median(ordered[(len(ordered)+1)//2:]) if len(ordered) > 1 else ordered[0]
            values = {
                "Count": len(data), "Sum": sum(data), "Mean": statistics.mean(data),
                "Median": statistics.median(data), "Mode": mode_text,
                "Minimum": min(data), "Maximum": max(data),
                "Range": max(data)-min(data), "Variance (population)": statistics.pvariance(data),
                "Std. deviation (population)": statistics.pstdev(data), "Q1": q1, "Q3": q3,
            }
            for key, value in values.items():
                self.stats_values[key].config(text=fmt(value) if isinstance(value, (int, float)) else value)
        except Exception as exc:
            self._show_error(exc)

    # -------------------- Graph --------------------

    def _build_graph_tab(self):
        tab = self._tab("Graph")
        self._section_title(
            tab, "Function Graph Plotter",
            "Plot multiple expressions, one per line or separated by semicolons. "
            "Examples: sin(x), cos(x), x**2, sec(x), log2(x)."
        )
        controls = tk.Frame(tab, bg=BG)
        controls.pack(fill="x", pady=(0, 12))
        tk.Label(controls, text="y =", bg=BG, fg=TEXT,
                 font=("Segoe UI Semibold", 12)).pack(side="left")
        self.graph_expr = tk.Text(
            controls, height=3, width=30, bg=INPUT_BG, fg=TEXT,
            insertbackground=TEXT, font=("Consolas", 10), wrap="none",
            relief="solid", borderwidth=1,
        )
        self.graph_expr.insert("1.0", "sin(x)")
        self.graph_expr.pack(side="left", padx=8)
        tk.Label(controls, text="x min", bg=BG, fg=MUTED).pack(side="left", padx=(15, 4))
        self.graph_min = tk.StringVar(value="-10")
        ttk.Entry(controls, textvariable=self.graph_min, width=8).pack(side="left")
        tk.Label(controls, text="x max", bg=BG, fg=MUTED).pack(side="left", padx=(10, 4))
        self.graph_max = tk.StringVar(value="10")
        ttk.Entry(controls, textvariable=self.graph_max, width=8).pack(side="left")
        ttk.Button(controls, text="Plot graph", style="Accent.TButton",
                   command=self._plot_graph).pack(side="left", padx=12)
        preset_row = tk.Frame(tab, bg=BG)
        preset_row.pack(fill="x", pady=(0, 10))
        tk.Label(preset_row, text="Expression preset", bg=BG, fg=MUTED).pack(side="left")
        presets = (
            "sin(x)", "cos(x)", "tan(x)", "x**2", "x**3", "sqrt(abs(x))",
            "log(abs(x) + 1)", "exp(-x**2)", "sec(x)", "csc(x)", "cot(x)",
            "sin(x) * cos(x)", "1 / x",
        )
        self.graph_preset = tk.StringVar(value=presets[0])
        ttk.Combobox(preset_row, textvariable=self.graph_preset, values=presets,
                     state="readonly", width=24).pack(side="left", padx=8)
        ttk.Button(preset_row, text="Add expression", style="Soft.TButton",
                   command=self._add_graph_preset).pack(side="left")
        self.graph_area = tk.Frame(tab, bg=PANEL)
        self.graph_area.pack(fill="both", expand=True)
        self.graph_status = tk.Label(self.graph_area,
            text="Enter an expression and click Plot graph to visualize it.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 12))
        self.graph_status.pack(expand=True)

    def _add_graph_preset(self):
        expression = self.graph_preset.get()
        existing = self.graph_expr.get("1.0", "end-1c").strip()
        if existing:
            self.graph_expr.insert("end-1c", f"\n{expression}")
        else:
            self.graph_expr.insert("1.0", expression)
        self.graph_expr.see("end")
        self.graph_expr.focus_set()

    def _plot_graph(self):
        try:
            import numpy as np
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
            expression_text = self.graph_expr.get("1.0", "end-1c").strip()
            expressions = [
                item.strip().replace("^", "**")
                for item in expression_text.replace(";", "\n").splitlines()
                if item.strip()
            ]
            if not expressions:
                raise ValueError("Enter at least one graph expression.")
            x_min, x_max = float(self.graph_min.get()), float(self.graph_max.get())
            if x_min >= x_max:
                raise ValueError("The x minimum must be smaller than the x maximum.")
            x = np.linspace(x_min, x_max, 1200)
            plotted = [
                (expression, _evaluate_graph_expression(expression, x, np))
                for expression in expressions
            ]

            for child in self.graph_area.winfo_children():
                child.destroy()
            fig = Figure(figsize=(8, 4.6), dpi=100, facecolor=PANEL)
            ax = fig.add_subplot(111)
            ax.set_facecolor(INPUT_BG)
            for expression, y in plotted:
                ax.plot(x, y, linewidth=2.2, label=f"y = {expression}")
            if len(plotted) > 1:
                ax.legend(facecolor=PANEL, labelcolor=TEXT, edgecolor=MUTED)
            ax.axhline(0, color=MUTED, linewidth=0.8)
            ax.axvline(0, color=MUTED, linewidth=0.8)
            ax.grid(True, alpha=0.2)
            ax.set_title("Function Graph", color=TEXT, pad=12)
            ax.tick_params(colors=TEXT)
            for spine in ax.spines.values():
                spine.set_color(MUTED)
            ax.xaxis.label.set_color(TEXT)
            ax.yaxis.label.set_color(TEXT)
            fig.tight_layout()
            self.last_graph_fig = fig
            canvas = FigureCanvasTkAgg(fig, master=self.graph_area)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            toolbar = NavigationToolbar2Tk(canvas, self.graph_area, pack_toolbar=False)
            toolbar.update()
            toolbar.pack(fill="x")
        except ImportError:
            messagebox.showerror("Matplotlib required",
                "Install graph dependencies with:\n\npip install matplotlib numpy", parent=self)
        except Exception as exc:
            self._show_error(exc)

    # -------------------- Loan EMI --------------------

    def _build_emi_tab(self):
        tab = self._tab("Loan EMI")
        self._section_title(
            tab, "Loan EMI Calculator",
            "Estimate monthly instalments using indicative Indian loan starting rates."
        )
        body = tk.Frame(tab, bg=BG)
        body.pack(fill="both", expand=True)
        form = tk.Frame(body, bg=PANEL, padx=22, pady=20)
        form.pack(side="left", fill="y", padx=(0, 20))
        tk.Label(form, text="LOAN DETAILS", bg=PANEL, fg=MUTED,
                 font=("Segoe UI Semibold", 9)).pack(anchor="w", pady=(0, 12))
        self.emi_principal = tk.StringVar(value="1000000")
        self.emi_loan_type = tk.StringVar(value="Home Loan")
        self.emi_rate = tk.StringVar(value=_LOAN_RATE_PRESETS["Home Loan"]["rate"])
        self.emi_years = tk.StringVar(value="5")
        self._form_line(form, "Loan amount (₹)", self.emi_principal)
        loan_type_row = tk.Frame(form, bg=PANEL)
        loan_type_row.pack(fill="x", pady=7)
        tk.Label(loan_type_row, text="Loan type", bg=PANEL, fg=TEXT,
                 width=31, anchor="w").pack(side="left")
        self.emi_loan_type_combo = ttk.Combobox(
            loan_type_row, textvariable=self.emi_loan_type,
            values=tuple(_LOAN_RATE_PRESETS), state="readonly", width=22
        )
        self.emi_loan_type_combo.pack(side="left")
        self.emi_loan_type_combo.bind(
            "<<ComboboxSelected>>", self._set_emi_loan_presets
        )
        self._form_line(form, "Annual interest (%)", self.emi_rate)
        tenure_row = tk.Frame(form, bg=PANEL)
        tenure_row.pack(fill="x", pady=7)
        tk.Label(tenure_row, text="Tenure (years)", bg=PANEL, fg=TEXT,
                 width=31, anchor="w").pack(side="left")
        self.emi_tenure_combo = ttk.Combobox(
            tenure_row, textvariable=self.emi_years,
            values=_LOAN_TENURE_PRESETS["Home Loan"], width=22
        )
        self.emi_tenure_combo.pack(side="left")
        self.emi_rate_note = tk.StringVar()
        tk.Label(form, textvariable=self.emi_rate_note, bg=PANEL, fg=MUTED,
                 wraplength=420, justify="left").pack(anchor="w", pady=(7, 0))
        ttk.Button(form, text="View rate source", style="Soft.TButton",
                   command=self._open_emi_rate_source).pack(anchor="w", pady=(8, 0))
        ttk.Button(form, text="Calculate EMI", style="Accent.TButton",
                   command=self._calculate_emi).pack(anchor="w", pady=(15, 0))
        self._set_emi_loan_presets()
        results = tk.Frame(body, bg=BG)
        results.pack(side="left", fill="both", expand=True)
        self.emi_labels = {}
        for title in ["Monthly EMI", "Total interest", "Total payment", "Principal amount"]:
            card, value = self._result_card(results, title.upper())
            card.pack(fill="x", pady=6)
            self.emi_labels[title] = value
        self._calculate_emi()

    def _set_emi_loan_presets(self, _event=None):
        loan_type = self.emi_loan_type.get()
        preset = _LOAN_RATE_PRESETS[loan_type]
        self.emi_rate.set(preset["rate"])
        tenures = _LOAN_TENURE_PRESETS[loan_type]
        self.emi_tenure_combo.configure(values=tenures)
        if self.emi_years.get() not in tenures:
            self.emi_years.set(_LOAN_DEFAULT_TENURES[loan_type])
        self.emi_rate_note.set(
            f"Indicative starting rate: {preset['rate']}% p.a. "
            f"(source updated {preset['updated']}). Rates vary by lender and borrower."
        )

    def _open_emi_rate_source(self):
        source_url = _LOAN_RATE_PRESETS[self.emi_loan_type.get()]["url"]
        if not webbrowser.open(source_url):
            messagebox.showerror(
                "Could not open rate source",
                f"Open this URL in your browser:\n{source_url}",
                parent=self,
            )

    def _calculate_emi(self):
        try:
            principal = float(self.emi_principal.get())
            annual_rate = float(self.emi_rate.get())
            years = float(self.emi_years.get())
            if principal <= 0 or years <= 0 or annual_rate < 0:
                raise ValueError("Loan amount and tenure must be positive; rate cannot be negative.")
            months = round(years * 12)
            monthly_rate = annual_rate / 1200
            if monthly_rate == 0:
                emi = principal / months
            else:
                factor = (1 + monthly_rate) ** months
                emi = principal * monthly_rate * factor / (factor - 1)
            total = emi * months
            interest = total - principal
            self.emi_labels["Monthly EMI"].config(text=f"₹ {emi:,.2f}")
            self.emi_labels["Total interest"].config(text=f"₹ {interest:,.2f}")
            self.emi_labels["Total payment"].config(text=f"₹ {total:,.2f}")
            self.emi_labels["Principal amount"].config(text=f"₹ {principal:,.2f}")
        except Exception as exc:
            self._show_error(exc)

    # -------------------- Unit converter --------------------

    def _build_converter_tab(self):
        tab = self._tab("Converter")
        self._section_title(tab, "Unit Converter", "Convert common units instantly across multiple measurement categories.")
        panel = tk.Frame(tab, bg=PANEL, padx=24, pady=20)
        panel.pack(anchor="nw", fill="x")
        self.conv_category = tk.StringVar(value="Length")
        self.conv_value = tk.StringVar(value="1")
        self.conv_from = tk.StringVar()
        self.conv_to = tk.StringVar()

        panel.grid_columnconfigure(0, weight=1)

        row = tk.Frame(panel, bg=PANEL)
        row.grid(row=0, column=0, sticky="ew", pady=7)
        tk.Label(row, text="Category", bg=PANEL, fg=MUTED, width=14, anchor="w").pack(side="left")
        cat = ttk.Combobox(row, textvariable=self.conv_category,
                           values=["Length", "Weight", "Temperature", "Area", "Volume", "Speed", "Time"],
                           state="readonly", width=24)
        cat.pack(side="left", padx=(8, 0))
        cat.bind("<<ComboboxSelected>>", lambda e: self._update_units())

        row_value = tk.Frame(panel, bg=PANEL)
        row_value.grid(row=1, column=0, sticky="ew", pady=7)
        tk.Label(row_value, text="Value", bg=PANEL, fg=MUTED, width=14, anchor="w").pack(side="left")
        ttk.Entry(row_value, textvariable=self.conv_value, width=24).pack(side="left", padx=(8, 0))

        row2 = tk.Frame(panel, bg=PANEL)
        row2.grid(row=2, column=0, sticky="ew", pady=7)
        tk.Label(row2, text="From unit", bg=PANEL, fg=MUTED, width=14, anchor="w").pack(side="left")
        self.from_combo = ttk.Combobox(row2, textvariable=self.conv_from, state="readonly", width=24)
        self.from_combo.pack(side="left", padx=(8, 0))

        row3 = tk.Frame(panel, bg=PANEL)
        row3.grid(row=3, column=0, sticky="ew", pady=7)
        tk.Label(row3, text="To unit", bg=PANEL, fg=MUTED, width=14, anchor="w").pack(side="left")
        self.to_combo = ttk.Combobox(row3, textvariable=self.conv_to, state="readonly", width=24)
        self.to_combo.pack(side="left", padx=(8, 0))

        ttk.Button(panel, text="Convert", style="Accent.TButton",
                   command=self._convert_units).grid(row=4, column=0, sticky="w", pady=(14, 0))

        result_card = tk.Frame(tab, bg=PANEL, padx=18, pady=14)
        result_card.pack(anchor="w", fill="x", pady=(18, 0))
        tk.Label(result_card, text="RESULT", bg=PANEL, fg=MUTED,
                 font=("Segoe UI Semibold", 9)).pack(anchor="w")
        self.conv_result = tk.Label(result_card, text="Converted result will appear here.",
                                    bg=PANEL, fg=GREEN, font=("Segoe UI Semibold", 21))
        self.conv_result.pack(anchor="w", pady=(5, 0))
        self._update_units()

    def _update_units(self):
        units = {
            "Length": ["Millimeter", "Centimeter", "Meter", "Kilometer", "Inch", "Foot", "Yard", "Mile"],
            "Weight": ["Milligram", "Gram", "Kilogram", "Metric tonne", "Ounce", "Pound"],
            "Temperature": ["Celsius", "Fahrenheit", "Kelvin"],
            "Area": ["Square meter", "Square kilometer", "Square foot", "Acre", "Hectare"],
            "Volume": ["Milliliter", "Liter", "Cubic meter", "US gallon", "US cup"],
            "Speed": ["Meters/second", "Kilometers/hour", "Miles/hour", "Knot"],
            "Time": ["Second", "Minute", "Hour", "Day", "Week"],
        }
        choices = units[self.conv_category.get()]
        self.from_combo["values"] = choices
        self.to_combo["values"] = choices
        self.conv_from.set(choices[0])
        self.conv_to.set(choices[1] if len(choices) > 1 else choices[0])

    def _convert_units(self):
        try:
            value = float(self.conv_value.get())
            category, source, target = self.conv_category.get(), self.conv_from.get(), self.conv_to.get()
            if category == "Temperature":
                if source == "Celsius": base = value
                elif source == "Fahrenheit": base = (value - 32) * 5/9
                else: base = value - 273.15
                if target == "Celsius": result = base
                elif target == "Fahrenheit": result = base * 9/5 + 32
                else: result = base + 273.15
            else:
                factors = {
                    "Length": {"Millimeter": .001, "Centimeter": .01, "Meter": 1, "Kilometer": 1000, "Inch": .0254, "Foot": .3048, "Yard": .9144, "Mile": 1609.344},
                    "Weight": {"Milligram": 1e-6, "Gram": .001, "Kilogram": 1, "Metric tonne": 1000, "Ounce": .028349523125, "Pound": .45359237},
                    "Area": {"Square meter": 1, "Square kilometer": 1e6, "Square foot": .09290304, "Acre": 4046.8564224, "Hectare": 10000},
                    "Volume": {"Milliliter": .001, "Liter": 1, "Cubic meter": 1000, "US gallon": 3.785411784, "US cup": .2365882365},
                    "Speed": {"Meters/second": 1, "Kilometers/hour": 1/3.6, "Miles/hour": .44704, "Knot": .514444},
                    "Time": {"Second": 1, "Minute": 60, "Hour": 3600, "Day": 86400, "Week": 604800},
                }
                result = value * factors[category][source] / factors[category][target]
            self.conv_result.config(text=f"{fmt(value)} {source}  =  {fmt(result)} {target}")
        except Exception as exc:
            self._show_error(exc)




# -------------------- Enterprise Edition extensions --------------------
# These additions keep the original calculator modules and add:
# dashboard, theme switch, persistent activity log, finance tools,
# editable-rate currency conversion, data import, multi-format exports and backups.

import json
import csv
from pathlib import Path

DATA_DIR = Path.home() / ".procalc_suite"
DATA_DIR.mkdir(exist_ok=True)
LOG_FILE = DATA_DIR / "activity_log.json"


class ProCalcEnterprise(ProCalcApp):
    def __init__(self):
        super().__init__()
        self.title("ProCalc Enterprise V3")
        self.geometry("1220x820")
        self.activity = self._load_activity()
        self._currency_rate_queue = queue.Queue()
        self._currency_rate_pending = False
        self._add_enterprise_tabs()
        self._add_enterprise_toolbar()
        self._refresh_activity_view()

    def _load_activity(self):
        try:
            if LOG_FILE.exists():
                data = json.loads(LOG_FILE.read_text(encoding="utf-8"))
                return data if isinstance(data, list) else []
        except Exception:
            pass
        return []

    def _save_activity(self):
        try:
            LOG_FILE.write_text(json.dumps(self.activity[-500:], indent=2),
                                encoding="utf-8")
        except Exception as exc:
            messagebox.showwarning("History storage", f"Could not save history:\n{exc}", parent=self)

    def _log_activity(self, category, description, result):
        self.activity.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "category": category,
            "description": str(description),
            "result": str(result),
        })
        self.activity = self.activity[-500:]
        self._save_activity()
        if hasattr(self, "activity_tree"):
            self._refresh_activity_view()

    def _add_enterprise_toolbar(self):
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", side="bottom", padx=24, pady=(0, 12))
        tk.Label(bar, text="PROCALC ENTERPRISE V3  •  Analytics & report studio",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="left")
        tk.Button(bar, text="Export PDF", command=self._export_pdf,
                  bg=PANEL_ALT, fg=TEXT, relief="flat", padx=12, pady=6).pack(side="right", padx=4)
        tk.Button(bar, text="Export Excel", command=self._export_excel,
                  bg=PANEL_ALT, fg=TEXT, relief="flat", padx=12, pady=6).pack(side="right", padx=4)
        tk.Button(bar, text=self._theme_mode_label(), command=self._toggle_theme,
                  bg=ACCENT_DARK, fg="white", relief="flat", padx=12, pady=6).pack(side="right", padx=4)

    def _add_enterprise_tabs(self):
        self._build_dashboard_tab()
        self._build_finance_tab()
        self._build_currency_tab()
        self._build_activity_tab()
        self._build_data_center_tab()

    def _build_dashboard_tab(self):
        tab = ttk.Frame(self.notebook, padding=20)
        self.notebook.insert(0, tab, text="Dashboard")
        ttk.Label(tab, text="Workspace Overview", font=("Segoe UI Semibold", 20),
                  background=BG, foreground=TEXT).pack(anchor="w")
        ttk.Label(tab, text="Your calculation workspace, finance tools and export center.",
                  style="Sub.TLabel").pack(anchor="w", pady=(3, 18))

        cards = tk.Frame(tab, bg=BG)
        cards.pack(fill="x")
        self.dashboard_counts = {}
        for title, initial in [("SAVED ACTIVITIES", str(len(self.activity))),
                               ("AVAILABLE MODULES", "11"),
                               ("REPORT EXPORTS", "PDF / XLSX / CSV")]:
            card = tk.Frame(cards, bg=PANEL, padx=18, pady=17)
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))
            tk.Label(card, text=title, bg=PANEL, fg=MUTED,
                     font=("Segoe UI Semibold", 9)).pack(anchor="w")
            value = tk.Label(card, text=initial, bg=PANEL, fg=GREEN,
                             font=("Segoe UI Semibold", 19))
            value.pack(anchor="w", pady=(8, 0))
            self.dashboard_counts[title] = value

        quick = tk.Frame(tab, bg=PANEL, padx=18, pady=18)
        quick.pack(fill="both", expand=True, pady=16)
        tk.Label(quick, text="PROFESSIONAL TOOLKIT", bg=PANEL, fg=TEXT,
                 font=("Segoe UI Semibold", 12)).pack(anchor="w", pady=(0, 10))
        modules = [
            ("Scientific", "Scientific calculations and expression history"),
            ("Statistics", "Descriptive statistics and quartiles"),
            ("Graph", "Visualize mathematical functions"),
            ("Loan EMI", "Monthly repayment and interest estimates"),
            ("Finance", "Compound interest, SIP and fixed deposits"),
            ("Converter", "Measurement unit conversions"),
            ("Currency", "Convert currencies using your chosen rate"),
            ("Activity Log", "Review and export saved calculations"),
        ]
        for name, desc in modules:
            row = tk.Frame(quick, bg=PANEL)
            row.pack(fill="x", pady=5)
            tk.Label(row, text=name, bg=PANEL, fg=ACCENT,
                     width=17, anchor="w", font=("Segoe UI Semibold", 10)).pack(side="left")
            tk.Label(row, text=desc, bg=PANEL, fg=MUTED).pack(side="left")

    def _build_finance_tab(self):
        tab = self._tab("Finance")
        self._section_title(tab, "Advanced Finance Calculator",
                            "Estimate compound growth, recurring SIP investments and fixed-deposit maturity.")
        form = tk.Frame(tab, bg=PANEL, padx=20, pady=18)
        form.pack(fill="x")
        self.fin_principal = tk.StringVar(value="500000")
        self.fin_rate = tk.StringVar(value="8")
        self.fin_years = tk.StringVar(value="10")
        self.fin_monthly = tk.StringVar(value="5000")
        for label, var in [
            ("Initial investment (₹)", self.fin_principal),
            ("Annual return / interest (%)", self.fin_rate),
            ("Period (years)", self.fin_years),
            ("Monthly SIP (₹)", self.fin_monthly),
        ]:
            self._form_line(form, label, var)
        ttk.Button(form, text="Calculate finance estimates", style="Accent.TButton",
                   command=self._calculate_finance).pack(anchor="w", pady=(12, 0))
        output = tk.Frame(tab, bg=BG)
        output.pack(fill="x", pady=14)
        self.finance_labels = {}
        for title in ["Compound value (annual)", "SIP future value", "SIP invested amount",
                      "SIP estimated gain", "FD maturity (quarterly compounding)"]:
            card, value = self._result_card(output, title.upper())
            card.pack(fill="x", pady=4)
            self.finance_labels[title] = value
        tk.Label(tab, text="Illustrative estimates only. Actual returns, taxes, fees and product terms may differ.",
                 bg=BG, fg=MUTED, wraplength=850, justify="left").pack(anchor="w", pady=6)

    def _calculate_finance(self):
        try:
            p = float(self.fin_principal.get())
            annual = float(self.fin_rate.get()) / 100
            years = float(self.fin_years.get())
            monthly = float(self.fin_monthly.get())
            if p < 0 or annual < 0 or years <= 0 or monthly < 0:
                raise ValueError("Investments and rates cannot be negative; period must be positive.")
            n = years
            compound = p * (1 + annual) ** n
            months = round(years * 12)
            mr = annual / 12
            sip = monthly * months if mr == 0 else monthly * (((1 + mr) ** months - 1) / mr) * (1 + mr)
            invested = monthly * months
            fd = p * (1 + annual / 4) ** (4 * years)
            results = {
                "Compound value (annual)": compound,
                "SIP future value": sip,
                "SIP invested amount": invested,
                "SIP estimated gain": sip - invested,
                "FD maturity (quarterly compounding)": fd,
            }
            for key, value in results.items():
                self.finance_labels[key].config(text=f"₹ {value:,.2f}")
            self._log_activity("Finance", f"Principal ₹{p:,.2f}, rate {annual*100:g}%, {years:g} years",
                               "; ".join(f"{k}: ₹{v:,.2f}" for k, v in results.items()))
        except Exception as exc:
            self._show_error(exc)

    def _build_currency_tab(self):
        tab = self._tab("Currency")
        self._section_title(tab, "Currency Converter",
                            "Fetch the latest published reference rate online.")
        panel = tk.Frame(tab, bg=PANEL, padx=22, pady=20)
        panel.pack(anchor="nw", fill="x")
        self.currency_amount = tk.StringVar(value="100")
        self.currency_rate = tk.StringVar(value="83.5")
        self.currency_from = tk.StringVar(value="USD")
        self.currency_to = tk.StringVar(value="INR")
        self._form_line(panel, "Amount", self.currency_amount)
        for label, variable in (("From currency code", self.currency_from),
                                ("To currency code", self.currency_to)):
            row = tk.Frame(panel, bg=PANEL)
            row.pack(fill="x", pady=7)
            tk.Label(row, text=label, bg=PANEL, fg=TEXT, width=31,
                     anchor="w").pack(side="left")
            ttk.Combobox(row, textvariable=variable, values=_CURRENCY_CODES,
                         state="readonly", width=22).pack(side="left")
        rate_row = tk.Frame(panel, bg=PANEL)
        rate_row.pack(fill="x", pady=7)
        tk.Label(rate_row, text="Rate (1 FROM = TO)", bg=PANEL, fg=TEXT,
                 width=31, anchor="w").pack(side="left")
        ttk.Entry(rate_row, textvariable=self.currency_rate, width=22,
                  state="readonly").pack(side="left")
        actions = tk.Frame(panel, bg=PANEL)
        actions.pack(anchor="w", pady=(14, 0))
        self._request_currency_rate_button = ttk.Button(
            actions, text="Fetch latest rate", style="Soft.TButton",
            command=self._fetch_currency_rate,
            state="disabled" if self._currency_rate_pending else "normal"
        )
        self._request_currency_rate_button.pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Convert currency", style="Accent.TButton",
                   command=self._convert_currency).pack(side="left")
        self.currency_rate_status = tk.StringVar(
            value="Reference rates are not live trading quotes."
        )
        tk.Label(panel, textvariable=self.currency_rate_status, bg=PANEL, fg=MUTED,
                 wraplength=800, justify="left").pack(anchor="w", pady=(10, 0))
        self.currency_result = tk.Label(tab, text="Converted amount will appear here.",
                                        bg=BG, fg=GREEN, font=("Segoe UI Semibold", 21))
        self.currency_result.pack(anchor="w", pady=24)
        tk.Label(tab, text="Rates are sourced from Frankfurter, which aggregates published reference rates from official providers. Verify rates before business use.",
                 bg=BG, fg=MUTED, wraplength=850, justify="left").pack(anchor="w")

    def _fetch_currency_rate(self):
        source = self.currency_from.get().strip().upper()
        target = self.currency_to.get().strip().upper()
        if not source or not target:
            messagebox.showerror(
                "Currency required",
                "Select both currencies before fetching a rate.",
                parent=self,
            )
            return
        if source == target:
            self.currency_rate.set("1")
            self.currency_rate_status.set("Same currency selected; rate set to 1.")
            return
        if self._currency_rate_pending:
            return

        self._currency_rate_pending = True
        self.currency_rate_status.set("Fetching the latest published reference rate...")
        self._request_currency_rate_button.configure(state="disabled")
        threading.Thread(
            target=self._request_currency_rate,
            args=(source, target),
            daemon=True,
        ).start()
        self.after(100, self._poll_currency_rate)

    def _request_currency_rate(self, source, target):
        try:
            url = "https://api.frankfurter.dev/v2/rate/{}/{}".format(
                quote(source), quote(target)
            )
            with urlopen(url, timeout=12) as response:
                data = json.loads(response.read().decode("utf-8"))
            if (not isinstance(data, dict) or data.get("base") != source
                    or data.get("quote") != target or not data.get("date")):
                raise ValueError("The rate service returned an unexpected response.")
            rate = float(data["rate"])
            if not math.isfinite(rate) or rate <= 0:
                raise ValueError("The rate service returned an invalid exchange rate.")
            self._currency_rate_queue.put((source, target, rate, data["date"], None))
        except Exception as exc:
            self._currency_rate_queue.put((source, target, None, None, str(exc)))

    def _poll_currency_rate(self):
        try:
            source, target, rate, rate_date, error = self._currency_rate_queue.get_nowait()
        except queue.Empty:
            if self._currency_rate_pending:
                self.after(100, self._poll_currency_rate)
            return

        self._currency_rate_pending = False
        self._request_currency_rate_button.configure(state="normal")
        if error:
            self.currency_rate_status.set(f"Rate lookup failed: {error}")
            messagebox.showerror("Rate lookup failed", error, parent=self)
            return
        if (self.currency_from.get().strip().upper() != source
                or self.currency_to.get().strip().upper() != target):
            self.currency_rate_status.set(
                f"Rate for {source}/{target} received, but the selected currencies changed. Fetch again."
            )
            return
        self.currency_rate.set(f"{rate:.10g}")
        self.currency_rate_status.set(
            f"Frankfurter reference rate for {source}/{target}, dated {rate_date}."
        )

    def _convert_currency(self):
        try:
            amount = float(self.currency_amount.get())
            rate = float(self.currency_rate.get())
            if amount < 0 or rate <= 0:
                raise ValueError("Amount cannot be negative and rate must be greater than zero.")
            result = amount * rate
            source = self.currency_from.get().strip().upper()
            target = self.currency_to.get().strip().upper()
            if not source or not target:
                raise ValueError("Enter both currency codes.")
            self.currency_result.config(text=f"{amount:,.2f} {source}  =  {result:,.2f} {target}")
            self._log_activity("Currency", f"{amount:g} {source} at rate {rate:g}",
                               f"{result:,.2f} {target}")
        except Exception as exc:
            self._show_error(exc)


    def _build_data_center_tab(self):
        tab = self._tab("Data & Backup")
        self._section_title(
            tab, "Data Center & Export Hub",
            "Import datasets, export analysis results, back up your history and save graph images."
        )

        sections = [
            ("IMPORT DATASET",
             "Load a CSV or Excel column into the Statistics module."),
            ("EXPORT STATISTICS",
             "Save the current statistics input and calculated metrics as CSV, Excel or PDF."),
            ("BACKUP & RESTORE",
             "Create a portable JSON backup of your saved calculation activity."),
            ("GRAPH EXPORT",
             "Save the latest plotted function graph as a high-resolution PNG image.")
        ]
        for title, desc in sections:
            card = tk.Frame(tab, bg=PANEL, padx=18, pady=15)
            card.pack(fill="x", pady=7)
            tk.Label(card, text=title, bg=PANEL, fg=ACCENT,
                     font=("Segoe UI Semibold", 10)).pack(anchor="w")
            tk.Label(card, text=desc, bg=PANEL, fg=MUTED,
                     font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 10))
            actions = tk.Frame(card, bg=PANEL)
            actions.pack(anchor="w")
            if title == "IMPORT DATASET":
                ttk.Button(actions, text="Import CSV / Excel",
                           style="Accent.TButton",
                           command=self._import_dataset).pack(side="left")
            elif title == "EXPORT STATISTICS":
                ttk.Button(actions, text="Export Statistics",
                           style="Accent.TButton",
                           command=self._export_statistics).pack(side="left")
            elif title == "BACKUP & RESTORE":
                ttk.Button(actions, text="Backup Activity",
                           style="Accent.TButton",
                           command=self._backup_activity).pack(side="left")
                ttk.Button(actions, text="Restore Activity",
                           style="Soft.TButton",
                           command=self._restore_activity).pack(side="left", padx=8)
            elif title == "GRAPH EXPORT":
                ttk.Button(actions, text="Save Graph as PNG",
                           style="Accent.TButton",
                           command=self._export_graph_png).pack(side="left")

        self.data_center_status = tk.Label(
            tab, text="Tip: Imported numeric values will be placed in the Statistics input box.",
            bg=BG, fg=MUTED, justify="left", wraplength=900
        )
        self.data_center_status.pack(anchor="w", pady=(12, 0))

    def _import_dataset(self):
        from tkinter import filedialog
        filename = filedialog.askopenfilename(
            parent=self,
            title="Import numeric dataset",
            filetypes=[
                ("Supported data files", "*.csv *.xlsx *.xlsm"),
                ("CSV files", "*.csv"),
                ("Excel workbooks", "*.xlsx *.xlsm"),
                ("All files", "*.*")
            ]
        )
        if not filename:
            return
        try:
            values = []
            if filename.lower().endswith(".csv"):
                with open(filename, "r", newline="", encoding="utf-8-sig") as stream:
                    rows = list(csv.reader(stream))
                if not rows:
                    raise ValueError("The selected CSV file is empty.")
                # Prefer numeric cells from the first column; if that column has no
                # usable values, collect numeric values from the whole file.
                for row in rows:
                    if row:
                        try:
                            values.append(float(row[0].strip()))
                        except (ValueError, AttributeError):
                            continue
                if not values:
                    for row in rows:
                        for cell in row:
                            try:
                                values.append(float(str(cell).strip()))
                            except (ValueError, AttributeError):
                                pass
            else:
                try:
                    from openpyxl import load_workbook
                except ImportError as exc:
                    raise ImportError("Excel import requires openpyxl. Install it with: pip install openpyxl") from exc
                workbook = load_workbook(filename, read_only=True, data_only=True)
                sheet = workbook.active
                for row in sheet.iter_rows(values_only=True):
                    if row:
                        cell = row[0]
                        if isinstance(cell, (int, float)) and not isinstance(cell, bool):
                            values.append(float(cell))
                if not values:
                    for row in sheet.iter_rows(values_only=True):
                        for cell in row:
                            if isinstance(cell, (int, float)) and not isinstance(cell, bool):
                                values.append(float(cell))
                workbook.close()

            if not values:
                raise ValueError("No numeric values were found in the selected file.")
            self.stats_input.delete("1.0", "end")
            self.stats_input.insert("1.0", ", ".join(fmt(v) for v in values))
            self.notebook.select(self.notebook.tabs()[self._tab_index("Statistics")])
            self._calculate_stats()
            self.data_center_status.config(
                text=f"Imported {len(values):,} numeric value(s) from {Path(filename).name}."
            )
        except Exception as exc:
            self._show_error(exc)

    def _tab_index(self, tab_name):
        for index, tab_id in enumerate(self.notebook.tabs()):
            if self.notebook.tab(tab_id, "text") == tab_name:
                return index
        return 0

    def _current_statistics_rows(self):
        raw = self.stats_input.get("1.0", "end").replace(",", " ").split()
        values = [float(item) for item in raw]
        if not values:
            raise ValueError("There are no statistics values to export.")
        ordered = sorted(values)
        mode_text = ", ".join(fmt(v) for v in statistics.multimode(values))
        q1 = statistics.median(ordered[:len(ordered)//2]) if len(ordered) > 1 else ordered[0]
        q3 = statistics.median(ordered[(len(ordered)+1)//2:]) if len(ordered) > 1 else ordered[0]
        metrics = [
            ("Count", len(values)),
            ("Sum", sum(values)),
            ("Mean", statistics.mean(values)),
            ("Median", statistics.median(values)),
            ("Mode", mode_text),
            ("Minimum", min(values)),
            ("Maximum", max(values)),
            ("Range", max(values) - min(values)),
            ("Population variance", statistics.pvariance(values)),
            ("Population standard deviation", statistics.pstdev(values)),
            ("Q1", q1),
            ("Q3", q3),
        ]
        return values, metrics

    def _export_statistics(self):
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            parent=self, defaultextension=".xlsx",
            initialfile="ProCalc_Statistics_Report.xlsx",
            filetypes=[
                ("Excel workbook", "*.xlsx"),
                ("CSV file", "*.csv"),
                ("PDF report", "*.pdf")
            ]
        )
        if not filename:
            return
        try:
            values, metrics = self._current_statistics_rows()
            suffix = Path(filename).suffix.lower()
            if suffix == ".csv":
                with open(filename, "w", newline="", encoding="utf-8-sig") as stream:
                    writer = csv.writer(stream)
                    writer.writerow(["ProCalc Suite — Statistics Report"])
                    writer.writerow(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                    writer.writerow([])
                    writer.writerow(["Metric", "Value"])
                    writer.writerows(metrics)
                    writer.writerow([])
                    writer.writerow(["Input values"])
                    writer.writerow(values)
            elif suffix == ".pdf":
                from reportlab.lib import colors
                from reportlab.lib.pagesizes import A4
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
                from reportlab.lib.styles import getSampleStyleSheet
                from reportlab.lib.units import mm
                doc = SimpleDocTemplate(filename, pagesize=A4,
                                        rightMargin=18*mm, leftMargin=18*mm,
                                        topMargin=18*mm, bottomMargin=18*mm)
                styles = getSampleStyleSheet()
                story = [
                    Paragraph("ProCalc Suite — Statistics Report", styles["Title"]),
                    Paragraph(f"Generated: {datetime.now():%d %b %Y, %H:%M}", styles["Normal"]),
                    Spacer(1, 12),
                    Paragraph("Summary Metrics", styles["Heading2"])
                ]
                table_data = [["Metric", "Value"]] + [[k, str(v)] for k, v in metrics]
                table = Table(table_data, colWidths=[75*mm, 85*mm], repeatRows=1)
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12304A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]))
                story.extend([table, Spacer(1, 14),
                              Paragraph("Input Values", styles["Heading2"]),
                              Paragraph(", ".join(fmt(v) for v in values), styles["BodyText"])])
                doc.build(story)
            else:
                from openpyxl import Workbook
                from openpyxl.styles import Font, PatternFill, Alignment
                workbook = Workbook()
                summary = workbook.active
                summary.title = "Statistics"
                summary.append(["ProCalc Suite — Statistics Report"])
                summary.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                summary.append([])
                summary.append(["Metric", "Value"])
                for row in metrics:
                    summary.append(list(row))
                summary.freeze_panes = "A5"
                summary.column_dimensions["A"].width = 34
                summary.column_dimensions["B"].width = 24
                for cell in summary[4]:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill("solid", fgColor="12304A")
                    cell.alignment = Alignment(horizontal="center")
                raw_sheet = workbook.create_sheet("Input Data")
                raw_sheet.append(["Value"])
                for value in values:
                    raw_sheet.append([value])
                raw_sheet.column_dimensions["A"].width = 20
                raw_sheet.freeze_panes = "A2"
                workbook.save(filename)
            messagebox.showinfo("Export complete", f"Statistics report saved to:\n{filename}", parent=self)
        except ImportError as exc:
            self._show_error(exc)
        except Exception as exc:
            self._show_error(exc)

    def _backup_activity(self):
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            parent=self, defaultextension=".json",
            initialfile="ProCalc_Activity_Backup.json",
            filetypes=[("JSON backup", "*.json")]
        )
        if not filename:
            return
        try:
            payload = {
                "app": "ProCalc Suite",
                "backup_created": datetime.now().isoformat(timespec="seconds"),
                "activity": self.activity
            }
            Path(filename).write_text(json.dumps(payload, indent=2, ensure_ascii=False),
                                      encoding="utf-8")
            messagebox.showinfo("Backup complete", f"Backup saved to:\n{filename}", parent=self)
        except Exception as exc:
            self._show_error(exc)

    def _restore_activity(self):
        from tkinter import filedialog
        filename = filedialog.askopenfilename(
            parent=self, title="Restore ProCalc activity backup",
            filetypes=[("JSON backup", "*.json"), ("All files", "*.*")]
        )
        if not filename:
            return
        try:
            payload = json.loads(Path(filename).read_text(encoding="utf-8"))
            records = payload.get("activity") if isinstance(payload, dict) else payload
            if not isinstance(records, list):
                raise ValueError("This file does not contain a valid ProCalc activity backup.")
            cleaned = []
            for record in records:
                if isinstance(record, dict) and all(k in record for k in ("timestamp", "category", "description", "result")):
                    cleaned.append({k: str(record[k]) for k in ("timestamp", "category", "description", "result")})
            if not cleaned:
                raise ValueError("No valid activity records were found in the backup.")
            if not messagebox.askyesno(
                "Restore activity",
                f"Import {len(cleaned)} record(s)? Existing activity will be retained and merged.",
                parent=self
            ):
                return
            self.activity = (self.activity + cleaned)[-500:]
            self._save_activity()
            self._refresh_activity_view()
            messagebox.showinfo("Restore complete", f"Restored {len(cleaned)} activity record(s).", parent=self)
        except Exception as exc:
            self._show_error(exc)

    def _export_graph_png(self):
        from tkinter import filedialog
        fig = getattr(self, "last_graph_fig", None)
        if fig is None:
            messagebox.showwarning("No graph available", "Plot a graph first, then export it.", parent=self)
            return
        filename = filedialog.asksaveasfilename(
            parent=self, defaultextension=".png",
            initialfile="ProCalc_Graph.png",
            filetypes=[("PNG image", "*.png")]
        )
        if not filename:
            return
        try:
            fig.savefig(filename, dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
            messagebox.showinfo("Export complete", f"Graph image saved to:\n{filename}", parent=self)
        except Exception as exc:
            self._show_error(exc)

    def _build_activity_tab(self):
        tab = self._tab("Activity Log")
        self._section_title(tab, "Saved Activity Log",
                            "Calculations are stored locally on this computer in your user profile.")
        columns = ("timestamp", "category", "description", "result")
        self.activity_tree = ttk.Treeview(tab, columns=columns, show="headings", height=18)
        for col, title, width in [
            ("timestamp", "DATE / TIME", 155), ("category", "MODULE", 100),
            ("description", "INPUT / DETAILS", 300), ("result", "RESULT", 420)
        ]:
            self.activity_tree.heading(col, text=title)
            self.activity_tree.column(col, width=width, anchor="w")
        self.activity_tree.pack(fill="both", expand=True)
        buttons = tk.Frame(tab, bg=BG)
        buttons.pack(fill="x", pady=10)
        ttk.Button(buttons, text="Refresh", style="Soft.TButton",
                   command=self._refresh_activity_view).pack(side="left")
        ttk.Button(buttons, text="Clear saved log", style="Soft.TButton",
                   command=self._clear_activity).pack(side="left", padx=8)

    def _refresh_activity_view(self):
        if not hasattr(self, "activity_tree"):
            return
        for item in self.activity_tree.get_children():
            self.activity_tree.delete(item)
        for item in reversed(self.activity[-500:]):
            self.activity_tree.insert("", "end", values=(
                item.get("timestamp", ""), item.get("category", ""),
                item.get("description", ""), item.get("result", "")
            ))
        if hasattr(self, "dashboard_counts"):
            self.dashboard_counts["SAVED ACTIVITIES"].config(text=str(len(self.activity)))

    def _clear_activity(self):
        if messagebox.askyesno("Clear activity", "Delete all locally saved activity records?", parent=self):
            self.activity = []
            self._save_activity()
            self._refresh_activity_view()

    def _theme_mode_label(self):
        return "Screen mode: Dark" if BG == "#101827" else "Screen mode: Light"

    def _toggle_theme(self):
        global BG, PANEL, PANEL_ALT, TEXT, MUTED, ACCENT, ACCENT_DARK, GREEN, INPUT_BG
        selected_tab = self.notebook.index(self.notebook.select())
        if BG == "#101827":
            BG, PANEL, PANEL_ALT = "#F3F6FA", "#FFFFFF", "#E5ECF4"
            TEXT, MUTED, ACCENT, ACCENT_DARK, GREEN = "#172338", "#52647A", "#0284C7", "#0369A1", "#047857"
            INPUT_BG = "#FFFFFF"
        else:
            BG, PANEL, PANEL_ALT = "#101827", "#182438", "#1E2D44"
            TEXT, MUTED, ACCENT, ACCENT_DARK, GREEN = "#EAF0F8", "#9FB0C7", "#38BDF8", "#0EA5E9", "#34D399"
            INPUT_BG = "#0D1726"
        self.configure(bg=BG)
        # Rebuild the current window to apply the palette consistently.
        for child in self.winfo_children():
            child.destroy()
        self._configure_style()
        self._build_shell()
        self.activity_tree = None
        self._add_enterprise_tabs()
        self._add_enterprise_toolbar()
        self._refresh_activity_view()
        if selected_tab < self.notebook.index("end"):
            self.notebook.select(selected_tab)

    def _export_rows(self):
        rows = [["Timestamp", "Module", "Description", "Result"]]
        for item in self.activity:
            rows.append([item.get("timestamp", ""), item.get("category", ""),
                         item.get("description", ""), item.get("result", "")])
        return rows

    def _export_excel(self):
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            parent=self, defaultextension=".xlsx",
            filetypes=[("Excel workbook", "*.xlsx"), ("CSV file", "*.csv")],
            initialfile="ProCalc_Activity_Report.xlsx")
        if not filename:
            return
        try:
            if filename.lower().endswith(".csv"):
                with open(filename, "w", newline="", encoding="utf-8-sig") as f:
                    csv.writer(f).writerows(self._export_rows())
            else:
                from openpyxl import Workbook
                from openpyxl.styles import Font, PatternFill, Alignment
                wb = Workbook()
                ws = wb.active
                ws.title = "Activity Log"
                for row in self._export_rows():
                    ws.append(row)
                for cell in ws[1]:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill("solid", fgColor="12304A")
                    cell.alignment = Alignment(horizontal="center")
                ws.freeze_panes = "A2"
                ws.auto_filter.ref = ws.dimensions
                for column, width in {"A": 22, "B": 16, "C": 48, "D": 70}.items():
                    ws.column_dimensions[column].width = width
                wb.save(filename)
            messagebox.showinfo("Export complete", f"Report saved to:\n{filename}", parent=self)
        except ImportError:
            messagebox.showerror("Excel dependency missing",
                                 "Install Excel export support:\n\npip install openpyxl", parent=self)
        except Exception as exc:
            self._show_error(exc)

    def _export_pdf(self):
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            parent=self, defaultextension=".pdf",
            filetypes=[("PDF document", "*.pdf")],
            initialfile="ProCalc_Activity_Report.pdf")
        if not filename:
            return
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import mm
            doc = SimpleDocTemplate(filename, pagesize=landscape(A4),
                                    rightMargin=14*mm, leftMargin=14*mm,
                                    topMargin=14*mm, bottomMargin=14*mm)
            styles = getSampleStyleSheet()
            story = [Paragraph("ProCalc Enterprise — Activity Report", styles["Title"]),
                     Paragraph(f"Generated: {datetime.now():%d %b %Y, %H:%M}", styles["Normal"]),
                     Spacer(1, 12)]
            data = self._export_rows()
            safe_data = [[str(cell)[:180] for cell in row] for row in data]
            table = Table(safe_data, repeatRows=1, colWidths=[38*mm, 25*mm, 90*mm, 105*mm])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12304A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#F1F5F9")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.append(table)
            doc.build(story)
            messagebox.showinfo("Export complete", f"PDF report saved to:\n{filename}", parent=self)
        except ImportError:
            messagebox.showerror("PDF dependency missing",
                                 "Install PDF export support:\n\npip install reportlab", parent=self)
        except Exception as exc:
            self._show_error(exc)



# Capture successful calculations from the original modules in the enterprise log.
def _wrap_logged(method_name, category, describe):
    original = getattr(ProCalcEnterprise, method_name)
    def wrapped(self, *args, **kwargs):
        before = None
        try:
            before = describe(self)
        except Exception:
            pass
        result = original(self, *args, **kwargs)
        try:
            after = describe(self)
            if after and after != before:
                self._log_activity(category, before or "Calculation", after)
        except Exception:
            pass
        return result
    setattr(ProCalcEnterprise, method_name, wrapped)

_wrap_logged("_calculate_bmi", "BMI",
             lambda self: f"Weight {self.bmi_weight.get()}, height {self.bmi_height.get()} → BMI {self.bmi_result.cget('text')}")
_wrap_logged("_calculate_age", "Age",
             lambda self: f"DOB {self.dob_var.get()}, as of {self.asof_var.get()} → {self.age_output.cget('text')}")
_wrap_logged("_calculate_stats", "Statistics",
             lambda self: f"Data: {self.stats_input.get('1.0', 'end').strip()[:100]} → mean {self.stats_values['Mean'].cget('text')}")
_wrap_logged("_calculate_emi", "Loan EMI",
             lambda self: f"Principal ₹{self.emi_principal.get()}, rate {self.emi_rate.get()}%, tenure {self.emi_years.get()} years → EMI {self.emi_labels['Monthly EMI'].cget('text')}")
_wrap_logged("_convert_units", "Unit Converter",
             lambda self: f"{self.conv_value.get()} {self.conv_from.get()} → {self.conv_result.cget('text')}")
_wrap_logged("_calculate", "Scientific",
             lambda self: f"Expression result: {self.calc_var.get()}")


# -------------------- V3: Analytics, report designer and filtered exports --------------------

def _v3_install(self):
    """Add the V3 analytics and report-design workspace."""
    self._build_insights_tab()

def _v3_build_insights_tab(self):
    tab = ttk.Frame(self.notebook, padding=18)
    self.notebook.add(tab, text="Insights & Reports")
    self.insights_tab = tab

    ttk.Label(tab, text="Analytics & Report Studio",
              font=("Segoe UI Semibold", 20), background=BG,
              foreground=TEXT).pack(anchor="w")
    ttk.Label(tab, text="Explore calculation activity, filter by date/module, and create export-ready reports.",
              style="Sub.TLabel").pack(anchor="w", pady=(3, 12))

    filters = tk.Frame(tab, bg=PANEL, padx=12, pady=12)
    filters.pack(fill="x", pady=(0, 12))
    self.report_start_var = tk.StringVar(value=(date.today().replace(day=1)).isoformat())
    self.report_end_var = tk.StringVar(value=date.today().isoformat())
    categories = sorted({str(x.get("category", "")) for x in self.activity if x.get("category")})
    self.report_module_var = tk.StringVar(value="All modules")
    self.report_title_var = tk.StringVar(value="ProCalc Calculation Activity Report")
    self.report_chart_var = tk.BooleanVar(value=True)

    tk.Label(filters, text="FROM (YYYY-MM-DD)", bg=PANEL, fg=MUTED).grid(row=0, column=0, sticky="w")
    ttk.Entry(filters, textvariable=self.report_start_var, width=15).grid(row=1, column=0, padx=(0, 10), sticky="w")
    tk.Label(filters, text="TO (YYYY-MM-DD)", bg=PANEL, fg=MUTED).grid(row=0, column=1, sticky="w")
    ttk.Entry(filters, textvariable=self.report_end_var, width=15).grid(row=1, column=1, padx=(0, 10), sticky="w")
    tk.Label(filters, text="MODULE", bg=PANEL, fg=MUTED).grid(row=0, column=2, sticky="w")
    self.report_module_combo = ttk.Combobox(
        filters, textvariable=self.report_module_var,
        values=["All modules"] + categories, state="readonly", width=20
    )
    self.report_module_combo.grid(row=1, column=2, padx=(0, 10), sticky="w")
    ttk.Button(filters, text="Apply Filters", style="Accent.TButton",
               command=self._v3_refresh_insights).grid(row=1, column=3, padx=4)
    ttk.Button(filters, text="Reset", style="Soft.TButton",
               command=self._v3_reset_filters).grid(row=1, column=4, padx=4)

    metrics = tk.Frame(tab, bg=BG)
    metrics.pack(fill="x", pady=(0, 12))
    self.v3_metric_labels = {}
    for key, label in [("records", "FILTERED RECORDS"), ("modules", "MODULES USED"),
                       ("today", "TODAY'S ACTIVITY"), ("top", "MOST USED MODULE")]:
        card = tk.Frame(metrics, bg=PANEL, padx=13, pady=12)
        card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(card, text=label, bg=PANEL, fg=MUTED,
                 font=("Segoe UI Semibold", 8)).pack(anchor="w")
        value = tk.Label(card, text="—", bg=PANEL, fg=GREEN,
                         font=("Segoe UI Semibold", 16))
        value.pack(anchor="w", pady=(6, 0))
        self.v3_metric_labels[key] = value

    body = tk.Frame(tab, bg=BG)
    body.pack(fill="both", expand=True)
    left = tk.Frame(body, bg=PANEL, padx=12, pady=12)
    left.pack(side="left", fill="both", expand=True, padx=(0, 8))
    right = tk.Frame(body, bg=PANEL, padx=12, pady=12, width=330)
    right.pack(side="right", fill="y")
    right.pack_propagate(False)

    tk.Label(left, text="ACTIVITY TREND & MODULE BREAKDOWN",
             bg=PANEL, fg=TEXT, font=("Segoe UI Semibold", 10)).pack(anchor="w")
    self.v3_chart_host = tk.Frame(left, bg=PANEL)
    self.v3_chart_host.pack(fill="both", expand=True, pady=(8, 0))

    tk.Label(right, text="REPORT DESIGNER", bg=PANEL, fg=ACCENT,
             font=("Segoe UI Semibold", 11)).pack(anchor="w", pady=(0, 10))
    tk.Label(right, text="Report title", bg=PANEL, fg=MUTED).pack(anchor="w")
    ttk.Entry(right, textvariable=self.report_title_var).pack(fill="x", pady=(4, 10))
    ttk.Checkbutton(right, text="Include charts in PDF report",
                    variable=self.report_chart_var).pack(anchor="w", pady=(0, 10))
    ttk.Label(right, text="Choose a format to export the filtered records and summary.",
              style="Sub.TLabel", wraplength=280).pack(anchor="w", pady=(0, 10))
    ttk.Button(right, text="Export PDF Report", style="Accent.TButton",
               command=lambda: self._v3_export_report("pdf")).pack(fill="x", pady=3)
    ttk.Button(right, text="Export Excel Workbook", style="Soft.TButton",
               command=lambda: self._v3_export_report("xlsx")).pack(fill="x", pady=3)
    ttk.Button(right, text="Export CSV Data", style="Soft.TButton",
               command=lambda: self._v3_export_report("csv")).pack(fill="x", pady=3)
    ttk.Separator(right).pack(fill="x", pady=12)
    tk.Label(right, text="INDIVIDUAL CALCULATION REPORT",
             bg=PANEL, fg=ACCENT, font=("Segoe UI Semibold", 9)).pack(anchor="w")
    ttk.Label(right, text="Select a record in Activity Log, then return here and export its detail report.",
              style="Sub.TLabel", wraplength=280).pack(anchor="w", pady=(5, 8))
    ttk.Button(right, text="Export Selected Calculation",
               style="Soft.TButton",
               command=self._v3_export_selected).pack(fill="x")
    self.v3_status = tk.Label(tab, text="Ready. Use the date and module filters to update the report.",
                              bg=BG, fg=MUTED, anchor="w")
    self.v3_status.pack(fill="x", pady=(8, 0))
    self._v3_refresh_insights()

def _v3_reset_filters(self):
    self.report_start_var.set("")
    self.report_end_var.set("")
    self.report_module_var.set("All modules")
    self._v3_refresh_insights()

def _v3_filtered_activity(self):
    start_text = self.report_start_var.get().strip()
    end_text = self.report_end_var.get().strip()
    try:
        start_date = datetime.strptime(start_text, "%Y-%m-%d").date() if start_text else None
        end_date = datetime.strptime(end_text, "%Y-%m-%d").date() if end_text else None
    except ValueError:
        raise ValueError("Enter dates in YYYY-MM-DD format, for example 2026-12-01.")
    if start_date and end_date and start_date > end_date:
        raise ValueError("The start date must not be later than the end date.")

    selected_module = self.report_module_var.get()
    filtered = []
    for item in self.activity:
        try:
            stamp = datetime.strptime(str(item.get("timestamp", "")), "%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
        if start_date and stamp.date() < start_date:
            continue
        if end_date and stamp.date() > end_date:
            continue
        if selected_module not in ("", "All modules") and item.get("category") != selected_module:
            continue
        filtered.append(item)
    return filtered

def _v3_refresh_insights(self):
    try:
        rows = self._v3_filtered_activity()
        counts = {}
        daily = {}
        today_count = 0
        today_value = date.today().isoformat()
        for item in rows:
            module = str(item.get("category", "Other"))
            counts[module] = counts.get(module, 0) + 1
            day = str(item.get("timestamp", ""))[:10]
            daily[day] = daily.get(day, 0) + 1
            if day == today_value:
                today_count += 1
        top_module = max(counts, key=counts.get) if counts else "—"
        values = {
            "records": str(len(rows)),
            "modules": str(len(counts)),
            "today": str(today_count),
            "top": top_module
        }
        for key, value in values.items():
            self.v3_metric_labels[key].config(text=value)
        self._v3_draw_charts(counts, daily)
        self.v3_status.config(text=f"Showing {len(rows)} record(s).")
        # Keep the module selector in sync with newly encountered modules.
        modules = sorted({str(x.get("category", "")) for x in self.activity if x.get("category")})
        self.report_module_combo.configure(values=["All modules"] + modules)
    except Exception as exc:
        self._show_error(exc)

def _v3_draw_charts(self, counts, daily):
    for child in self.v3_chart_host.winfo_children():
        child.destroy()
    try:
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        fig = Figure(figsize=(7.0, 3.5), dpi=90, facecolor=PANEL)
        ax1 = fig.add_subplot(121)
        ax2 = fig.add_subplot(122)
        for ax in (ax1, ax2):
            ax.set_facecolor(PANEL)
            ax.tick_params(colors=TEXT, labelsize=7)
            for spine in ax.spines.values():
                spine.set_color(MUTED)
        if counts:
            names = list(counts.keys())
            vals = [counts[n] for n in names]
            ax1.bar(names, vals)
            ax1.set_title("By module", color=TEXT, fontsize=9)
            ax1.tick_params(axis="x", labelrotation=35)
        else:
            ax1.text(.5, .5, "No activity", color=TEXT, ha="center", va="center")
            ax1.set_title("By module", color=TEXT, fontsize=9)
        if daily:
            days = sorted(daily)
            ax2.plot(days, [daily[d] for d in days], marker="o")
            ax2.set_title("Daily activity", color=TEXT, fontsize=9)
            ax2.tick_params(axis="x", labelrotation=45)
        else:
            ax2.text(.5, .5, "No activity", color=TEXT, ha="center", va="center")
            ax2.set_title("Daily activity", color=TEXT, fontsize=9)
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.v3_chart_host)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self.v3_figure = fig
    except ImportError:
        tk.Label(self.v3_chart_host,
                 text="Install matplotlib to display dashboard charts:\npip install matplotlib",
                 bg=PANEL, fg=MUTED, justify="left").pack(anchor="w", pady=20)

def _v3_export_report(self, file_type):
    from tkinter import filedialog
    try:
        rows = self._v3_filtered_activity()
        if not rows:
            raise ValueError("No activity records match the selected filters.")
        extensions = {"pdf": ".pdf", "xlsx": ".xlsx", "csv": ".csv"}
        filetypes = {"pdf": [("PDF report", "*.pdf")],
                     "xlsx": [("Excel workbook", "*.xlsx")],
                     "csv": [("CSV file", "*.csv")]}
        filename = filedialog.asksaveasfilename(
            parent=self, defaultextension=extensions[file_type],
            initialfile=f"ProCalc_Report_{date.today().isoformat()}{extensions[file_type]}",
            filetypes=filetypes[file_type]
        )
        if not filename:
            return
        title = self.report_title_var.get().strip() or "ProCalc Activity Report"
        counts = {}
        for item in rows:
            cat = str(item.get("category", "Other"))
            counts[cat] = counts.get(cat, 0) + 1

        if file_type == "csv":
            with open(filename, "w", newline="", encoding="utf-8-sig") as stream:
                writer = csv.writer(stream)
                writer.writerow([title])
                writer.writerow(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                writer.writerow(["Date from", self.report_start_var.get() or "All"])
                writer.writerow(["Date to", self.report_end_var.get() or "All"])
                writer.writerow(["Module", self.report_module_var.get()])
                writer.writerow([])
                writer.writerow(["Timestamp", "Module", "Description", "Result"])
                for item in rows:
                    writer.writerow([item.get(k, "") for k in ("timestamp", "category", "description", "result")])
        elif file_type == "xlsx":
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            wb = Workbook()
            summary = wb.active
            summary.title = "Summary"
            summary.append([title])
            summary.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            summary.append(["Date from", self.report_start_var.get() or "All"])
            summary.append(["Date to", self.report_end_var.get() or "All"])
            summary.append(["Module filter", self.report_module_var.get()])
            summary.append([])
            summary.append(["Module", "Count"])
            for cat, count in sorted(counts.items()):
                summary.append([cat, count])
            detail = wb.create_sheet("Activity Details")
            detail.append(["Timestamp", "Module", "Description", "Result"])
            for item in rows:
                detail.append([item.get(k, "") for k in ("timestamp", "category", "description", "result")])
            for ws in wb.worksheets:
                ws.freeze_panes = "A2"
                ws.auto_filter.ref = ws.dimensions if ws.title == "Activity Details" else f"A7:B{ws.max_row}"
                for cell in ws[1]:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill("solid", fgColor="12304A")
                for col, width in {"A": 24, "B": 20, "C": 58, "D": 70}.items():
                    ws.column_dimensions[col].width = width
            wb.save(filename)
        else:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import mm
            import tempfile, os
            doc = SimpleDocTemplate(filename, pagesize=landscape(A4),
                                    rightMargin=12*mm, leftMargin=12*mm,
                                    topMargin=12*mm, bottomMargin=12*mm)
            styles = getSampleStyleSheet()
            story = [Paragraph(title.replace("&", "&amp;"), styles["Title"]),
                     Paragraph(f"Generated: {datetime.now():%d %b %Y, %H:%M}", styles["Normal"]),
                     Paragraph(f"Period: {self.report_start_var.get() or 'All'} to {self.report_end_var.get() or 'All'} | Module: {self.report_module_var.get()}",
                               styles["Normal"]),
                     Spacer(1, 10),
                     Paragraph("Summary by Module", styles["Heading2"])]
            summary_data = [["Module", "Calculations"]] + [[k, str(v)] for k, v in sorted(counts.items())]
            summary_table = Table(summary_data, colWidths=[65*mm, 35*mm])
            summary_table.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#12304A")),
                ("TEXTCOLOR", (0,0), (-1,0), colors.white),
                ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#CBD5E1")),
                ("PADDING", (0,0), (-1,-1), 5)
            ]))
            story.extend([summary_table, Spacer(1, 10)])
            if self.report_chart_var.get() and hasattr(self, "v3_figure"):
                try:
                    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
                    tmp.close()
                    self.v3_figure.savefig(tmp.name, dpi=140, bbox_inches="tight")
                    story.append(RLImage(tmp.name, width=230*mm, height=105*mm))
                    self._v3_temp_chart_path = tmp.name
                except Exception:
                    pass
            story.extend([Spacer(1, 10), Paragraph("Calculation Details", styles["Heading2"])])
            data = [["Timestamp", "Module", "Description", "Result"]]
            for item in rows:
                data.append([str(item.get("timestamp", "")),
                             str(item.get("category", "")),
                             str(item.get("description", ""))[:180],
                             str(item.get("result", ""))[:180]])
            table = Table(data, repeatRows=1, colWidths=[38*mm, 25*mm, 95*mm, 95*mm])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#12304A")),
                ("TEXTCOLOR", (0,0), (-1,0), colors.white),
                ("FONTSIZE", (0,0), (-1,-1), 7),
                ("GRID", (0,0), (-1,-1), .3, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0,0), (-1,-1), "TOP"),
                ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F1F5F9")]),
                ("PADDING", (0,0), (-1,-1), 4)
            ]))
            story.append(table)
            doc.build(story)
            temp_path = getattr(self, "_v3_temp_chart_path", None)
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)
                self._v3_temp_chart_path = None
        self.v3_status.config(text=f"Report exported: {filename}")
        messagebox.showinfo("Report created", f"Report saved successfully:\n{filename}", parent=self)
    except ImportError as exc:
        self._show_error(exc)
    except Exception as exc:
        self._show_error(exc)

def _v3_export_selected(self):
    from tkinter import filedialog
    try:
        selection = self.activity_tree.selection() if hasattr(self, "activity_tree") else ()
        if not selection:
            raise ValueError("Open Activity Log and select one calculation record first.")
        values = self.activity_tree.item(selection[0], "values")
        if not values or len(values) < 4:
            raise ValueError("The selected activity record could not be read.")
        record = dict(zip(("timestamp", "category", "description", "result"), values))
        filename = filedialog.asksaveasfilename(
            parent=self, defaultextension=".pdf",
            initialfile=f"ProCalc_{str(record['category']).replace(' ', '_')}_Detail.pdf",
            filetypes=[("PDF report", "*.pdf"), ("Excel workbook", "*.xlsx"), ("CSV file", "*.csv")]
        )
        if not filename:
            return
        suffix = Path(filename).suffix.lower()
        if suffix == ".csv":
            with open(filename, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["Field", "Value"])
                writer.writerows(record.items())
        elif suffix == ".xlsx":
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill
            wb = Workbook()
            ws = wb.active
            ws.title = "Calculation Detail"
            ws.append(["Field", "Value"])
            for row in record.items():
                ws.append(list(row))
            for cell in ws[1]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="12304A")
            ws.column_dimensions["A"].width = 22
            ws.column_dimensions["B"].width = 90
            wb.save(filename)
        else:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import mm
            styles = getSampleStyleSheet()
            story = [Paragraph("ProCalc — Individual Calculation Report", styles["Title"]),
                     Paragraph(f"Generated: {datetime.now():%d %b %Y, %H:%M}", styles["Normal"]),
                     Spacer(1, 16)]
            data = [["Field", "Details"]] + [[k.title(), str(v)] for k, v in record.items()]
            table = Table(data, colWidths=[42*mm, 125*mm])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#12304A")),
                ("TEXTCOLOR", (0,0), (-1,0), colors.white),
                ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0,0), (-1,-1), "TOP"),
                ("PADDING", (0,0), (-1,-1), 8)
            ]))
            story.append(table)
            SimpleDocTemplate(filename, pagesize=A4).build(story)
        messagebox.showinfo("Calculation report", f"Individual report saved:\n{filename}", parent=self)
    except ImportError as exc:
        self._show_error(exc)
    except Exception as exc:
        self._show_error(exc)

# Attach V3 methods to the enterprise class without changing the existing V2 modules.
ProCalcEnterprise._build_insights_tab = _v3_build_insights_tab
ProCalcEnterprise._v3_reset_filters = _v3_reset_filters
ProCalcEnterprise._v3_filtered_activity = _v3_filtered_activity
ProCalcEnterprise._v3_refresh_insights = _v3_refresh_insights
ProCalcEnterprise._v3_draw_charts = _v3_draw_charts
ProCalcEnterprise._v3_export_report = _v3_export_report
ProCalcEnterprise._v3_export_selected = _v3_export_selected

_original_add_enterprise_tabs_v3 = ProCalcEnterprise._add_enterprise_tabs
def _add_enterprise_tabs_v3(self):
    _original_add_enterprise_tabs_v3(self)
    self._build_insights_tab()
ProCalcEnterprise._add_enterprise_tabs = _add_enterprise_tabs_v3


if __name__ == "__main__":
    app = ProCalcEnterprise()
    app.mainloop()
