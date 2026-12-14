"""BMI, BMR / calorie needs and age calculations."""
from datetime import date, timedelta

from .safe_eval import CalcError

ACTIVITY = {
    "Sedentary (little or no exercise)": 1.2,
    "Light (1–3 days/week)": 1.375,
    "Moderate (3–5 days/week)": 1.55,
    "Active (6–7 days/week)": 1.725,
    "Very active (hard exercise + job)": 1.9,
}


def bmi(weight_kg, height_m):
    if weight_kg <= 0 or height_m <= 0:
        raise CalcError("Weight and height must be greater than 0")
    return weight_kg / height_m ** 2


def bmi_category(value):
    for limit, name in ((18.5, "Underweight"), (25, "Normal weight"), (30, "Overweight"),
                        (35, "Obesity class I"), (40, "Obesity class II")):
        if value < limit:
            return name
    return "Obesity class III"


def ideal_weight_range(height_m):
    return 18.5 * height_m ** 2, 24.9 * height_m ** 2


def bmr(sex, weight_kg, height_cm, age):
    """Mifflin-St Jeor equation."""
    if min(weight_kg, height_cm, age) <= 0:
        raise CalcError("Weight, height and age must be greater than 0")
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return base + (5 if sex.lower().startswith("m") else -161)


def age_from(dob, today=None):
    today = today or date.today()
    if dob > today:
        raise CalcError("Date of birth is in the future")
    years = today.year - dob.year
    months = today.month - dob.month
    days = today.day - dob.day
    if days < 0:
        months -= 1
        days += (today.replace(day=1) - timedelta(days=1)).day
    if months < 0:
        years -= 1
        months += 12
    try:
        nxt = date(today.year, dob.month, dob.day)
    except ValueError:  # Feb 29
        nxt = date(today.year, 3, 1)
    if nxt < today:
        try:
            nxt = date(today.year + 1, dob.month, dob.day)
        except ValueError:
            nxt = date(today.year + 1, 3, 1)
    return {"years": years, "months": months, "days": days,
            "total_days": (today - dob).days, "next_birthday_in": (nxt - today).days,
            "next_birthday": nxt, "weekday_born": dob.strftime("%A")}
