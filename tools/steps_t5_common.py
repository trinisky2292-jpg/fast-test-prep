"""Shared helpers for the Topic 5 worked-answer generators (own copy, independent of other topics)."""
import re
from decimal import Decimal, getcontext
from fractions import Fraction
from math import gcd

getcontext().prec = 40


def F(s):
    return Fraction(str(s).replace(",", "").replace("$", "").strip())


def fmt(x, commas=False):
    """Fraction -> plain text: integer, terminating decimal, or a/b."""
    x = Fraction(x)
    if x.denominator == 1:
        s = str(abs(x.numerator))
        if commas and len(s) > 3:
            s = f"{int(s):,}"
        return ("-" if x < 0 else "") + s
    d = x.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d != 1:
        return f"{x.numerator}/{x.denominator}"
    dec = Decimal(abs(x.numerator)) / Decimal(x.denominator)
    s = format(dec.normalize(), "f")
    if commas:
        ip, fp = s.split(".")
        ip = f"{int(ip):,}"
        s = ip + "." + fp
    return ("-" if x < 0 else "") + s


def terminating(x):
    x = Fraction(x)
    d = x.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    return d == 1


def money(x):
    x = Fraction(x)
    s = fmt(x)
    if "/" in s:
        return "$" + s
    if "." in s:
        ip, fp = s.split(".")
        if len(fp) < 2:
            fp = fp + "0" * (2 - len(fp))
        return f"${ip}.{fp}"
    return f"${s}"


def lcm(a, b):
    return a * b // gcd(a, b)


def cap(s):
    return s[:1].upper() + s[1:]


def strip_end(s):
    return s.strip().rstrip(".")


# ---------- canonical forms of a choice ----------
def c_num(text):
    """Leading number of a choice, ignoring $, commas and unit words."""
    t = text.strip().replace("−", "-").replace("$", "")
    t = re.sub(r"(?<=\d),(?=\d{3})", "", t)
    m = re.match(r"-?\d+(?:\.\d+)?", t)
    return Fraction(m.group(0)) if m else None


def c_ratio(text):
    m = re.match(r"^(\d+):(\d+)$", text.strip())
    return (int(m.group(1)), int(m.group(2))) if m else None


def c_point(text):
    m = re.match(r"^\((\d+), (\d+)\)$", text.strip())
    return (int(m.group(1)), int(m.group(2))) if m else None


def c_text(text):
    return strip_end(text).lower()


def build_mistakes(q, canon, ans, cands):
    """cands = [(key, sentence)]. A wrong choice gets a note only if its canonical value
    equals a candidate's key. Keys that equal the right answer, or that appear twice with
    different sentences, are dropped (never guess)."""
    correct = q["correctAnswer"]
    got = canon(q["choices"][correct])
    assert got == ans, (q["id"], "key", q["choices"][correct], "mine", ans)
    seen = {}
    for k, s in cands:
        if k is None or k == ans:
            continue
        if k in seen and seen[k] != s:
            seen[k] = None
        else:
            seen[k] = s
    out = {}
    for L, t in q["choices"].items():
        if L == correct:
            continue
        v = canon(t)
        if v is not None and seen.get(v):
            out[L] = seen[v]
    return out


def answer_line(q, lead="So the answer is"):
    t = strip_end(q["choices"][q["correctAnswer"]])
    return f"{lead} {t}."
