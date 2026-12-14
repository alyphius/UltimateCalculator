from datetime import date

import customtkinter as ctk

from core import health
from core.converters import parse_date
from core.safe_eval import CalcError
from ui.widgets import Form, ResultBox, heading, safe_run


class HealthPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        heading(self, "Health Calculators").pack(fill="x", pady=(0, 8))
        tabs = ctk.CTkTabview(self)
        tabs.pack(fill="both", expand=True)
        for n in ("BMI", "BMR & Calories", "Age"):
            tabs.add(n)
        self._bmi(tabs.tab("BMI"))
        self._bmr(tabs.tab("BMR & Calories"))
        self._age(tabs.tab("Age"))

    def _bmi(self, tab):
        self.bf = Form(tab)
        self.bf.pack(anchor="w", padx=6)
        self.bf.option("Units", ["Metric (kg, cm)", "Imperial (lb, in)"], command=self._bmi_units)
        self.bf.entry("Weight (kg)", "70")
        self.bf.entry("Height (cm)", "175")
        ctk.CTkButton(tab, text="Calculate BMI", command=self._run_bmi).pack(anchor="w", padx=6, pady=8)
        self.b_out = ResultBox(tab, wrap="word")
        self.b_out.pack(fill="both", expand=True, padx=6, pady=4)

    def _bmi_units(self, choice):
        metric = choice.startswith("Metric")
        pairs = (("Weight (lb)", "Weight (kg)", "70"), ("Height (in)", "Height (cm)", "175")) if metric else \
                (("Weight (kg)", "Weight (lb)", "154"), ("Height (cm)", "Height (in)", "69"))
        for old, new, default in pairs:
            self._rename(self.bf, old, new)
            w = self.bf.widgets[new]
            w.delete(0, "end")
            w.insert(0, default)

    @staticmethod
    def _rename(form, old, new):
        if old in form.widgets:
            w = form.widgets.pop(old)
            for lbl in form.grid_slaves(column=0, row=w.grid_info()["row"]):
                lbl.configure(text=new)
            form.widgets[new] = w

    def _run_bmi(self):
        def work():
            f = self.bf
            if f.text("Units").startswith("Metric"):
                kg, m = f.num("Weight (kg)"), f.num("Height (cm)") / 100
            else:
                kg, m = f.num("Weight (lb)") * 0.45359237, f.num("Height (in)") * 0.0254
            b = health.bmi(kg, m)
            lo, hi = health.ideal_weight_range(m)
            note = f"Healthy weight for your height: {lo:.1f}–{hi:.1f} kg ({lo / 0.45359237:.0f}–{hi / 0.45359237:.0f} lb)"
            return (f"BMI      : {b:.1f}\nCategory : {health.bmi_category(b)}\n\n{note}\n\n"
                    "BMI is a screening estimate; it does not account for muscle mass, age or body composition.")
        safe_run(self.b_out, work)

    def _bmr(self, tab):
        self.rf = Form(tab)
        self.rf.pack(anchor="w", padx=6)
        self.rf.option("Sex", ["Male", "Female"])
        self.rf.entry("Age (years)", "25")
        self.rf.entry("Weight (kg)", "70")
        self.rf.entry("Height (cm)", "175")
        self.rf.option("Activity level", list(health.ACTIVITY), "Light (1–3 days/week)", width=290)
        ctk.CTkButton(tab, text="Calculate", command=self._run_bmr).pack(anchor="w", padx=6, pady=8)
        self.r_out = ResultBox(tab, wrap="word")
        self.r_out.pack(fill="both", expand=True, padx=6, pady=4)

    def _run_bmr(self):
        def work():
            f = self.rf
            b = health.bmr(f.text("Sex"), f.num("Weight (kg)"), f.num("Height (cm)"), f.num("Age (years)"))
            tdee = b * health.ACTIVITY[f.text("Activity level")]
            return (f"BMR (Mifflin-St Jeor)  : {b:,.0f} kcal/day\nMaintenance (TDEE)     : {tdee:,.0f} kcal/day\n\n"
                    f"To lose ~0.5 kg/week   : about {tdee - 500:,.0f} kcal/day\nTo gain ~0.5 kg/week   : about {tdee + 500:,.0f} kcal/day\n\n"
                    "Estimates only – consult a health professional for personal advice.")
        safe_run(self.r_out, work)

    def _age(self, tab):
        self.af = Form(tab)
        self.af.pack(anchor="w", padx=6)
        self.af.entry("Date of birth (YYYY-MM-DD)", "2003-01-15")
        self.af.entry("As of date", date.today().isoformat())
        ctk.CTkButton(tab, text="Calculate age", command=self._run_age).pack(anchor="w", padx=6, pady=8)
        self.a_out = ResultBox(tab)
        self.a_out.pack(fill="both", expand=True, padx=6, pady=4)

    def _run_age(self):
        def work():
            a = health.age_from(parse_date(self.af.text("Date of birth (YYYY-MM-DD)")), parse_date(self.af.text("As of date")))
            return (f"Age            : {a['years']} years, {a['months']} months, {a['days']} days\n"
                    f"Total days     : {a['total_days']:,}\nTotal weeks    : {a['total_days'] // 7:,}\n"
                    f"Born on a      : {a['weekday_born']}\n"
                    f"Next birthday  : {a['next_birthday']:%A, %d %B %Y} (in {a['next_birthday_in']} days)")
        safe_run(self.a_out, work)
