import customtkinter as ctk

from core import matrix as mx
from core.safe_eval import CalcError
from ui.widgets import Form, ResultBox, heading, safe_run


class MatrixPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        heading(self, "Matrices & Equations").pack(fill="x", pady=(0, 8))
        tabs = ctk.CTkTabview(self)
        tabs.pack(fill="both", expand=True)
        for name in ("Matrix", "Linear System", "Polynomial"):
            tabs.add(name)
        self._matrix(tabs.tab("Matrix"))
        self._system(tabs.tab("Linear System"))
        self._poly(tabs.tab("Polynomial"))

    # ------------------------------------------------------------ matrices
    def _matrix(self, tab):
        tab.grid_columnconfigure((0, 1), weight=1)
        tab.grid_rowconfigure(2, weight=1)
        for col, (name, sample) in enumerate((("Matrix A", "1 2\n3 4"), ("Matrix B", "5 6\n7 8"))):
            ctk.CTkLabel(tab, text=name + "  (rows on new lines, values separated by spaces)", anchor="w").grid(row=0, column=col, sticky="w", padx=6)
            box = ctk.CTkTextbox(tab, height=110, font=("Consolas", 14))
            box.insert("1.0", sample)
            box.grid(row=1, column=col, sticky="nsew", padx=6, pady=4)
            setattr(self, "box_" + name[-1], box)
        bar = ctk.CTkFrame(tab, fg_color="transparent")
        bar.grid(row=3, column=0, columnspan=2, sticky="ew", pady=6)
        self.op = ctk.CTkOptionMenu(bar, values=mx.OPERATIONS, width=170)
        self.op.pack(side="left", padx=6)
        ctk.CTkLabel(bar, text="n =").pack(side="left")
        self.power = ctk.CTkEntry(bar, width=50)
        self.power.insert(0, "2")
        self.power.pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Calculate", command=self._run_matrix).pack(side="left", padx=6)
        self.m_out = ResultBox(tab, height=150)
        self.m_out.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=6, pady=4)

    def _run_matrix(self):
        def work():
            A = mx.parse_matrix(self.box_A.get("1.0", "end"))
            op = self.op.get()
            B = mx.parse_matrix(self.box_B.get("1.0", "end")) if op in ("A + B", "A − B", "A × B") else None
            return mx.matrix_operation(op, A, B, int(float(self.power.get() or 2)))
        safe_run(self.m_out, work)

    # -------------------------------------------------------------- systems
    def _system(self, tab):
        ctk.CTkLabel(tab, text="One equation per line, e.g.  2x + 3y = 8   (any single-letter variables)", anchor="w").pack(fill="x", padx=6)
        self.eq = ctk.CTkTextbox(tab, height=120, font=("Consolas", 14))
        self.eq.insert("1.0", "2x + 3y = 8\nx - y = -1")
        self.eq.pack(fill="x", padx=6, pady=4)
        ctk.CTkButton(tab, text="Solve", command=self._run_system).pack(anchor="w", padx=6, pady=4)
        self.s_out = ResultBox(tab)
        self.s_out.pack(fill="both", expand=True, padx=6, pady=4)

    def _run_system(self):
        def work():
            A, b, names = mx.parse_equations(self.eq.get("1.0", "end"))
            return mx.solve_system(A, b, names)
        safe_run(self.s_out, work)

    # ----------------------------------------------------------- polynomials
    def _poly(self, tab):
        self.pf = Form(tab)
        self.pf.pack(fill="x", padx=6, pady=6)
        self.pf.entry("Coefficients (highest power first)", "1 -3 2", width=260)
        ctk.CTkLabel(tab, text="Example: 1 -3 2  means  x² − 3x + 2 = 0", anchor="w", text_color=("gray35", "gray65")).pack(fill="x", padx=6)
        ctk.CTkButton(tab, text="Find roots", command=self._run_poly).pack(anchor="w", padx=6, pady=8)
        self.p_out = ResultBox(tab)
        self.p_out.pack(fill="both", expand=True, padx=6, pady=4)

    def _run_poly(self):
        def work():
            import re
            from core.safe_eval import evaluate
            parts = [p for p in re.split(r"[,\s]+", self.pf.text("Coefficients (highest power first)")) if p]
            if not parts:
                raise CalcError("Enter the coefficients")
            return mx.polynomial_roots([float(evaluate(p)) for p in parts])
        safe_run(self.p_out, work)
