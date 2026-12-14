"""Small reusable widgets and helpers shared by all pages."""
import customtkinter as ctk

from core.safe_eval import CalcError, evaluate

MONO = ("Consolas", 13)


class ResultBox(ctk.CTkTextbox):
    """Read-only, monospaced output area."""

    def __init__(self, master, **kw):
        kw.setdefault("font", MONO)
        kw.setdefault("wrap", "none")
        super().__init__(master, **kw)
        self.configure(state="disabled")

    def show(self, text):
        self.configure(state="normal")
        self.delete("1.0", "end")
        self.insert("1.0", text)
        self.configure(state="disabled")


def safe_run(box, func):
    """Run func() and show its text (or a friendly error) in box."""
    try:
        box.show(func())
    except CalcError as exc:
        box.show(f"⚠ {exc}")
    except Exception as exc:  # noqa: BLE001 - never crash the UI
        box.show(f"⚠ {type(exc).__name__}: {exc}")


class Form(ctk.CTkFrame):
    """Label + input rows laid out on a grid."""

    def __init__(self, master, **kw):
        super().__init__(master, fg_color="transparent", **kw)
        self.grid_columnconfigure(1, weight=1)
        self._row = 0
        self.widgets = {}

    def entry(self, key, default="", width=200):
        ctk.CTkLabel(self, text=key, anchor="w").grid(row=self._row, column=0, sticky="w", padx=(0, 12), pady=4)
        e = ctk.CTkEntry(self, width=width)
        e.insert(0, str(default))
        e.grid(row=self._row, column=1, sticky="w", pady=4)
        self.widgets[key] = e
        self._row += 1
        return e

    def option(self, key, values, default=None, command=None, width=200):
        ctk.CTkLabel(self, text=key, anchor="w").grid(row=self._row, column=0, sticky="w", padx=(0, 12), pady=4)
        om = ctk.CTkOptionMenu(self, values=list(values), command=command, width=width)
        om.set(default if default is not None else list(values)[0])
        om.grid(row=self._row, column=1, sticky="w", pady=4)
        self.widgets[key] = om
        self._row += 1
        return om

    def text(self, key):
        return self.widgets[key].get().strip()

    def num(self, key, default=None):
        raw = self.text(key)
        if not raw:
            if default is not None:
                return default
            raise CalcError(f"“{key}” is required")
        try:
            return float(evaluate(raw))
        except CalcError as exc:
            raise CalcError(f"“{key}”: {exc}") from None


def money(x):
    return f"{x:,.2f}"


def heading(master, text):
    return ctk.CTkLabel(master, text=text, font=ctk.CTkFont(size=22, weight="bold"), anchor="w")
