"""Accent colours and persisted user settings (appearance + accent)."""
import json
from pathlib import Path

ACCENTS = {
    "Indigo": ("#6366f1", "#4f46e5"),
    "Emerald": ("#10b981", "#059669"),
    "Rose": ("#f43f5e", "#e11d48"),
    "Amber": ("#f59e0b", "#d97706"),
}
_PATH = Path.home() / ".ultimate_calculator.json"
state = {"accent": "Indigo", "appearance": "Dark"}


def load() -> None:
    try:
        data = json.loads(_PATH.read_text(encoding="utf-8"))
        if data.get("accent") in ACCENTS:
            state["accent"] = data["accent"]
        if data.get("appearance") in ("Dark", "Light", "System"):
            state["appearance"] = data["appearance"]
    except Exception:  # noqa: BLE001 - missing/corrupt settings are fine
        pass


def save() -> None:
    try:
        _PATH.write_text(json.dumps(state), encoding="utf-8")
    except OSError:
        pass


def accent() -> str:
    return ACCENTS[state["accent"]][0]


def accent_hover() -> str:
    return ACCENTS[state["accent"]][1]
