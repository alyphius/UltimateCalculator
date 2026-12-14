import customtkinter as ctk

from core.safe_eval import CalcError, evaluate, format_number
from ui import theme


class ScientificPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.angle = "DEG"
        self.memory = 0.0
        self.ans = 0
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0, minsize=290)
        self.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(self)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(3, weight=1)

        self.var = ctk.StringVar()
        self.entry = ctk.CTkEntry(left, textvariable=self.var, font=("Segoe UI", 28), height=64, justify="right")
        self.entry.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 4))
        self.entry.bind("<Return>", lambda e: self.equals())
        self.entry.bind("<Escape>", lambda e: self.clear())
        self.preview = ctk.CTkLabel(left, text="", anchor="e", font=("Segoe UI", 16), text_color=("gray35", "gray65"))
        self.preview.grid(row=1, column=0, sticky="ew", padx=16)
        self.var.trace_add("write", lambda *a: self._update_preview())
        self.status = ctk.CTkLabel(left, text="DEG", anchor="w", font=("Segoe UI", 12, "bold"), text_color=("gray35", "gray65"))
        self.status.grid(row=2, column=0, sticky="w", padx=16)

        pad = ctk.CTkFrame(left, fg_color="transparent")
        pad.grid(row=3, column=0, sticky="nsew", padx=10, pady=10)
        for c in range(8):
            pad.grid_columnconfigure(c, weight=1, uniform="k")
        for r in range(6):
            pad.grid_rowconfigure(r, weight=1, uniform="r")
        self._build_keys(pad)

        right = ctk.CTkFrame(self)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)
        top = ctk.CTkFrame(right, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 0))
        ctk.CTkLabel(top, text="History", font=ctk.CTkFont(size=16, weight="bold")).pack(side="left")
        ctk.CTkButton(top, text="Clear", width=60, command=self._clear_history, fg_color=theme.accent(),
                      hover_color=theme.accent_hover()).pack(side="right")
        ctk.CTkButton(top, text="Copy", width=60, command=self.copy, fg_color=theme.accent(),
                      hover_color=theme.accent_hover()).pack(side="right", padx=6)
        self.history = ctk.CTkTextbox(right, font=("Consolas", 14), wrap="word")
        self.history.grid(row=1, column=0, sticky="nsew", padx=12, pady=12)
        self.history.configure(state="disabled")
        self.history._textbox.bind("<ButtonRelease-1>", self._reuse)  # click a history line to reuse it
        self.entry.focus_set()

    # ------------------------------------------------------------- keypad
    def _build_keys(self, pad):
        fn = {"fg_color": ("gray75", "gray30"), "hover_color": ("gray65", "gray40"), "text_color": ("black", "white")}
        num = {"fg_color": ("gray85", "gray22"), "hover_color": ("gray75", "gray32"), "text_color": ("black", "white")}
        op = {"fg_color": theme.accent(), "hover_color": theme.accent_hover()}
        red = {"fg_color": "#c0392b", "hover_color": "#962d22"}

        def add(r, c, label, cmd, style, span=1):
            ctk.CTkButton(pad, text=label, command=cmd, font=("Segoe UI", 15), corner_radius=12, **style
                          ).grid(row=r, column=c, columnspan=span, sticky="nsew", padx=2, pady=2)

        put = lambda t: (lambda: self.put(t))
        self.angle_btn = None
        left = [
            [("DEG", self.toggle_angle), ("MC", self.mem_clear), ("MR", self.mem_recall), ("M+", self.mem_add)],
            [("sin", put("sin(")), ("cos", put("cos(")), ("tan", put("tan(")), ("π", put("π"))],
            [("asin", put("asin(")), ("acos", put("acos(")), ("atan", put("atan(")), ("e", put("e"))],
            [("ln", put("ln(")), ("log", put("log(")), ("√", put("√(")), ("x²", put("^2"))],
            [("xʸ", put("^")), ("n!", put("fact(")), ("1/x", put("1/(")), ("|x|", put("abs("))],
            [("nCr", put("nCr(")), ("nPr", put("nPr(")), ("eˣ", put("exp(")), ("Ans", put("ans"))],
        ]
        for r, row in enumerate(left):
            for c, (label, cmd) in enumerate(row):
                add(r, c, label, cmd, fn)
                if label == "DEG":
                    self.angle_btn = pad.grid_slaves(row=r, column=c)[0]
        right = [
            [("AC", self.clear, red), ("⌫", self.backspace, fn), ("(", put("("), fn), (")", put(")"), fn)],
            [("7", put("7"), num), ("8", put("8"), num), ("9", put("9"), num), ("÷", put("÷"), op)],
            [("4", put("4"), num), ("5", put("5"), num), ("6", put("6"), num), ("×", put("×"), op)],
            [("1", put("1"), num), ("2", put("2"), num), ("3", put("3"), num), ("−", put("−"), op)],
            [("0", put("0"), num), (".", put("."), num), ("%", put("%"), fn), ("+", put("+"), op)],
        ]
        for r, row in enumerate(right):
            for c, (label, cmd, style) in enumerate(row):
                add(r, c + 4, label, cmd, style)
        add(5, 4, "=", self.equals, {"fg_color": "#2e9e57", "hover_color": "#237d44"}, span=4)

    # ------------------------------------------------------------ actions
    def put(self, text):
        self.entry.insert("insert", text)
        self.entry.focus_set()

    def backspace(self):
        i = self.entry.index("insert")
        if i > 0:
            self.entry.delete(i - 1, i)
        self.entry.focus_set()

    def clear(self):
        self.var.set("")
        self.preview.configure(text="")

    def toggle_angle(self):
        self.angle = "RAD" if self.angle == "DEG" else "DEG"
        self.angle_btn.configure(text=self.angle)
        self._refresh_status()
        self._update_preview()

    def _refresh_status(self):
        mem = "   M" if self.memory else ""
        self.status.configure(text=self.angle + mem)

    def _current_value(self):
        return evaluate(self.var.get(), {"ans": self.ans}, self.angle)

    def _update_preview(self):
        text = self.var.get().strip()
        if not text:
            self.preview.configure(text="")
            return
        try:
            self.preview.configure(text="= " + format_number(self._current_value()))
        except Exception:  # noqa: BLE001 - incomplete expressions are normal while typing
            self.preview.configure(text="")

    def equals(self):
        expr = self.var.get().strip()
        if not expr:
            return
        try:
            result = self._current_value()
        except CalcError as exc:
            self.preview.configure(text=f"⚠ {exc}")
            return
        text = format_number(result)
        self.ans = result
        self._log(f"{expr}\n   = {text}\n")
        self.var.set(text)
        self.entry.icursor("end")
        self.preview.configure(text="")

    def mem_clear(self):
        self.memory = 0.0
        self._refresh_status()

    def mem_recall(self):
        self.put(format_number(self.memory))

    def mem_add(self):
        try:
            self.memory += float(self._current_value())
            self._refresh_status()
        except CalcError as exc:
            self.preview.configure(text=f"⚠ {exc}")

    def _log(self, text):
        self.history.configure(state="normal")
        self.history.insert("end", text + "\n")
        self.history.see("end")
        self.history.configure(state="disabled")

    def copy(self):
        """Copy the display to the clipboard."""
        self.clipboard_clear()
        self.clipboard_append(self.var.get())

    def _reuse(self, event):
        line = self.history._textbox.get(f"@{event.x},{event.y} linestart", f"@{event.x},{event.y} lineend").strip()
        if line.startswith("="):
            line = line[1:].strip()
        if line:
            self.put(line)

    def _clear_history(self):
        self.history.configure(state="normal")
        self.history.delete("1.0", "end")
        self.history.configure(state="disabled")
