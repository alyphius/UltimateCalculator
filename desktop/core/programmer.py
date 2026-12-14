"""Programmer-mode helpers: base conversion, word sizes and bitwise arithmetic."""
import ast
import re

from .safe_eval import CalcError

BASES = {"HEX": 16, "DEC": 10, "OCT": 8, "BIN": 2}
WORD_SIZES = {"BYTE": 8, "WORD": 16, "DWORD": 32, "QWORD": 64}
_DIGITS = "0123456789ABCDEF"


def mask(value, bits):
    return value & ((1 << bits) - 1)


def to_signed(value, bits):
    value = mask(value, bits)
    return value - (1 << bits) if value >> (bits - 1) else value


def to_base(value, base):
    if value == 0:
        return "0"
    n, out = abs(value), ""
    while n:
        out = _DIGITS[n % base] + out
        n //= base
    return ("-" if value < 0 else "") + out


def format_all(value, bits):
    """Return ({'HEX':..,'DEC':..,'OCT':..,'BIN':..}, signed_value)."""
    u = mask(value, bits)
    return {name: to_base(u, b) for name, b in BASES.items()}, to_signed(u, bits)


def group_bits(value, bits):
    """Binary string grouped in nibbles, e.g. '0000 1010'."""
    s = format(mask(value, bits), f"0{bits}b")
    return " ".join(s[i:i + 4] for i in range(0, bits, 4))


_WORD_OPS = [(r"\bAND\b", "&"), (r"\bOR\b", "|"), (r"\bXOR\b", "^"),
             (r"\bNOT\b", "~"), (r"\bMOD\b", "%"), (r"\bLSH\b", "<<"), (r"\bRSH\b", ">>")]


def parse_int(text, base):
    text = text.strip().replace("_", "").replace(" ", "")
    if not text:
        raise CalcError("Empty value")
    try:
        return int(text, base)
    except ValueError:
        raise CalcError(f"'{text}' is not a valid base-{base} number") from None


def _eval_int(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return node.value
    if isinstance(node, ast.BinOp):
        a, b = _eval_int(node.left), _eval_int(node.right)
        op = type(node.op)
        if op is ast.Add: return a + b
        if op is ast.Sub: return a - b
        if op is ast.Mult: return a * b
        if op is ast.FloorDiv:
            if b == 0: raise CalcError("Division by zero")
            return a // b
        if op is ast.Mod:
            if b == 0: raise CalcError("Division by zero")
            return a % b
        if op is ast.BitAnd: return a & b
        if op is ast.BitOr: return a | b
        if op is ast.BitXor: return a ^ b
        if op in (ast.LShift, ast.RShift):
            if b < 0 or b > 256: raise CalcError("Invalid shift amount")
            return a << b if op is ast.LShift else a >> b
        if op is ast.Pow:
            if b < 0 or b > 256: raise CalcError("Invalid exponent")
            return a ** b
    if isinstance(node, ast.UnaryOp):
        v = _eval_int(node.operand)
        if isinstance(node.op, ast.Invert): return ~v
        if isinstance(node.op, ast.USub): return -v
        if isinstance(node.op, ast.UAdd): return v
    raise CalcError("Unsupported expression")


def prog_eval(text, base, bits):
    """Evaluate an integer expression written in ``base``; result wrapped to ``bits``."""
    s = text.strip()
    for k, v in {"×": "*", "÷": "//", "−": "-"}.items():
        s = s.replace(k, v)
    for pat, rep in _WORD_OPS:
        s = re.sub(pat, rep, s, flags=re.I)
    num = (r"0[xX][0-9A-Fa-f]+|[0-9A-Fa-f]+" if base == 16
           else r"0[xX][0-9A-Fa-f]+|0[bB][01]+|0[oO][0-7]+|[0-9A-Fa-f]+")
    parts = []
    for tok in re.findall(num + r"|<<|>>|//|\*\*|\S", s):
        if re.fullmatch(num, tok):
            low = tok.lower()
            if low.startswith("0x"): parts.append(str(int(tok, 16)))
            elif low.startswith("0b") and base != 16: parts.append(str(int(tok, 2)))
            elif low.startswith("0o"): parts.append(str(int(tok, 8)))
            else: parts.append(str(parse_int(tok, base)))
        else:
            parts.append(tok)
    if not parts:
        raise CalcError("Empty expression")
    try:
        tree = ast.parse(" ".join(parts), mode="eval").body
    except SyntaxError:
        raise CalcError("Syntax error") from None
    return mask(_eval_int(tree), bits)
