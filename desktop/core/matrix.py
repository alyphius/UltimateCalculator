"""Matrix operations, linear systems and polynomial roots (NumPy based)."""
import re

import numpy as np

from .safe_eval import CalcError, evaluate, format_number

EPS = 1e-10


def parse_matrix(text):
    rows = [r for r in re.split(r"[\n;]+", text.strip()) if r.strip()]
    if not rows:
        raise CalcError("Matrix is empty")
    data = []
    for r in rows:
        parts = [p for p in re.split(r"[,\s]+", r.strip()) if p]
        data.append([float(evaluate(p)) for p in parts])
    if len({len(r) for r in data}) != 1:
        raise CalcError("All rows must have the same number of columns")
    return np.array(data, dtype=float)


def fmt_scalar(v):
    if isinstance(v, (complex, np.complexfloating)):
        re_, im = float(v.real), float(v.imag)
        if abs(im) < EPS:
            return format_number(0.0 if abs(re_) < EPS else re_)
        i_txt = format_number(abs(im)) + "i"
        if abs(re_) < EPS:
            return ("-" if im < 0 else "") + i_txt
        return f"{format_number(re_)} {'+' if im >= 0 else '−'} {i_txt}"
    v = float(v)
    return format_number(0.0 if abs(v) < EPS else v)


def format_matrix(M):
    M = np.atleast_2d(M)
    cells = [[fmt_scalar(v) for v in row] for row in M]
    width = max(len(c) for row in cells for c in row)
    return "\n".join("[ " + "  ".join(c.rjust(width) for c in row) + " ]" for row in cells)


def _square(A, name="A"):
    if A.shape[0] != A.shape[1]:
        raise CalcError(f"Matrix {name} must be square")


def rref(A):
    M = A.astype(float).copy()
    rows, cols = M.shape
    r = 0
    for c in range(cols):
        if r >= rows:
            break
        pivot = max(range(r, rows), key=lambda i: abs(M[i, c]))
        if abs(M[pivot, c]) < EPS:
            continue
        M[[r, pivot]] = M[[pivot, r]]
        M[r] /= M[r, c]
        for i in range(rows):
            if i != r:
                M[i] -= M[i, c] * M[r]
        r += 1
    return M


OPERATIONS = ["A + B", "A − B", "A × B", "det(A)", "inverse(A)", "transpose(A)",
              "rank(A)", "trace(A)", "eigenvalues(A)", "RREF(A)", "A ^ n"]


def matrix_operation(op, A, B=None, n=2):
    if op in ("A + B", "A − B", "A × B") and B is None:
        raise CalcError("This operation needs matrix B")
    if op == "A + B" or op == "A − B":
        if A.shape != B.shape:
            raise CalcError(f"Shapes differ: A is {A.shape}, B is {B.shape}")
        return format_matrix(A + B if op == "A + B" else A - B)
    if op == "A × B":
        if A.shape[1] != B.shape[0]:
            raise CalcError(f"Cannot multiply {A.shape} by {B.shape} (columns of A must equal rows of B)")
        return format_matrix(A @ B)
    if op == "det(A)":
        _square(A)
        return "det(A) = " + fmt_scalar(np.linalg.det(A))
    if op == "inverse(A)":
        _square(A)
        if abs(np.linalg.det(A)) < EPS:
            raise CalcError("Matrix is singular (determinant is 0) – no inverse")
        return format_matrix(np.linalg.inv(A))
    if op == "transpose(A)":
        return format_matrix(A.T)
    if op == "rank(A)":
        return f"rank(A) = {np.linalg.matrix_rank(A)}"
    if op == "trace(A)":
        _square(A)
        return "trace(A) = " + fmt_scalar(np.trace(A))
    if op == "eigenvalues(A)":
        _square(A)
        vals = np.linalg.eigvals(A)
        return "\n".join(f"λ{i + 1} = {fmt_scalar(v)}" for i, v in enumerate(vals))
    if op == "RREF(A)":
        return format_matrix(rref(A))
    if op == "A ^ n":
        _square(A)
        return format_matrix(np.linalg.matrix_power(A, int(n)))
    raise CalcError("Unknown operation")


# ---------------------------------------------------------------- equations
def parse_equations(text):
    """Parse lines like '2x + 3y = 8' into (A, b, variable_names)."""
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    if not lines:
        raise CalcError("Enter at least one equation")
    parsed, variables = [], []
    for line in lines:
        if line.count("=") != 1:
            raise CalcError(f"Each equation needs exactly one '=': {line}")
        coeffs, const = {}, 0.0
        for side, sign in zip(line.split("="), (1, -1)):
            side = side.replace(" ", "").replace("−", "-")
            for term in re.findall(r"[+-]?[^+\-]+", side):
                m = re.fullmatch(r"([+-]?)(\d*\.?\d*)\*?([A-Za-z])", term)
                if m:
                    coef = float(m.group(2)) if m.group(2) not in ("", ".") else 1.0
                    coef = -coef if m.group(1) == "-" else coef
                    var = m.group(3)
                    if var not in variables:
                        variables.append(var)
                    coeffs[var] = coeffs.get(var, 0.0) + sign * coef
                else:
                    try:
                        const += sign * float(evaluate(term))
                    except CalcError:
                        raise CalcError(f"Cannot read term '{term}' in: {line}") from None
        parsed.append((coeffs, -const))
    variables.sort()
    A = np.array([[c.get(v, 0.0) for v in variables] for c, _ in parsed])
    b = np.array([k for _, k in parsed])
    return A, b, variables


def solve_system(A, b, names=None):
    n = A.shape[1]
    names = names or [f"x{i + 1}" for i in range(n)]
    rank_a = np.linalg.matrix_rank(A)
    rank_ab = np.linalg.matrix_rank(np.column_stack([A, b]))
    if rank_a != rank_ab:
        return "No solution – the equations are inconsistent."
    if rank_a < n:
        return f"Infinitely many solutions (rank {rank_a} < {n} unknowns)."
    x = np.linalg.solve(A, b) if A.shape[0] == n else np.linalg.lstsq(A, b, rcond=None)[0]
    return "\n".join(f"{nm} = {fmt_scalar(v)}" for nm, v in zip(names, x))


def polynomial_roots(coeffs):
    coeffs = list(coeffs)
    while coeffs and abs(coeffs[0]) < EPS:
        coeffs.pop(0)
    if len(coeffs) < 2:
        raise CalcError("Need a polynomial of degree 1 or higher")
    lines = []
    if len(coeffs) == 3:
        a, b, c = coeffs
        disc = b * b - 4 * a * c
        lines.append(f"Quadratic: discriminant = {format_number(disc)}  "
                     f"({'two real roots' if disc > 0 else 'one repeated root' if disc == 0 else 'two complex roots'})")
    roots = np.roots(coeffs)
    lines += [f"x{i + 1} = {fmt_scalar(r)}" for i, r in enumerate(roots)]
    return "\n".join(lines)
