import csv
from tkinter import filedialog

import customtkinter as ctk

from core import finance as fin
from core.safe_eval import CalcError
from ui.widgets import Form, ResultBox, heading, money, safe_run

FREQ = {"Annually (1)": 1, "Semi-annually (2)": 2, "Quarterly (4)": 4, "Monthly (12)": 12, "Daily (365)": 365}


class FinancePage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(0, 8))
        heading(top, "Financial Calculators").pack(side="left")
        self.cur = ctk.CTkEntry(top, width=70)
        self.cur.insert(0, "ETB")
        self.cur.pack(side="right")
        ctk.CTkLabel(top, text="Currency").pack(side="right", padx=6)
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True)
        for n in ("Loan", "Mortgage", "Compound Interest"):
            self.tabs.add(n)
        self._loan(self.tabs.tab("Loan"))
        self._mortgage(self.tabs.tab("Mortgage"))
        self._compound(self.tabs.tab("Compound Interest"))
        self.loan_rows = []

    def c(self, x):
        return f"{self.cur.get().strip()} {money(x)}".strip()

    # ------------------------------------------------------------------ loan
    def _loan(self, tab):
        self.lf = Form(tab)
        self.lf.pack(anchor="w", padx=6)
        self.lf.entry("Loan amount", "250000")
        self.lf.entry("Annual interest rate (%)", "8.5")
        self.lf.entry("Term (years)", "5")
        self.lf.entry("Extra payment / month", "0")
        bar = ctk.CTkFrame(tab, fg_color="transparent")
        bar.pack(anchor="w", padx=6, pady=6)
        ctk.CTkButton(bar, text="Calculate", command=self._run_loan).pack(side="left")
        ctk.CTkButton(bar, text="Export schedule (CSV)", fg_color=("gray75", "gray30"), text_color=("black", "white"),
                      command=self._export).pack(side="left", padx=8)
        self.l_out = ResultBox(tab)
        self.l_out.pack(fill="both", expand=True, padx=6, pady=4)

    def _run_loan(self):
        def work():
            p, r, y = self.lf.num("Loan amount"), self.lf.num("Annual interest rate (%)"), self.lf.num("Term (years)")
            extra = self.lf.num("Extra payment / month", 0.0)
            pay = fin.loan_payment(p, r, y)
            rows = fin.amortization(p, r, y, extra=extra)
            self.loan_rows = rows
            total_int = sum(x[2] for x in rows)
            total_paid = sum(x[1] for x in rows)
            lines = [f"Monthly payment   : {self.c(pay)}"]
            if extra:
                lines.append(f"With extra payment: {self.c(pay + extra)}")
            lines += [f"Total paid        : {self.c(total_paid)}", f"Total interest    : {self.c(total_int)}",
                      f"Payoff time       : {len(rows) // 12} years {len(rows) % 12} months ({len(rows)} payments)"]
            if extra:
                base = fin.amortization(p, r, y)
                lines.append(f"Interest saved    : {self.c(sum(x[2] for x in base) - total_int)}")
            lines += ["", f"{'Year':>4} {'Interest':>16} {'Principal':>16} {'Balance':>16}"]
            for yr in range(1, (len(rows) - 1) // 12 + 2):
                chunk = rows[(yr - 1) * 12: yr * 12]
                lines.append(f"{yr:>4} {money(sum(c[2] for c in chunk)):>16} {money(sum(c[3] for c in chunk)):>16} {money(chunk[-1][4]):>16}")
            return "\n".join(lines)
        safe_run(self.l_out, work)

    def _export(self):
        if not self.loan_rows:
            self.l_out.show("⚠ Calculate a loan first, then export its schedule.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV file", "*.csv")], initialfile="amortization.csv")
        if path:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Payment #", "Payment", "Interest", "Principal", "Balance"])
                w.writerows([[k, f"{a:.2f}", f"{b:.2f}", f"{c:.2f}", f"{d:.2f}"] for k, a, b, c, d in self.loan_rows])

    # -------------------------------------------------------------- mortgage
    def _mortgage(self, tab):
        self.mf = Form(tab)
        self.mf.pack(anchor="w", padx=6)
        self.mf.entry("Home price", "5000000")
        self.mf.entry("Down payment", "1000000")
        self.mf.entry("Annual interest rate (%)", "9")
        self.mf.entry("Term (years)", "20")
        self.mf.entry("Property tax (% / year)", "0")
        self.mf.entry("Insurance / year", "0")
        self.mf.entry("HOA / other monthly", "0")
        ctk.CTkButton(tab, text="Calculate", command=self._run_mortgage).pack(anchor="w", padx=6, pady=6)
        self.m_out = ResultBox(tab)
        self.m_out.pack(fill="both", expand=True, padx=6, pady=4)

    def _run_mortgage(self):
        def work():
            f = self.mf
            m = fin.mortgage(f.num("Home price"), f.num("Down payment"), f.num("Annual interest rate (%)"),
                             f.num("Term (years)"), f.num("Property tax (% / year)", 0.0),
                             f.num("Insurance / year", 0.0), f.num("HOA / other monthly", 0.0))
            return "\n".join([
                f"Loan amount          : {self.c(m['loan'])}  (down payment {m['down_pct']:.1f}%)",
                f"Principal + interest : {self.c(m['principal_interest'])} / month",
                f"Property tax         : {self.c(m['tax'])} / month",
                f"Insurance            : {self.c(m['insurance'])} / month",
                f"HOA / other          : {self.c(m['hoa'])} / month",
                "-" * 52,
                f"TOTAL MONTHLY        : {self.c(m['total_monthly'])}",
                f"Total interest paid  : {self.c(m['total_interest'])}"])
        safe_run(self.m_out, work)

    # -------------------------------------------------------------- compound
    def _compound(self, tab):
        self.cf = Form(tab)
        self.cf.pack(anchor="w", padx=6)
        self.cf.entry("Initial amount", "10000")
        self.cf.entry("Annual interest rate (%)", "7")
        self.cf.entry("Years", "10")
        self.cf.option("Compounding", list(FREQ), "Monthly (12)")
        self.cf.entry("Contribution / year", "0")
        ctk.CTkButton(tab, text="Calculate", command=self._run_compound).pack(anchor="w", padx=6, pady=6)
        self.c_out = ResultBox(tab)
        self.c_out.pack(fill="both", expand=True, padx=6, pady=4)

    def _run_compound(self):
        def work():
            f = self.cf
            res = fin.compound(f.num("Initial amount"), f.num("Annual interest rate (%)"), f.num("Years"),
                               FREQ[f.text("Compounding")], f.num("Contribution / year", 0.0))
            lines = [f"Final balance     : {self.c(res['final'])}", f"Total contributed : {self.c(res['contributed'])}",
                     f"Interest earned   : {self.c(res['interest'])}", f"Effective rate    : {res['effective_rate']:.4f}% per year", "",
                     f"{'Year':>5} {'Contributed':>16} {'Interest':>16} {'Balance':>16}"]
            lines += [f"{y:>5g} {money(a):>16} {money(b):>16} {money(c):>16}" for y, a, b, c in res["rows"]]
            return "\n".join(lines)
        safe_run(self.c_out, work)
