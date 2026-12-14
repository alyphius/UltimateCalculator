import math

import customtkinter as ctk
import matplotlib

matplotlib.use("TkAgg")
import numpy as np  # noqa: E402
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from core.safe_eval import CalcError, Expr  # noqa: E402

COLORS = ["#4c9be8", "#e8734c", "#4ce88f", "#d44ce8"]


class GraphPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        side = ctk.CTkFrame(self, width=260)
        side.grid(row=0, column=0, sticky="ns", padx=(0, 8))
        ctk.CTkLabel(side, text="Functions of x", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=12, pady=(12, 4))
        self.fns = []
        defaults = ["sin(x)", "x^2 / 10", "", ""]
        for i, d in enumerate(defaults):
            row = ctk.CTkFrame(side, fg_color="transparent")
            row.pack(fill="x", padx=12, pady=2)
            ctk.CTkLabel(row, text=f"y{i + 1} =", width=36, text_color=COLORS[i]).pack(side="left")
            e = ctk.CTkEntry(row, width=170)
            e.insert(0, d)
            e.pack(side="left")
            e.bind("<Return>", lambda ev: self.plot())
            self.fns.append(e)

        ctk.CTkLabel(side, text="Range (leave y blank = auto)", anchor="w").pack(fill="x", padx=12, pady=(12, 2))
        self.rng = {}
        grid = ctk.CTkFrame(side, fg_color="transparent")
        grid.pack(fill="x", padx=12)
        for i, (k, d) in enumerate([("x min", "-10"), ("x max", "10"), ("y min", ""), ("y max", "")]):
            ctk.CTkLabel(grid, text=k, width=50, anchor="w").grid(row=i, column=0, pady=2)
            e = ctk.CTkEntry(grid, width=90)
            e.insert(0, d)
            e.grid(row=i, column=1, pady=2)
            e.bind("<Return>", lambda ev: self.plot())
            self.rng[k] = e
        self.angle = ctk.CTkSegmentedButton(side, values=["RAD", "DEG"])
        self.angle.set("RAD")
        self.angle.pack(padx=12, pady=10)
        ctk.CTkButton(side, text="Plot", command=self.plot).pack(fill="x", padx=12, pady=4)
        ctk.CTkButton(side, text="Reset view", fg_color=("gray75", "gray30"), text_color=("black", "white"),
                      command=self.reset).pack(fill="x", padx=12, pady=4)
        self.msg = ctk.CTkLabel(side, text="Use ^ for powers, e.g. x^3 - 2x", wraplength=220, justify="left",
                                text_color=("gray35", "gray65"))
        self.msg.pack(padx=12, pady=10, anchor="w")

        holder = ctk.CTkFrame(self)
        holder.grid(row=0, column=1, sticky="nsew")
        self.fig = Figure(figsize=(6, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=holder)
        bar = NavigationToolbar2Tk(self.canvas, holder, pack_toolbar=False)
        bar.update()
        bar.pack(side="bottom", fill="x")
        self.canvas.get_tk_widget().pack(side="top", fill="both", expand=True)
        self.plot()

    def reset(self):
        for k, d in {"x min": "-10", "x max": "10", "y min": "", "y max": ""}.items():
            self.rng[k].delete(0, "end")
            self.rng[k].insert(0, d)
        self.plot()

    def _limit(self, key, default=None):
        raw = self.rng[key].get().strip()
        if not raw:
            return default
        try:
            return float(Expr(raw)("RAD"))
        except CalcError as exc:
            raise CalcError(f"{key}: {exc}") from None

    def _style(self):
        dark = ctk.get_appearance_mode() == "Dark"
        bg, fg = ("#2b2b2b", "#e6e6e6") if dark else ("#ffffff", "#222222")
        self.fig.patch.set_facecolor(bg)
        self.ax.set_facecolor(bg)
        for s in self.ax.spines.values():
            s.set_color(fg)
        self.ax.tick_params(colors=fg)
        self.ax.grid(True, alpha=0.25, color=fg)
        self.ax.axhline(0, color=fg, lw=0.8)
        self.ax.axvline(0, color=fg, lw=0.8)
        return fg

    def plot(self):
        self.ax.clear()
        fg = self._style()
        try:
            x0, x1 = self._limit("x min", -10), self._limit("x max", 10)
            if x0 >= x1:
                raise CalcError("x min must be smaller than x max")
            y0, y1 = self._limit("y min"), self._limit("y max")
            xs = np.linspace(x0, x1, 1200)
            angle = self.angle.get()
            drawn, legend = 0, False
            for i, entry in enumerate(self.fns):
                text = entry.get().strip()
                if not text:
                    continue
                try:
                    f = Expr(text, ("x",))
                except CalcError as exc:
                    raise CalcError(f"y{i + 1}: {exc}") from None
                ys = np.full_like(xs, np.nan)
                for j, xv in enumerate(xs):
                    try:
                        v = f(angle, x=float(xv))
                        ys[j] = v if abs(v) < 1e6 else np.nan
                    except CalcError:
                        pass
                if np.isnan(ys).all():
                    raise CalcError(f"y{i + 1} has no real values on this range")
                # break lines across asymptotes (e.g. tan, 1/x)
                jump = np.abs(np.diff(ys)) > (np.nanmax(ys) - np.nanmin(ys)) * 0.5 + 1e-9
                ys[1:][jump & (np.sign(ys[1:]) != np.sign(ys[:-1])) & (np.abs(ys[1:]) > 50)] = np.nan
                self.ax.plot(xs, ys, color=COLORS[i], lw=1.8, label=f"y{i + 1} = {text}")
                drawn += 1
            self.ax.set_xlim(x0, x1)
            if y0 is not None and y1 is not None:
                if y0 >= y1:
                    raise CalcError("y min must be smaller than y max")
                self.ax.set_ylim(y0, y1)
            elif drawn:
                lo, hi = self.ax.get_ylim()
                lo, hi = max(lo, -1e3), min(hi, 1e3)
                if y0 is not None: lo = y0
                if y1 is not None: hi = y1
                self.ax.set_ylim(lo, hi)
            if drawn:
                leg = self.ax.legend(loc="upper right", fontsize=9, framealpha=0.3)
                for t in leg.get_texts():
                    t.set_color(fg)
            self.msg.configure(text="Use ^ for powers, e.g. x^3 - 2x" if drawn else "Enter at least one function.")
        except CalcError as exc:
            self.msg.configure(text=f"⚠ {exc}")
        self.canvas.draw_idle()
