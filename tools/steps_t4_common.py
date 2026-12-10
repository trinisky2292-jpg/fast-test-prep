"""Shared helpers for Topic 4 steps (equations and inequalities). Independent of the other topics."""
import re
from fractions import Fraction as F


class Mismatch(Exception):
    """The computed answer disagrees with the key: skip the question and report it."""


# ---------- numbers ----------

def tokval(t):
    t = t.strip()
    if "/" in t:
        n, d = t.split("/")
        return F(int(n), int(d))
    return F(t)


def places(t):
    return len(t.split(".")[1]) if "." in t else 0


def fmt(v, p=0):
    """Exact decimal text of Fraction v with p places (p=0 means integer)."""
    v = F(v)
    assert (v * 10 ** p).denominator == 1, (v, p)
    if p == 0:
        return str(int(v))
    n = int(abs(v) * 10 ** p)
    digits = str(n).rjust(p + 1, "0")
    return ("-" if v < 0 else "") + digits[:-p] + "." + digits[-p:]


def fmt_free(v, maxp=2):
    """Shortest exact decimal text, or None when it does not terminate within maxp places."""
    v = F(v)
    for p in range(0, maxp + 1):
        if (v * 10 ** p).denominator == 1:
            return fmt(v, p)
    return None


def fmt_frac(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def close_to_tok(cand, tok):
    """Does candidate value cand (Fraction) equal the choice number token (allowing 2-place rounding)?"""
    try:
        tv = tokval(tok)
    except Exception:
        return False
    if cand == tv:
        return True
    p = places(tok)
    if p >= 2 and "/" not in tok:
        if fmt_free(cand, p) is None:  # does not terminate: compare rounded
            return abs(float(cand) - float(tv)) <= 0.5 * 10 ** -p + 1e-12
    return False


# ---------- evaluating arithmetic text ----------

def _py(expr, var=None):
    e = expr.strip()
    e = re.sub(r"(?<=[\d)]) x (?=[\d(])", "*", e)
    e = re.sub(r"(\d+\.\d+|\d+)", lambda m: f'F("{m.group(1)}")', e)
    if var:
        e = re.sub(rf"\b{var}\b", "V", e)
    e = re.sub(r"\)(?=[FV(])", ")*", e)
    return e


def ev(expr, var=None, val=None):
    # Local, offline tool: expr is arithmetic text from our own question file, rewritten by _py()
    # into F(...) numbers, + - * / and parentheses only. Not reachable from the web.
    return eval(_py(expr, var), {"__builtins__": {}}, {"F": F, "V": F(val) if val is not None else None})


def article(w):
    return "an" if w[0].lower() in "aeiou" else "a"


def cap(s):
    return s[0].upper() + s[1:]


def finish(steps, check, mistakes):
    return {"steps": steps, "check": check, "mistakes": mistakes}


def answer_line(kt):
    """Last step. A plain 'x = 4' is written as is; any sentence is quoted so no capital lands mid-sentence."""
    if re.fullmatch(r"[a-z] = -?[\d./]+", kt):
        return f"So the answer is {kt}."
    return f'So the answer is "{kt}".'
