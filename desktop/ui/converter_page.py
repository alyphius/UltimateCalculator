from datetime import date

import customtkinter as ctk

from core import converters as cv
from core.safe_eval import CalcError, evaluate, format_number
from ui.widgets import Form, ResultBox, heading, safe_run


class ConverterPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        heading(self, "Converters").pack(fill="x", pady=(0, 8))
        tabs = ctk.CTkTabview(self)
        tabs.pack(fill="both", expand=True)
        tabs.add("Units")
        tabs.add("Dates")
        self._units(tabs.tab("Units"))
        self._dates(tabs.tab("Dates"))

    # ----------------------------------------------------------------- units
    def _units(self, tab):
        bar = ctk.CTkFrame(tab, fg_color="transparent")
        bar.pack(fill="x", padx=6, pady=4)
        self.cat = ctk.CTkOptionMenu(bar, values=list(cv.UNITS), command=self._cat_changed, width=140)
        self.cat.pack(side="left", padx=(0, 10))
        self.val = ctk.StringVar(value="1")
        e = ctk.CTkEntry(bar, textvariable=self.val, width=130)
        e.pack(side="left", padx=4)
        self.src = ctk.CTkOptionMenu(bar, values=["x"], command=lambda _: self._update(), width=150)
        self.src.pack(side="left", padx=4)
        ctk.CTkButton(bar, text="⇄", width=36, command=self._swap).pack(side="left", padx=4)
        self.dst = ctk.CTkOptionMenu(bar, values=["x"], command=lambda _: self._update(), width=150)
        self.dst.pack(side="left", padx=4)
        self.result = ctk.CTkLabel(tab, text="", font=ctk.CTkFont(size=26, weight="bold"), anchor="w")
        self.result.pack(fill="x", padx=10, pady=8)
        self.table = ResultBox(tab)
        self.table.pack(fill="both", expand=True, padx=6, pady=4)
        self.val.trace_add("write", lambda *a: self._update())
        self._cat_changed("Length")

    def _cat_changed(self, cat):
        names = list(cv.UNITS[cat])
        self.src.configure(values=names)
        self.dst.configure(values=names)
        self.src.set(names[0])
        self.dst.set(names[1] if len(names) > 1 else names[0])
        self._update()

    def _swap(self):
        a, b = self.src.get(), self.dst.get()
        self.src.set(b)
        self.dst.set(a)
        self._update()

    def _update(self):
        cat = self.cat.get()
        try:
            v = float(evaluate(self.val.get()))
            r = cv.convert(cat, v, self.src.get(), self.dst.get())
            self.result.configure(text=f"{format_number(v)} {self.src.get()} = {format_number(r)} {self.dst.get()}")
            lines = [f"{name:<22}{format_number(cv.convert(cat, v, self.src.get(), name))}" for name in cv.UNITS[cat]]
            self.table.show("\n".join(lines))
        except CalcError as exc:
            self.result.configure(text=f"⚠ {exc}" if self.val.get().strip() else "")
            self.table.show("")

    # ----------------------------------------------------------------- dates
    def _dates(self, tab):
        tab.grid_columnconfigure((0, 1), weight=1)
        today = date.today()
        ey, em, ed = cv.gregorian_to_ethiopian(today)

        box1 = ctk.CTkFrame(tab)
        box1.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        ctk.CTkLabel(box1, text="Gregorian → Ethiopian", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(8, 0))
        self.g2e = Form(box1)
        self.g2e.pack(anchor="w", padx=10, pady=4)
        self.g2e.entry("Gregorian (YYYY-MM-DD)", today.isoformat())
        ctk.CTkButton(box1, text="Convert", command=self._g2e).pack(anchor="w", padx=10, pady=4)
        self.o1 = ResultBox(box1, height=70, wrap="word")
        self.o1.pack(fill="x", padx=10, pady=(4, 10))

        box2 = ctk.CTkFrame(tab)
        box2.grid(row=0, column=1, sticky="nsew", padx=6, pady=6)
        ctk.CTkLabel(box2, text="Ethiopian → Gregorian", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(8, 0))
        self.e2g = Form(box2)
        self.e2g.pack(anchor="w", padx=10, pady=4)
        self.e2g.entry("Year", ey)
        self.e2g.option("Month", [f"{i + 1} – {n}" for i, n in enumerate(cv.ETH_MONTHS)], f"{em} – {cv.ETH_MONTHS[em - 1]}")
        self.e2g.entry("Day", ed)
        ctk.CTkButton(box2, text="Convert", command=self._e2g).pack(anchor="w", padx=10, pady=4)
        self.o2 = ResultBox(box2, height=70, wrap="word")
        self.o2.pack(fill="x", padx=10, pady=(4, 10))

        box3 = ctk.CTkFrame(tab)
        box3.grid(row=1, column=0, sticky="nsew", padx=6, pady=6)
        ctk.CTkLabel(box3, text="Difference between two dates", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(8, 0))
        self.diff = Form(box3)
        self.diff.pack(anchor="w", padx=10, pady=4)
        self.diff.entry("From", today.isoformat())
        self.diff.entry("To", date(today.year, 12, 31).isoformat())
        ctk.CTkButton(box3, text="Calculate", command=self._diff).pack(anchor="w", padx=10, pady=4)
        self.o3 = ResultBox(box3, height=90, wrap="word")
        self.o3.pack(fill="x", padx=10, pady=(4, 10))

        box4 = ctk.CTkFrame(tab)
        box4.grid(row=1, column=1, sticky="nsew", padx=6, pady=6)
        ctk.CTkLabel(box4, text="Add / subtract days", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(8, 0))
        self.add = Form(box4)
        self.add.pack(anchor="w", padx=10, pady=4)
        self.add.entry("Start date", today.isoformat())
        self.add.entry("Days (negative = back)", "30")
        ctk.CTkButton(box4, text="Calculate", command=self._add).pack(anchor="w", padx=10, pady=4)
        self.o4 = ResultBox(box4, height=90, wrap="word")
        self.o4.pack(fill="x", padx=10, pady=(4, 10))

    def _g2e(self):
        def work():
            g = cv.parse_date(self.g2e.text("Gregorian (YYYY-MM-DD)"))
            y, m, d = cv.gregorian_to_ethiopian(g)
            return f"{d} {cv.ETH_MONTHS[m - 1]} {y} E.C.\n({g:%A})"
        safe_run(self.o1, work)

    def _e2g(self):
        def work():
            m = int(self.e2g.text("Month").split()[0])
            g = cv.ethiopian_to_gregorian(int(self.e2g.num("Year")), m, int(self.e2g.num("Day")))
            return f"{g:%d %B %Y}\n({g:%A})"
        safe_run(self.o2, work)

    def _diff(self):
        def work():
            a, b = cv.parse_date(self.diff.text("From")), cv.parse_date(self.diff.text("To"))
            y, m, d, total = cv.date_difference(a, b)
            return f"{y} years, {m} months, {d} days\nTotal: {total:,} days ({total // 7:,} weeks {total % 7} days)"
        safe_run(self.o3, work)

    def _add(self):
        def work():
            r = cv.add_days(cv.parse_date(self.add.text("Start date")), int(self.add.num("Days (negative = back)")))
            y, m, d = cv.gregorian_to_ethiopian(r)
            return f"{r:%A, %d %B %Y}\nEthiopian: {d} {cv.ETH_MONTHS[m - 1]} {y}"
        safe_run(self.o4, work)
