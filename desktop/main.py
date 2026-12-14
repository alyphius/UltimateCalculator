"""Ultimate Calculator – entry point.  Run:  python main.py"""
import customtkinter as ctk

from ui import theme
from ui.app import App


def main():
    theme.load()
    ctk.set_appearance_mode(theme.state["appearance"])
    ctk.set_default_color_theme("blue")
    App().mainloop()


if __name__ == "__main__":
    main()
