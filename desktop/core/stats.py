"""Descriptive statistics and simple linear regression."""
import math
import re
import statistics as st

from .safe_eval import CalcError, evaluate, format_number


def parse_numbers(text):
    parts = [p for p in re.split(r"[,\s;]+", text.strip()) if p]
    if not parts:
        raise CalcError("Enter some numbers separated by commas or spaces")
    return [float(evaluate(p)) for p in parts]


def describe(data):
    n = len(data)
    s = sorted(data)
    rows = [("Count", n), ("Sum", sum(data)), ("Mean", st.fmean(data)),
            ("Median", st.median(data))]
    modes = st.multimode(data)
    rows.append(("Mode", "no mode" if len(modes) == n and n > 1 else ", ".join(format_number(m) for m in modes)))
    rows += [("Minimum", s[0]), ("Maximum", s[-1]), ("Range", s[-1] - s[0])]
    if n >= 2:
        q = st.quantiles(data, n=4, method="inclusive")
        rows += [("Q1", q[0]), ("Q3", q[2]), ("IQR", q[2] - q[0]),
                 ("Variance (sample)", st.variance(data)), ("Std. dev. (sample)", st.stdev(data))]
    rows += [("Variance (population)", st.pvariance(data)), ("Std. dev. (population)", st.pstdev(data))]
    mean = st.fmean(data)
    if mean != 0:
        rows.append(("Coeff. of variation", st.pstdev(data) / abs(mean)))
    if all(v > 0 for v in data):
        rows.append(("Geometric mean", st.geometric_mean(data)))
    return rows


def regression(x, y):
    if len(x) != len(y):
        raise CalcError(f"X has {len(x)} values but Y has {len(y)} – they must match")
    if len(x) < 2:
        raise CalcError("Need at least 2 data points")
    mx, my = st.fmean(x), st.fmean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    if sxx == 0:
        raise CalcError("All X values are identical – slope is undefined")
    slope = sxy / sxx
    r = sxy / math.sqrt(sxx * syy) if syy else float("nan")
    return {"slope": slope, "intercept": my - slope * mx, "r": r, "r2": r * r}
