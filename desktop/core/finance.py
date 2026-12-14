"""Loan, mortgage and compound-interest calculations."""
from .safe_eval import CalcError


def loan_payment(principal, annual_rate_pct, years, per_year=12):
    n = round(years * per_year)
    if principal <= 0 or n <= 0:
        raise CalcError("Amount and term must be greater than 0")
    if annual_rate_pct < 0:
        raise CalcError("Interest rate cannot be negative")
    r = annual_rate_pct / 100 / per_year
    return principal / n if r == 0 else principal * r / (1 - (1 + r) ** -n)


def amortization(principal, annual_rate_pct, years, per_year=12, extra=0.0):
    """Return rows (k, payment, interest, principal_paid, balance)."""
    pay = loan_payment(principal, annual_rate_pct, years, per_year)
    r = annual_rate_pct / 100 / per_year
    balance, rows, k = principal, [], 0
    while balance > 0.005 and k < 12 * 100 * per_year:
        k += 1
        interest = balance * r
        paid = min(pay + extra, balance + interest)
        principal_paid = paid - interest
        balance = max(balance - principal_paid, 0.0)
        rows.append((k, paid, interest, principal_paid, balance))
    return rows


def mortgage(price, down_payment, annual_rate_pct, years, tax_pct=0.0, insurance_year=0.0, hoa_month=0.0):
    if down_payment < 0 or down_payment >= price:
        raise CalcError("Down payment must be between 0 and the home price")
    loan = price - down_payment
    pi = loan_payment(loan, annual_rate_pct, years)
    tax = price * tax_pct / 100 / 12
    ins = insurance_year / 12
    return {"loan": loan, "principal_interest": pi, "tax": tax, "insurance": ins,
            "hoa": hoa_month, "total_monthly": pi + tax + ins + hoa_month,
            "total_interest": pi * years * 12 - loan, "down_pct": down_payment / price * 100}


def compound(principal, annual_rate_pct, years, per_year=12, contribution_year=0.0):
    if years <= 0 or per_year <= 0:
        raise CalcError("Years and compounding periods must be greater than 0")
    r = annual_rate_pct / 100 / per_year
    contrib = contribution_year / per_year
    balance, rows, put_in = principal, [], principal
    for year in range(1, int(years) + 1):
        for _ in range(int(per_year)):
            balance = balance * (1 + r) + contrib
            put_in += contrib
        rows.append((year, put_in, balance - put_in, balance))
    frac = years - int(years)
    if frac > 1e-9:
        for _ in range(round(frac * per_year)):
            balance = balance * (1 + r) + contrib
            put_in += contrib
        rows.append((years, put_in, balance - put_in, balance))
    eff = ((1 + r) ** per_year - 1) * 100
    return {"final": balance, "contributed": put_in, "interest": balance - put_in,
            "effective_rate": eff, "rows": rows}
