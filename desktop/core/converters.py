"""Unit conversion and date utilities (including the Ethiopian calendar)."""
from datetime import date, timedelta

from .safe_eval import CalcError

UNITS = {
    "Length": {"Meter": 1, "Kilometer": 1000, "Centimeter": 0.01, "Millimeter": 0.001,
               "Micrometer": 1e-6, "Nanometer": 1e-9, "Mile": 1609.344, "Yard": 0.9144,
               "Foot": 0.3048, "Inch": 0.0254, "Nautical mile": 1852},
    "Mass": {"Kilogram": 1, "Gram": 0.001, "Milligram": 1e-6, "Tonne": 1000, "Quintal": 100,
             "Pound": 0.45359237, "Ounce": 0.028349523125, "Stone": 6.35029318},
    "Area": {"Square meter": 1, "Square kilometer": 1e6, "Hectare": 1e4, "Square mile": 2589988.110336,
             "Acre": 4046.8564224, "Square foot": 0.09290304, "Square inch": 0.00064516},
    "Volume": {"Liter": 1, "Milliliter": 0.001, "Cubic meter": 1000, "US gallon": 3.785411784,
               "US quart": 0.946352946, "US pint": 0.473176473, "US cup": 0.2365882365,
               "US fluid ounce": 0.0295735295625, "US tablespoon": 0.01478676478125,
               "US teaspoon": 0.00492892159375, "Imperial gallon": 4.54609},
    "Speed": {"m/s": 1, "km/h": 1 / 3.6, "mph": 0.44704, "Knot": 1852 / 3600, "ft/s": 0.3048},
    "Time": {"Second": 1, "Millisecond": 0.001, "Minute": 60, "Hour": 3600, "Day": 86400,
             "Week": 604800, "Year (365 d)": 31536000},
    "Data": {"Bit": 1, "Byte": 8, "Kilobyte (KB)": 8e3, "Megabyte (MB)": 8e6, "Gigabyte (GB)": 8e9,
             "Terabyte (TB)": 8e12, "Kibibyte (KiB)": 8 * 1024, "Mebibyte (MiB)": 8 * 1024 ** 2,
             "Gibibyte (GiB)": 8 * 1024 ** 3, "Tebibyte (TiB)": 8 * 1024 ** 4},
    "Energy": {"Joule": 1, "Kilojoule": 1000, "Calorie": 4.184, "Kilocalorie": 4184,
               "Watt-hour": 3600, "Kilowatt-hour": 3.6e6, "BTU": 1055.05585262},
    "Pressure": {"Pascal": 1, "Kilopascal": 1000, "Bar": 1e5, "Atmosphere": 101325,
                 "PSI": 6894.757293168, "mmHg": 133.322387415},
    "Temperature": {"Celsius": None, "Fahrenheit": None, "Kelvin": None},
}


def convert(category, value, src, dst):
    table = UNITS[category]
    if category == "Temperature":
        c = {"Celsius": value, "Fahrenheit": (value - 32) * 5 / 9, "Kelvin": value - 273.15}[src]
        if c < -273.15 - 1e-9:
            raise CalcError("Temperature is below absolute zero")
        return {"Celsius": c, "Fahrenheit": c * 9 / 5 + 32, "Kelvin": c + 273.15}[dst]
    return value * table[src] / table[dst]


# ------------------------------------------------------------------- dates
ETH_MONTHS = ["Meskerem", "Tikimt", "Hidar", "Tahsas", "Tir", "Yekatit", "Megabit",
              "Miazia", "Ginbot", "Sene", "Hamle", "Nehase", "Pagume"]
_ETH_OFFSET = 1723856
_ORD_TO_JDN = 1721425


def gregorian_to_ethiopian(g):
    jdn = g.toordinal() + _ORD_TO_JDN
    r = (jdn - _ETH_OFFSET) % 1461
    n = (r % 365) + 365 * (r // 1460)
    year = 4 * ((jdn - _ETH_OFFSET) // 1461) + r // 365 - r // 1460
    return year, n // 30 + 1, n % 30 + 1


def ethiopian_to_gregorian(year, month, day):
    if not 1 <= month <= 13:
        raise CalcError("Ethiopian month must be 1–13")
    max_day = 30 if month <= 12 else (6 if year % 4 == 3 else 5)
    if not 1 <= day <= max_day:
        raise CalcError(f"Day must be 1–{max_day} for that month")
    jdn = (_ETH_OFFSET + 365) + 365 * (year - 1) + year // 4 + 30 * month + day - 31
    return date.fromordinal(jdn - _ORD_TO_JDN)


def parse_date(text):
    try:
        y, m, d = (int(p) for p in text.strip().replace("/", "-").split("-"))
        return date(y, m, d)
    except (ValueError, TypeError):
        raise CalcError(f"'{text}' is not a valid date – use YYYY-MM-DD") from None


def date_difference(a, b):
    if a > b:
        a, b = b, a
    years, months, days = b.year - a.year, b.month - a.month, b.day - a.day
    if days < 0:
        months -= 1
        first = b.replace(day=1)
        days += (first - timedelta(days=1)).day
    if months < 0:
        years -= 1
        months += 12
    return years, months, days, (b - a).days


def add_days(d, n):
    try:
        return d + timedelta(days=n)
    except OverflowError:
        raise CalcError("Resulting date is out of range") from None
