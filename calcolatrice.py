import os
import sys
import tkinter as tk
from tkinter import messagebox
import ast
import operator
import re


# ============================================================
# RISORSE PYINSTALLER
# ============================================================

def resource_path(relative_path):
    """
    Restituisce il percorso assoluto della risorsa,
    compatibile sia in sviluppo che con PyInstaller (--onefile).
    """

    base_path = getattr(
        sys,
        "_MEIPASS",
        os.path.dirname(os.path.abspath(__file__))
    )

    return os.path.join(
        base_path,
        relative_path
    )


# ============================================================
# CALCOLO SICURO
# ============================================================

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Mod: operator.mod
}


def safe_eval(expression):
    """
    Valuta un'espressione matematica in modo controllato.
    Non utilizza eval() direttamente.
    """

    expression = expression.replace("×", "*")
    expression = expression.replace("÷", "/")
    expression = expression.replace("^", "**")

    try:
        tree = ast.parse(expression, mode="eval")
        return evaluate_node(tree.body)

    except ZeroDivisionError:
        raise

    except Exception:
        raise ValueError("Espressione non valida")


def evaluate_node(node):

    # --------------------------------------------------------
    # Numero
    # --------------------------------------------------------

    if isinstance(node, ast.Constant):

        if isinstance(node.value, (int, float)):
            return node.value

    # --------------------------------------------------------
    # Operazione binaria
    # --------------------------------------------------------

    if isinstance(node, ast.BinOp):

        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        operator_type = type(node.op)

        if operator_type not in OPERATORS:
            raise ValueError()

        # Limite dell'esponente
        if operator_type == ast.Pow:

            if abs(right) > 1000:
                raise ValueError(
                    "Esponente troppo grande."
                )

        return OPERATORS[operator_type](left, right)

    # --------------------------------------------------------
    # +numero / -numero
    # --------------------------------------------------------

    if isinstance(node, ast.UnaryOp):

        operator_type = type(node.op)

        if operator_type not in OPERATORS:
            raise ValueError()

        return OPERATORS[operator_type](
            evaluate_node(node.operand)
        )

    raise ValueError()


# ============================================================
# FORMATTAZIONE ITALIANA
# ============================================================

def format_number_italian(number):
    """
    Converte un numero nel formato italiano.

    Esempi:
        1000000      -> 1.000.000
        3140.5       -> 3.140,5
        -2500000.75  -> -2.500.000,75
    """

    number = str(number)

    # Gestione del segno
    sign = ""

    if number.startswith("-"):
        sign = "-"
        number = number[1:]

    # Separazione parte intera e decimale
    if "." in number:

        integer_part, decimal_part = number.split(".", 1)

    else:

        integer_part = number
        decimal_part = None

    # Separatore delle migliaia
    if len(integer_part) > 3:

        groups = []

        while len(integer_part) > 3:

            groups.insert(
                0,
                integer_part[-3:]
            )

            integer_part = integer_part[:-3]

        groups.insert(
            0,
            integer_part
        )

        integer_part = ".".join(groups)

    # Parte decimale
    if decimal_part is not None:

        return (
            sign
            + integer_part
            + ","
            + decimal_part
        )

    return sign + integer_part


def format_expression_italian(expression):
    """
    Formatta i numeri presenti nell'espressione
    usando la notazione italiana.
    """

    def replace_number(match):

        number = match.group(0)

        return format_number_italian(number)

    return re.sub(
        r"-?\d+(?:\.\d*)?",
        replace_number,
        expression
    )


# ============================================================
# APPLICAZIONE
# ============================================================

class CalculatorApp:

    def __init__(self, root):

        self.root = root

        # ----------------------------------------------------
        # Finestra
        # ----------------------------------------------------

        self.root.title("Calcolatrice")

        icon_file = resource_path("icona.ico")

        if os.path.exists(icon_file):
            self.root.iconbitmap(icon_file)

        self.root.geometry("460x700")
        self.root.minsize(400, 600)

        self.root.configure(
            bg="#121212"
        )

        # ----------------------------------------------------
        # Variabili
        # ----------------------------------------------------

        self.expression = ""

        self.result_shown = False

        self.history_visible = False

        # ----------------------------------------------------
        # Interfaccia
        # ----------------------------------------------------

        self.create_ui()

        # ----------------------------------------------------
        # Tastiera
        # ----------------------------------------------------

        self.bind_keyboard()

    # ========================================================
    # INTERFACCIA
    # ========================================================

    def create_ui(self):

        # ====================================================
        # HEADER
        # ====================================================

        header = tk.Frame(
            self.root,
            bg="#121212"
        )

        header.pack(
            fill="x",
            padx=25,
            pady=(20, 0)
        )

        # ----------------------------------------------------
        # Contenitore titolo
        # ----------------------------------------------------

        title_container = tk.Frame(
            header,
            bg="#121212"
        )

        title_container.pack(
            side="left"
        )

        # Titolo
        title = tk.Label(
            title_container,
            text="Calcolatrice",
            font=("Segoe UI", 20, "bold"),
            fg="#ffffff",
            bg="#121212"
        )

        title.pack(
            anchor="w"
        )

        # Sottotitolo
        subtitle = tk.Label(
            title_container,
            text="Calcoli semplici. Risultati immediati.",
            font=("Segoe UI", 9),
            fg="#888888",
            bg="#121212"
        )

        subtitle.pack(
            anchor="w",
            pady=(2, 0)
        )

        # ----------------------------------------------------
        # Pulsante cronologia
        # ----------------------------------------------------

        self.history_button = tk.Button(
            header,
            text="🕘",
            font=("Segoe UI Emoji", 14),
            fg="#ffffff",
            bg="#1e1e1e",
            activebackground="#333333",
            activeforeground="#ffffff",
            bd=0,
            relief="flat",
            cursor="hand2",
            command=self.toggle_history
        )

        self.history_button.pack(
            side="right",
            ipadx=8,
            ipady=5
        )

        # ====================================================
        # DISPLAY
        # ====================================================

        display_frame = tk.Frame(
            self.root,
            bg="#121212"
        )

        display_frame.pack(
            fill="x",
            padx=25,
            pady=(25, 15)
        )

        display_background = tk.Frame(
            display_frame,
            bg="#1e1e1e"
        )

        display_background.pack(
            fill="x"
        )

        self.display = tk.Label(
            display_background,
            text="",
            font=("Segoe UI", 34, "bold"),
            fg="#ffffff",
            bg="#1e1e1e",
            anchor="e",
            padx=15,
            pady=18
        )

        self.display.pack(
            fill="x"
        )

        # ====================================================
        # CRONOLOGIA
        # ====================================================

        self.history_frame = tk.Frame(
            self.root,
            bg="#121212"
        )

        history_title_frame = tk.Frame(
            self.history_frame,
            bg="#121212"
        )

        history_title_frame.pack(
            fill="x"
        )

        history_label = tk.Label(
            history_title_frame,
            text="Cronologia",
            font=("Segoe UI", 10, "bold"),
            fg="#888888",
            bg="#121212"
        )

        history_label.pack(
            side="left"
        )

        clear_history_button = tk.Button(
            history_title_frame,
            text="Cancella",
            font=("Segoe UI", 9),
            fg="#999999",
            bg="#121212",
            activebackground="#121212",
            activeforeground="#ffffff",
            bd=0,
            relief="flat",
            cursor="hand2",
            command=self.clear_history
        )

        clear_history_button.pack(
            side="right"
        )

        self.history = tk.Listbox(
            self.history_frame,
            height=6,
            bg="#181818",
            fg="#dddddd",
            bd=0,
            highlightthickness=0,
            font=("Segoe UI", 10),
            selectbackground="#333333",
            activestyle="none"
        )

        self.history.pack(
            fill="both",
            expand=True,
            pady=(5, 15)
        )

        # ====================================================
        # PULSANTI
        # ====================================================

        buttons_frame = tk.Frame(
            self.root,
            bg="#121212"
        )

        buttons_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 25)
        )

        buttons = [
            ["C", "⌫", "(", ")"],
            ["7", "8", "9", "÷"],
            ["4", "5", "6", "×"],
            ["1", "2", "3", "-"],
            ["±", "0", ",", "+"],
            ["%", "xʸ", "="]
        ]

        # ====================================================
        # CREAZIONE PULSANTI
        # ====================================================

        for row, values in enumerate(buttons):

            col = 0

            for value in values:

                if value == "=":

                    color = "#4c8bf5"

                elif value in [
                    "÷",
                    "×",
                    "-",
                    "+",
                    "%",
                    "xʸ"
                ]:

                    color = "#2b2b2b"

                elif value in [
                    "C",
                    "⌫"
                ]:

                    color = "#3a1f1f"

                else:

                    color = "#202020"

                colspan = 2 if value == "=" else 1

                button = tk.Button(
                    buttons_frame,
                    text=value,
                    font=("Segoe UI", 16, "bold"),
                    fg="#ffffff",
                    bg=color,
                    activebackground="#444444",
                    activeforeground="#ffffff",
                    bd=0,
                    relief="flat",
                    cursor="hand2",
                    command=lambda v=value:
                    self.button_click(v)
                )

                button.grid(
                    row=row,
                    column=col,
                    columnspan=colspan,
                    sticky="nsew",
                    padx=4,
                    pady=4,
                    ipady=13
                )

                col += colspan

        # Dimensionamento
        for i in range(4):

            buttons_frame.columnconfigure(
                i,
                weight=1,
                uniform="buttons"
            )

        for i in range(len(buttons)):

            buttons_frame.rowconfigure(
                i,
                weight=1
            )

    # ========================================================
    # CRONOLOGIA
    # ========================================================

    def toggle_history(self):

        if self.history_visible:

            self.history_frame.pack_forget()

            self.history_visible = False

        else:

            self.history_frame.pack(
                fill="both",
                expand=True,
                padx=25,
                before=self.root.winfo_children()[-1]
            )

            self.history_visible = True

    def clear_history(self):

        self.history.delete(
            0,
            tk.END
        )

    def add_to_history(self, expression, result):

        expression_display = (
            format_expression_italian(
                expression
            )
        )

        result_display = (
            format_number_italian(
                result
            )
        )

        history_entry = (
            f"{expression_display} = "
            f"{result_display}"
        )

        self.history.insert(
            0,
            history_entry
        )

        # Massimo 20 operazioni
        if self.history.size() > 20:

            self.history.delete(20)

    # ========================================================
    # DISPLAY
    # ========================================================

    def update_display(self):

        formatted_expression = (
            format_expression_italian(
                self.expression
            )
        )

        self.display.config(
            text=formatted_expression
        )

    # ========================================================
    # GESTIONE PULSANTI
    # ========================================================

    def button_click(self, value):

        if value == "C":

            self.clear()
            return

        if value == "⌫":

            self.delete_last()
            return

        if value == "=":

            self.calculate()
            return

        if value == "%":

            self.percent()
            return

        if value == "xʸ":

            self.add_operator("^")
            return

        if value == "±":

            self.change_sign()
            return

        if value == ",":

            self.add_decimal()
            return

        # Dopo un risultato
        if self.result_shown:

            if value in [
                "+",
                "-",
                "×",
                "÷",
                "^"
            ]:

                self.result_shown = False

            else:

                self.expression = ""
                self.result_shown = False

        self.expression += value

        self.update_display()

    # ========================================================
    # NUMERO DECIMALE
    # ========================================================

    def add_decimal(self):

        current_number = re.split(
            r"[+\-×÷^()]",
            self.expression
        )[-1]

        if "." in current_number:
            return

        if not current_number:

            self.expression += "0."

        else:

            self.expression += "."

        self.update_display()

    # ========================================================
    # OPERATORI
    # ========================================================

    def add_operator(self, operator_symbol):

        if not self.expression:
            return

        if self.expression[-1] in "+-×÷^":

            self.expression = (
                self.expression[:-1]
                + operator_symbol
            )

        else:

            self.expression += operator_symbol

        self.result_shown = False

        self.update_display()

    # ========================================================
    # PERCENTUALE
    # ========================================================

    def percent(self):

        if not self.expression:
            return

        try:

            original_expression = self.expression

            # ------------------------------------------------
            # ESPRESSIONE SEMPLICE
            #
            # 2% -> 0,02
            # ------------------------------------------------

            if not re.search(
                r"[+\-×÷]",
                self.expression
            ):

                value = safe_eval(
                    self.expression
                )

                result = value / 100

                self.expression = str(result)

                self.add_to_history(
                    original_expression + "%",
                    result
                )

                self.update_display()

                self.result_shown = True

                return

            # ------------------------------------------------
            # OPERAZIONE CONTESTUALE
            #
            # 22-2%
            # 22+2%
            # 22×2%
            # 22÷2%
            # ------------------------------------------------

            match = re.match(
                r"^(.*?)([+\-×÷])(-?\d+(?:\.\d*)?)$",
                self.expression
            )

            if not match:
                raise ValueError()

            left_expression = match.group(1)

            operation = match.group(2)

            right_expression = match.group(3)

            # Valore a sinistra
            base = safe_eval(
                left_expression
            )

            # Percentuale
            percentage = safe_eval(
                right_expression
            )

            # ------------------------------------------------
            # Calcola il valore percentuale
            # ------------------------------------------------

            percent_value = (
                base * percentage / 100
            )

            # ------------------------------------------------
            # SOMMA
            # ------------------------------------------------

            if operation == "+":

                result = (
                    base + percent_value
                )

            # ------------------------------------------------
            # SOTTRAZIONE
            # ------------------------------------------------

            elif operation == "-":

                result = (
                    base - percent_value
                )

            # ------------------------------------------------
            # MOLTIPLICAZIONE
            # ------------------------------------------------

            elif operation == "×":

                result = (
                    base * percentage / 100
                )

            # ------------------------------------------------
            # DIVISIONE
            # ------------------------------------------------

            elif operation == "÷":

                result = (
                    base / (percentage / 100)
                )

            else:

                raise ValueError()

            # Evita 22.0
            if (
                isinstance(result, float)
                and result.is_integer()
            ):

                result = int(result)

            # ------------------------------------------------
            # CRONOLOGIA
            # ------------------------------------------------

            self.add_to_history(
                original_expression + "%",
                result
            )

            # ------------------------------------------------
            # Risultato
            # ------------------------------------------------

            self.expression = str(result)

            self.update_display()

            self.result_shown = True

        except ZeroDivisionError:

            self.show_error(
                "Non puoi dividere per zero."
            )

        except Exception:

            self.show_error(
                "Percentuale non valida."
            )

    # ========================================================
    # CALCOLO
    # ========================================================

    def calculate(self):

        if not self.expression:
            return

        try:

            original_expression = self.expression

            result = safe_eval(
                self.expression
            )

            # Evita 10.0
            if (
                isinstance(result, float)
                and result.is_integer()
            ):

                result = int(result)

            # ------------------------------------------------
            # Cronologia
            # ------------------------------------------------

            self.add_to_history(
                original_expression,
                result
            )

            # ------------------------------------------------
            # Risultato
            # ------------------------------------------------

            self.expression = str(result)

            self.update_display()

            self.result_shown = True

        except ZeroDivisionError:

            self.show_error(
                "Non puoi dividere per zero."
            )

        except Exception:

            self.show_error(
                "Espressione non valida."
            )

    # ========================================================
    # CAMBIO SEGNO
    # ========================================================

    def change_sign(self):

        if not self.expression:
            return

        try:

            result = safe_eval(
                self.expression
            )

            result = -result

            self.expression = str(result)

            self.update_display()

        except Exception:

            self.show_error(
                "Operazione non valida."
            )

    # ========================================================
    # CANCELLA TUTTO
    # ========================================================

    def clear(self):

        self.expression = ""

        self.result_shown = False

        self.update_display()

    # ========================================================
    # BACKSPACE
    # ========================================================

    def delete_last(self):

        if self.expression:

            self.expression = (
                self.expression[:-1]
            )

        self.update_display()

    # ========================================================
    # ERRORI
    # ========================================================

    def show_error(self, message):

        messagebox.showerror(
            "Errore",
            message
        )

        self.clear()

    # ========================================================
    # TASTIERA
    # ========================================================

    def bind_keyboard(self):

        self.root.bind_all(
            "<KeyPress>",
            self.keyboard_event
        )

    def keyboard_event(self, event):

        key = event.keysym
        char = event.char
        keycode = event.keycode

        # ----------------------------------------------------
        # TASTIERINO NUMERICO
        # ----------------------------------------------------

        keypad_numbers = {
            96: "0",
            97: "1",
            98: "2",
            99: "3",
            100: "4",
            101: "5",
            102: "6",
            103: "7",
            104: "8",
            105: "9"
        }

        if keycode in keypad_numbers:

            self.button_click(
                keypad_numbers[keycode]
            )

            return "break"

        # ----------------------------------------------------
        # INVIO
        # ----------------------------------------------------

        if key in (
            "Return",
            "KP_Enter"
        ):

            self.calculate()

            return "break"

        # ----------------------------------------------------
        # BACKSPACE
        # ----------------------------------------------------

        if key == "BackSpace":

            self.delete_last()

            return "break"

        # ----------------------------------------------------
        # ESC
        # ----------------------------------------------------

        if key == "Escape":

            self.clear()

            return "break"

        # ----------------------------------------------------
        # NUMERI NORMALI
        # ----------------------------------------------------

        if char in "0123456789":

            self.button_click(char)

            return "break"

        # ----------------------------------------------------
        # DECIMALE
        # ----------------------------------------------------

        if (
            char in ".,"
            or key == "KP_Decimal"
            or key == "Delete"
            or key == "KP_Delete"
        ):

            self.button_click(",")

            return "break"

        # ----------------------------------------------------
        # SOMMA
        # ----------------------------------------------------

        if (
            char == "+"
            or key == "KP_Add"
        ):

            self.button_click("+")

            return "break"

        # ----------------------------------------------------
        # SOTTRAZIONE
        # ----------------------------------------------------

        if (
            char == "-"
            or key == "KP_Subtract"
        ):

            self.button_click("-")

            return "break"

        # ----------------------------------------------------
        # MOLTIPLICAZIONE
        # ----------------------------------------------------

        if (
            char == "*"
            or key == "KP_Multiply"
        ):

            self.button_click("×")

            return "break"

        # ----------------------------------------------------
        # DIVISIONE
        # ----------------------------------------------------

        if (
            char == "/"
            or key == "KP_Divide"
        ):

            self.button_click("÷")

            return "break"

        # ----------------------------------------------------
        # ESPONENTE
        # ----------------------------------------------------

        if char == "^":

            self.button_click("xʸ")

            return "break"

        # ----------------------------------------------------
        # PARENTESI APERTA
        # ----------------------------------------------------

        if char == "(":

            self.button_click("(")

            return "break"

        # ----------------------------------------------------
        # PARENTESI CHIUSA
        # ----------------------------------------------------

        if char == ")":

            self.button_click(")")

            return "break"

        # ----------------------------------------------------
        # PERCENTUALE
        # ----------------------------------------------------

        if char == "%":

            self.button_click("%")

            return "break"


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = CalculatorApp(root)

    root.mainloop()
