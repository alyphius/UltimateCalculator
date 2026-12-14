import customtkinter as ctk

from core import stats
from core.safe_eval import format_number
from ui.widgets import ResultBox, heading, safe_run


class StatsPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(3, weight=1)
        heading(self, "Statistics").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        ctk.CTkLabel(self, text="Data (X) – separate with commas, spaces or new lines", anchor="w").grid(row=1, column=0, sticky="w")
        ctk.CTkLabel(self, text="Y data (optional, for regression)", anchor="w").grid(row=1, column=1, sticky="w", padx=(8, 0))
        self.x = ctk.CTkTextbox(self, height=110, font=("Consolas", 14))
        self.x.insert("1.0", "2, 4, 4, 4, 5, 5, 7, 9")
        self.x.grid(row=2, column=0, sticky="nsew", pady=4)
        self.y = ctk.CTkTextbox(self, height=110, font=("Consolas", 14))
        self.y.grid(row=2, column=1, sticky="nsew", pady=4, padx=(8, 0))
        self.out = ResultBox(self)
        self.out.grid(row=3, column=0, columnspan=2, sticky="nsew", pady=8)
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=4, column=0, columnspan=2, sticky="w")
        ctk.CTkButton(bar, text="Calculate", command=self.run).pack(side="left")
        ctk.CTkButton(bar, text="Clear", fg_color=("gray75", "gray30"), text_color=("black", "white"), command=self.clear).pack(side="left", padx=8)

    def clear(self):
        self.x.delete("1.0", "end")
        self.y.delete("1.0", "end")
        self.out.show("")

    def run(self):
        def work():
            data = stats.parse_numbers(self.x.get("1.0", "end"))
            lines = []
            for label, val in stats.describe(data):
                shown = val if isinstance(val, str) else format_number(float(val)) if not isinstance(val, int) else str(val)
                lines.append(f"{label:<26}{shown}")
            if self.y.get("1.0", "end").strip():
                ydata = stats.parse_numbers(self.y.get("1.0", "end"))
                r = stats.regression(data, ydata)
                sign = "+" if r["intercept"] >= 0 else "−"
                lines += ["", "Linear regression  (y = a·x + b)",
                          f"{'Slope (a)':<26}{format_number(r['slope'])}",
                          f"{'Intercept (b)':<26}{format_number(r['intercept'])}",
                          f"{'Correlation (r)':<26}{format_number(r['r'])}",
                          f"{'R²':<26}{format_number(r['r2'])}",
                          f"{'Equation':<26}y = {format_number(r['slope'])}x {sign} {format_number(abs(r['intercept']))}"]
            return "\n".join(lines)
        safe_run(self.out, work)
