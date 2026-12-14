import customtkinter as ctk

from core import programmer as prog
from core.safe_eval import CalcError
from ui.widgets import MONO
from ui import theme


class ProgrammerPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.base_name, self.bits_name = "DEC", "DWORD"
        self.value = 0
        self.grid_columnconfigure(0, weight=1)

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(bar, text="Input base").pack(side="left", padx=(0, 8))
        self.base_seg = ctk.CTkSegmentedButton(bar, values=list(prog.BASES), command=self.set_base)
        self.base_seg.set("DEC")
        self.base_seg.pack(side="left", padx=(0, 24))
        ctk.CTkLabel(bar, text="Word size").pack(side="left", padx=(0, 8))
        self.bits_seg = ctk.CTkSegmentedButton(bar, values=list(prog.WORD_SIZES), command=self.set_bits)
        self.bits_seg.set("DWORD")
        self.bits_seg.pack(side="left")

        self.var = ctk.StringVar()
        self.entry = ctk.CTkEntry(self, textvariable=self.var, font=("Consolas", 26), height=60, justify="right")
        self.entry.grid(row=1, column=0, sticky="ew", pady=(12, 4))
        self.entry.bind("<Return>", lambda e: self.equals())
        self.entry.bind("<Escape>", lambda e: self.clear())
        self.var.trace_add("write", lambda *a: self._live())
        self.msg = ctk.CTkLabel(self, text="Type a value or expression, e.g.  FF AND 0F,  1 << 4,  NOT 0", anchor="w",
                                text_color=("gray35", "gray65"))
        self.msg.grid(row=2, column=0, sticky="ew")

        out = ctk.CTkFrame(self)
        out.grid(row=3, column=0, sticky="ew", pady=10)
        out.grid_columnconfigure(1, weight=1)
        self.rows = {}
        for i, name in enumerate(prog.BASES):
            ctk.CTkLabel(out, text=name, width=50, font=("Consolas", 14, "bold")).grid(row=i, column=0, padx=12, pady=3, sticky="w")
            lbl = ctk.CTkLabel(out, text="0", font=("Consolas", 16), anchor="w")
            lbl.grid(row=i, column=1, sticky="w")
            self.rows[name] = lbl
        ctk.CTkLabel(out, text="SIGNED", width=50, font=("Consolas", 14, "bold")).grid(row=4, column=0, padx=12, pady=3, sticky="w")
        self.signed = ctk.CTkLabel(out, text="0", font=("Consolas", 16), anchor="w")
        self.signed.grid(row=4, column=1, sticky="w")
        self.bits = ctk.CTkLabel(self, text="", font=MONO, justify="left", anchor="w")
        self.bits.grid(row=4, column=0, sticky="ew", padx=4)

        pad = ctk.CTkFrame(self, fg_color="transparent")
        pad.grid(row=5, column=0, sticky="nsew", pady=10)
        self.grid_rowconfigure(5, weight=1)
        for c in range(7):
            pad.grid_columnconfigure(c, weight=1, uniform="p")
        for r in range(5):
            pad.grid_rowconfigure(r, weight=1, uniform="q")
        self._keys(pad)
        self.set_base("DEC")
        self.entry.focus_set()

    def _keys(self, pad):
        fn = {"fg_color": ("gray75", "gray30"), "hover_color": ("gray65", "gray40"), "text_color": ("black", "white")}
        num = {"fg_color": ("gray85", "gray22"), "hover_color": ("gray75", "gray32"), "text_color": ("black", "white")}
        op = {"fg_color": theme.accent(), "hover_color": theme.accent_hover()}
        self.digit_btns = {}
        layout = [
            [("A", "A"), ("B", "B"), ("7", "7"), ("8", "8"), ("9", "9"), ("AND", " AND "), ("OR", " OR ")],
            [("C", "C"), ("D", "D"), ("4", "4"), ("5", "5"), ("6", "6"), ("XOR", " XOR "), ("NOT", "NOT ")],
            [("E", "E"), ("F", "F"), ("1", "1"), ("2", "2"), ("3", "3"), ("<<", " << "), (">>", " >> ")],
            [("(", "("), (")", ")"), ("0", "0"), ("+", " + "), ("−", " - "), ("×", " * "), ("÷", " // ")],
        ]
        for r, row in enumerate(layout):
            for c, (label, text) in enumerate(row):
                is_digit = len(text) == 1 and text in "0123456789ABCDEF"
                style = num if is_digit else (op if label in ("+", "−", "×", "÷") else fn)
                b = ctk.CTkButton(pad, text=label, command=lambda t=text: self.put(t), font=("Segoe UI", 15), corner_radius=8, **style)
                b.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)
                if is_digit:
                    self.digit_btns[text] = b
        ctk.CTkButton(pad, text="MOD", command=lambda: self.put(" MOD "), corner_radius=8, **fn).grid(row=4, column=0, sticky="nsew", padx=2, pady=2)
        ctk.CTkButton(pad, text="⌫", command=self.backspace, corner_radius=8, **fn).grid(row=4, column=1, sticky="nsew", padx=2, pady=2)
        ctk.CTkButton(pad, text="AC", command=self.clear, corner_radius=8, fg_color="#c0392b", hover_color="#962d22").grid(row=4, column=2, columnspan=2, sticky="nsew", padx=2, pady=2)
        ctk.CTkButton(pad, text="=", command=self.equals, corner_radius=8, fg_color="#2e9e57", hover_color="#237d44").grid(row=4, column=4, columnspan=3, sticky="nsew", padx=2, pady=2)

    # ---------------------------------------------------------- behaviour
    @property
    def base(self):
        return prog.BASES[self.base_name]

    @property
    def bits_n(self):
        return prog.WORD_SIZES[self.bits_name]

    def put(self, text):
        self.entry.insert("insert", text)
        self.entry.focus_set()

    def backspace(self):
        i = self.entry.index("insert")
        if i > 0:
            self.entry.delete(i - 1, i)

    def clear(self):
        self.var.set("")
        self._show(0)
        self.msg.configure(text="")

    def set_base(self, name):
        old_text = self.var.get().strip()
        try:  # convert a plain number into the new base
            if old_text:
                value = prog.parse_int(old_text, self.base) if old_text.replace("-", "").isalnum() else None
            else:
                value = None
        except CalcError:
            value = None
        self.base_name = name
        for d, btn in self.digit_btns.items():
            btn.configure(state="normal" if int(d, 16) < self.base else "disabled")
        if value is not None:
            self.var.set(prog.to_base(value, self.base))
        self._live()

    def set_bits(self, name):
        self.bits_name = name
        self._live()

    def _show(self, value):
        self.value = value
        conv, signed = prog.format_all(value, self.bits_n)
        for name, lbl in self.rows.items():
            lbl.configure(text=conv[name])
        self.signed.configure(text=str(signed))
        self.bits.configure(text=prog.group_bits(value, self.bits_n))

    def _live(self):
        text = self.var.get().strip()
        if not text:
            self._show(0)
            self.msg.configure(text="")
            return
        try:
            self._show(prog.prog_eval(text, self.base, self.bits_n))
            self.msg.configure(text="")
        except CalcError as exc:
            self.msg.configure(text=f"⚠ {exc}")
        except Exception:  # noqa: BLE001
            self.msg.configure(text="")

    def equals(self):
        text = self.var.get().strip()
        if not text:
            return
        try:
            value = prog.prog_eval(text, self.base, self.bits_n)
        except CalcError as exc:
            self.msg.configure(text=f"⚠ {exc}")
            return
        self._show(value)
        self.var.set(prog.to_base(value, self.base))
        self.entry.icursor("end")
