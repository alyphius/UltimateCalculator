import customtkinter as ctk
from tkinter import messagebox
from ui import theme

from ui.converter_page import ConverterPage
from ui.finance_page import FinancePage
from ui.gpa_page import GpaPage
from ui.graph import GraphPage
from ui.health_page import HealthPage
from ui.matrix_page import MatrixPage
from ui.programmer import ProgrammerPage
from ui.scientific import ScientificPage
from ui.stats_page import StatsPage

PAGES = [
    ("Scientific", ScientificPage),
    ("Programmer", ProgrammerPage),
    ("Graphing", GraphPage),
    ("Matrix & Equations", MatrixPage),
    ("Statistics", StatsPage),
    ("GPA", GpaPage),
    ("Financial", FinancePage),
    ("Health", HealthPage),
    ("Converters", ConverterPage),
]


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Ultimate Calculator")
        self.geometry("1180x780")
        self.minsize(980, 660)
        self._build()

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        side = ctk.CTkFrame(self, width=200, corner_radius=0)
        side.grid(row=0, column=0, sticky="nsew")
        side.grid_propagate(False)
        ctk.CTkLabel(side, text="Ultimate\nCalculator", font=ctk.CTkFont(size=22, weight="bold"), justify="left", text_color=theme.accent()).pack(anchor="w", padx=18, pady=(22, 18))

        self.buttons, self.pages, self.current = {}, {}, None
        for name, _ in PAGES:
            b = ctk.CTkButton(side, text=name, anchor="w", height=38, corner_radius=12, fg_color="transparent",
                              text_color=("gray10", "gray90"), hover_color=("gray75", "gray30"),
                              command=lambda n=name: self.show(n))
            b.pack(fill="x", padx=10, pady=2)
            self.buttons[name] = b


        # Developer branding
        ctk.CTkLabel(
            side,
            text="Made by\nWorkineh Dabsie",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=theme.accent(),
            justify="center"
        ).pack(side="bottom", pady=(0, 8))

        ctk.CTkButton(
            side,
            text="About Developer",
            height=30,
            corner_radius=10,
            fg_color="transparent",
            border_width=1,
            border_color=theme.accent(),
            text_color=("gray10", "gray90"),
            command=lambda: messagebox.showinfo(
                "About UltimateCalculator",
                "UltimateCalculator\n\n"
                "A multifunction calculator.\n\n"
                "Designed & Developed by\n"
                "Workineh Dabsie\n\n"
                "Powerful. Smart. Offline."
            )
        ).pack(side="bottom", padx=18, pady=(0, 8))


        ctk.CTkLabel(side, text="Appearance", anchor="w").pack(side="bottom", anchor="w", padx=18, pady=(0, 14))
        menu = ctk.CTkOptionMenu(side, values=["Dark", "Light", "System"], command=self.set_appearance, width=160,
                                 fg_color=theme.accent(), button_color=theme.accent_hover())
        menu.set(theme.state["appearance"])
        menu.pack(side="bottom", padx=18, pady=(0, 4))
        swatches = ctk.CTkFrame(side, fg_color="transparent")
        swatches.pack(side="bottom", anchor="w", padx=18, pady=(0, 10))
        for name, (color, hover) in theme.ACCENTS.items():
            ctk.CTkButton(swatches, text="", width=28, height=28, corner_radius=14, fg_color=color, hover_color=hover,
                          border_width=2 if name == theme.state["accent"] else 0, border_color=("gray10", "white"),
                          command=lambda n=name: self.set_accent(n)).pack(side="left", padx=3)
        ctk.CTkLabel(side, text="Accent colour", anchor="w").pack(side="bottom", anchor="w", padx=18)

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=1, sticky="nsew", padx=14, pady=14)
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)
        self.show("Scientific")

    def show(self, name):
        if name not in self.pages:
            cls = dict(PAGES)[name]
            page = cls(self.container)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = page
        self.pages[name].tkraise()
        for n, b in self.buttons.items():
            b.configure(fg_color=theme.accent() if n == name else "transparent",
                        text_color="white" if n == name else ("gray10", "gray90"))
        self.current = name

    def set_appearance(self, mode):
        ctk.set_appearance_mode(mode)
        theme.state["appearance"] = mode
        theme.save()

    def set_accent(self, name):
        """Switch accent colour: rebuild the shell and pages so every widget picks it up."""
        theme.state["accent"] = name
        theme.save()
        current = self.current
        for child in self.winfo_children():
            child.destroy()
        self._build()
        self.show(current)
