"""Shared helpers for the t2 (integers) worked-answer generators."""
import re
from fractions import Fraction

LET = "ABCD"


class Mismatch(Exception):
    """Our computed answer disagrees with the answer key."""


def F(x):
    return Fraction(x)


def fnum(n):
    n = Fraction(n)
    return str(n.numerator) if n.denominator == 1 else f"{n.numerator}/{n.denominator}"


def par(n):
    s = fnum(n)
    return f"({s})" if Fraction(n) < 0 else s


def sz(n):
    return fnum(abs(Fraction(n)))


NUM_RE = re.compile(r"[-+]?\d+(?:\.\d+)?(?:/\d+)?")


def cval(text):
    """First number in a choice text, as a Fraction, or None."""
    m = NUM_RE.search(text)
    if not m:
        return None
    return Fraction(m.group(0))


OPER = r"(?:\(-?\d+\)|-?\d+)"
EXPR_RE = re.compile(OPER + r"(?: [-+x/] " + OPER + r")+")


def parse_expr(text):
    m = EXPR_RE.search(text)
    if not m:
        return None
    s = m.group(0)
    parts = s.split(" ")
    terms = []
    ops = []
    for i, p in enumerate(parts):
        if i % 2 == 0:
            terms.append(int(p.strip("()")))
        else:
            ops.append(p)
    return s, terms, ops


def ev(terms, ops):
    r = Fraction(terms[0])
    for o, t in zip(ops, terms[1:]):
        if o == "+":
            r = r + t
        elif o == "-":
            r = r - t
        elif o == "x":
            r = r * t
        else:
            r = r / t
    return r


def key_text(q):
    return q["choices"][q["correctAnswer"]]


def check_key_value(q, val):
    kv = cval(key_text(q))
    if kv is None or kv != Fraction(val):
        raise Mismatch(f"{q['id']}: key {q['correctAnswer']} = '{key_text(q)}' but computed {fnum(val)}")


def wrong_letters(q):
    return [l for l in q["choices"] if l != q["correctAnswer"]]


def assign(q, cands):
    """cands: list of (value, message). First match per wrong choice wins."""
    out = {}
    for l in wrong_letters(q):
        v = cval(q["choices"][l])
        if v is None:
            continue
        for cv, msg in cands:
            if Fraction(cv) == v:
                out[l] = msg
                break
    return out


def final_line(q, expr, r):
    kt = key_text(q)
    if kt.strip() == fnum(r) or kt.strip() == "+" + fnum(r):
        return f"So {expr} = {fnum(r)}."
    return f"So {expr} = {fnum(r)}. That is choice {q['correctAnswer']}: {kt}."
