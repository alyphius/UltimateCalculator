"""Safe expression evaluator used by the scientific calculator, graphing and forms.

Expressions are parsed with Python's ``ast`` module and only a whitelist of
operations and functions is executed, so no arbitrary code can run.
"""
import ast
import math
import operator
import re


class CalcError(Exception):
    """An error whose message is safe to show to the user."""


# ----------------------------------------------------------------- functions
def _need_ints(*values):
    for v in values:
        if v < 0 or abs(v - round(v)) > 1e-9:
            raise CalcError("n and r must be non-negative integers")


def _factorial(n):
    if n < 0 or abs(n - round(n)) > 1e-9:
        raise CalcError("Factorial needs a non-negative integer")
    n = int(round(n))
    if n > 1000:
        raise CalcError("Factorial too large (max 1000)")
    return math.factorial(n)


def _ncr(n, r):
    _need_ints(n, r)
    return math.comb(int(round(n)), int(round(r)))


def _npr(n, r):
    _need_ints(n, r)
    return math.perm(int(round(n)), int(round(r)))


def _int_args(a, b):
    _need_ints(abs(a), abs(b))
    return int(round(a)), int(round(b))


def make_functions(angle="RAD"):
    """Return the function table for the given angle mode ('DEG' or 'RAD')."""
    deg = str(angle).upper() == "DEG"
    to_rad = math.radians if deg else (lambda v: v)
    from_rad = math.degrees if deg else (lambda v: v)

    def tan(v):
        r = to_rad(v)
        if abs(math.cos(r)) < 1e-12:
            raise CalcError("tan is undefined here")
        return math.tan(r)

    def log(v, base=10):
        return math.log(v) / math.log(base)

    return {
        "sin": lambda v: math.sin(to_rad(v)),
        "cos": lambda v: math.cos(to_rad(v)),
        "tan": tan,
        "asin": lambda v: from_rad(math.asin(v)),
        "acos": lambda v: from_rad(math.acos(v)),
        "atan": lambda v: from_rad(math.atan(v)),
        "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
        "asinh": math.asinh, "acosh": math.acosh, "atanh": math.atanh,
        "ln": math.log, "log": log, "log10": math.log10, "log2": math.log2,
        "sqrt": math.sqrt,
        "cbrt": lambda v: math.copysign(abs(v) ** (1.0 / 3.0), v),
        "exp": math.exp, "abs": abs,
        "floor": math.floor, "ceil": math.ceil,
        "round": lambda v, n=0: round(v, int(n)),
        "sign": lambda v: (v > 0) - (v < 0),
        "fact": _factorial, "factorial": _factorial,
        "ncr": _ncr, "npr": _npr,
        "gcd": lambda a, b: math.gcd(*_int_args(a, b)),
        "lcm": lambda a, b: math.lcm(*_int_args(a, b)),
        "deg": math.degrees, "rad": math.radians,
        "pow": pow, "min": min, "max": max,
    }


CONSTANTS = {"pi": math.pi, "e": math.e, "tau": math.tau, "phi": (1 + 5 ** 0.5) / 2}

# -------------------------------------------------------------- preprocessing
_TOKEN = re.compile(
    r"\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?|[A-Za-z_][A-Za-z_0-9]*|\*\*|//|\S"
)
_SYMBOLS = {"×": "*", "÷": "/", "−": "-", "–": "-", "^": "**", "π": "pi",
            "²": "**2", "³": "**3", "τ": "tau", "φ": "phi"}


def preprocess(text, names):
    """Turn user-friendly input (2π, 5%, 3!, √9, 2(3+4)) into valid Python."""
    s = text.strip()
    for k, v in _SYMBOLS.items():
        s = s.replace(k, v)
    s = re.sub(r"√\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", s)
    s = s.replace("√", "sqrt")
    s = re.sub(r"(\d+(?:\.\d+)?)\s*!", r"fact(\1)", s)
    # postfix percent: "50%" -> "(50/100)"  (but "7 % 3" stays modulo)
    s = re.sub(r"(\d+(?:\.\d*)?)\s*%(?=\s*($|[+\-*/)^]))", r"(\1/100)", s)

    out, prev = [], None
    for tok in _TOKEN.findall(s):
        is_num = tok[0].isdigit() or tok[0] == "."
        is_ident = tok[0].isalpha() or tok[0] == "_"
        if is_ident:
            tok = tok.lower()
        starts_value = is_num or is_ident or tok == "("
        if prev is not None and starts_value:
            prev_is_value = (prev[0].isdigit() or prev[0] == "." or prev == ")"
                             or prev in names)
            if prev_is_value:
                out.append("*")
        out.append(tok)
        prev = tok
    return " ".join(out)


# ------------------------------------------------------------------ evaluator
_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod, ast.Pow: operator.pow}
_UN = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _eval(node, env, funcs):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise CalcError("Unsupported value")
        return node.value
    if isinstance(node, ast.Name):
        if node.id in env:
            return env[node.id]
        raise CalcError(f"Unknown name '{node.id}'")
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
        left = _eval(node.left, env, funcs)
        right = _eval(node.right, env, funcs)
        if isinstance(node.op, ast.Pow) and abs(right) > 10000 and abs(left) > 1:
            raise CalcError("Exponent too large")
        return _BIN[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UN:
        return _UN[type(node.op)](_eval(node.operand, env, funcs))
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.keywords:
            raise CalcError("Unsupported function call")
        fn = funcs.get(node.func.id)
        if fn is None:
            raise CalcError(f"Unknown function '{node.func.id}'")
        return fn(*[_eval(a, env, funcs) for a in node.args])
    raise CalcError("Unsupported expression")


class Expr:
    """A pre-parsed expression that can be evaluated many times (e.g. graphing)."""

    def __init__(self, text, variables=()):
        self.names = set(CONSTANTS) | set(variables)
        source = preprocess(text, self.names)
        if not source:
            raise CalcError("Empty expression")
        try:
            self.tree = ast.parse(source, mode="eval").body
        except SyntaxError:
            raise CalcError("Syntax error") from None

    def __call__(self, angle="RAD", **variables):
        env = dict(CONSTANTS)
        env.update(variables)
        try:
            result = _eval(self.tree, env, make_functions(angle))
        except ZeroDivisionError:
            raise CalcError("Division by zero") from None
        except OverflowError:
            raise CalcError("Result too large") from None
        except ValueError:
            raise CalcError("Math domain error") from None
        except TypeError:
            raise CalcError("Wrong number of arguments") from None
        except RecursionError:
            raise CalcError("Expression too complex") from None
        if isinstance(result, complex):
            raise CalcError("Result is not a real number")
        return result


def evaluate(text, variables=None, angle="DEG"):
    variables = variables or {}
    return Expr(text, variables.keys())(angle, **variables)


def format_number(x):
    """Human-friendly number formatting (12 significant digits)."""
    if isinstance(x, int):
        if abs(x) < 10 ** 15:
            return str(x)
        s = str(abs(x))
        sign = "-" if x < 0 else ""
        return f"{sign}{s[0]}.{s[1:13]}e+{len(s) - 1}"
    if math.isnan(x):
        return "undefined"
    if math.isinf(x):
        return "∞" if x > 0 else "-∞"
    r = float(f"{x:.12g}")
    if r == int(r) and abs(r) < 1e15:
        return str(int(r))
    return f"{x:.12g}"
