import customtkinter as ctk

from core import gpa
from core.safe_eval import CalcError, evaluate
from ui.widgets import ResultBox, heading, safe_run


class GpaPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(2, weight=1)
        heading(self, "GPA / CGPA Calculator").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=1, column=0, columnspan=2, sticky="ew")
        ctk.CTkLabel(top, text="Grading scale").pack(side="left", padx=(0, 8))
        self.scale = ctk.CTkOptionMenu(top, values=list(gpa.SCALES), command=self._scale_changed, width=170)
        self.scale.pack(side="left")
        ctk.CTkButton(top, text="+ Add course", width=110, command=self.add_row).pack(side="left", padx=12)
        ctk.CTkButton(top, text="− Remove last", width=110, fg_color=("gray75", "gray30"), text_color=("black", "white"),
                      command=self.remove_row).pack(side="left")

        self.rows_frame = ctk.CTkScrollableFrame(self)
        self.rows_frame.grid(row=2, column=0, sticky="nsew", pady=8, padx=(0, 8))
        for i, h in enumerate(("Course (optional)", "Credit hrs", "Grade")):
            ctk.CTkLabel(self.rows_frame, text=h, font=ctk.CTkFont(weight="bold")).grid(row=0, column=i, padx=4, pady=2)
        self.rows = []
        for _ in range(6):
            self.add_row()

        side = ctk.CTkFrame(self)
        side.grid(row=2, column=1, sticky="nsew", pady=8)
        side.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(side, text="Previous record (optional)", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=2, padx=12, pady=(12, 4), sticky="w")
        ctk.CTkLabel(side, text="Previous CGPA").grid(row=1, column=0, padx=12, sticky="w")
        self.prev_cgpa = ctk.CTkEntry(side, width=90)
        self.prev_cgpa.grid(row=1, column=1, sticky="w", pady=4)
        ctk.CTkLabel(side, text="Previous credits").grid(row=2, column=0, padx=12, sticky="w")
        self.prev_cr = ctk.CTkEntry(side, width=90)
        self.prev_cr.grid(row=2, column=1, sticky="w", pady=4)
        ctk.CTkButton(side, text="Calculate", command=self.run).grid(row=3, column=0, columnspan=2, padx=12, pady=10, sticky="ew")
        self.out = ResultBox(side, height=200, font=("Consolas", 14), wrap="word")
        self.out.grid(row=4, column=0, columnspan=2, sticky="nsew", padx=12, pady=(0, 12))
        side.grid_rowconfigure(4, weight=1)

    def _grades(self):
        return list(gpa.SCALES[self.scale.get()])

    def add_row(self):
        r = len(self.rows) + 1
        name = ctk.CTkEntry(self.rows_frame, width=170, placeholder_text=f"Course {r}")
        cr = ctk.CTkEntry(self.rows_frame, width=70)
        grade = ctk.CTkOptionMenu(self.rows_frame, values=self._grades(), width=80)
        grade.set(self._grades()[1])
        for c, w in enumerate((name, cr, grade)):
            w.grid(row=r, column=c, padx=4, pady=3)
        self.rows.append((name, cr, grade))

    def remove_row(self):
        if len(self.rows) > 1:
            for w in self.rows.pop():
                w.destroy()

    def _scale_changed(self, _):
        grades = self._grades()
        for _, _, g in self.rows:
            current = g.get()
            g.configure(values=grades)
            g.set(current if current in grades else grades[1])

    def run(self):
        def work():
            courses = []
            for _, cr, g in self.rows:
                raw = cr.get().strip()
                if raw:
                    try:
                        courses.append((float(evaluate(raw)), g.get()))
                    except CalcError:
                        raise CalcError(f"Invalid credit hours: '{raw}'") from None
            sem, credits, points = gpa.semester_gpa(courses, self.scale.get())
            lines = [f"Semester GPA : {sem:.2f}", f"Credit hours : {credits:g}", f"Grade points: {points:.2f}"]
            if self.prev_cgpa.get().strip() and self.prev_cr.get().strip():
                pc, pcr = float(evaluate(self.prev_cgpa.get())), float(evaluate(self.prev_cr.get()))
                if pc < 0 or pc > 4.0 or pcr < 0:
                    raise CalcError("Previous CGPA must be 0–4 and credits ≥ 0")
                cg, total = gpa.cumulative(pc, pcr, sem, credits)
                lines += ["", f"New CGPA     : {cg:.2f}", f"Total credits: {total:g}"]
            return "\n".join(lines)
        safe_run(self.out, work)
