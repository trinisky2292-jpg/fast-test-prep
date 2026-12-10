"""Shared helpers for Topic 6 (percent) worked answers. Independent of other topics."""
import re
from decimal import Decimal as D, InvalidOperation
from fractions import Fraction as F
from math import gcd


def fs(x):
    """Fraction -> plain number string with commas for thousands."""
    x = F(x)
    neg = x < 0
    x = abs(x)
    if x.denominator == 1:
        s = f"{x.numerator:,}"
    else:
        d = D(x.numerator) / D(x.denominator)
        s = format(d.normalize(), "f")
        assert "." in s, s
        ip, _, fp = s.partition(".")
        s = f"{int(ip):,}.{fp}"
    return ("-" if neg else "") + s


def decs(x):
    """Like fs but always shows a decimal point (2 -> 2.0)."""
    s = fs(x)
    return s if "." in s else s + ".0"


def pct(x):
    return fs(x) + "%"


def parse(s):
    """Canonical key of a choice or a candidate string."""
    t = s.strip().replace(",", "").replace("$", "")
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)%", t)
    if m:
        return ("p", F(D(m.group(1))))
    m = re.fullmatch(r"(\d+)/(\d+)", t)
    if m:
        return ("f", int(m.group(1)), int(m.group(2)))
    t2 = re.sub(r" times$", "", t)
    try:
        return ("n", F(D(t2)))
    except (InvalidOperation, ValueError):
        return ("t", t.lower())


def P(x):
    return ("p", F(x))


def N(x):
    return ("n", F(x))


def Fr(a, b):
    return ("f", a, b)


def T(s):
    return parse(s)


def val_item(s):
    """Numeric value of an item such as 1/5, 0.5, 5%, 3.0."""
    k = parse(s)
    if k[0] == "p":
        return k[1] / 100
    if k[0] == "n":
        return k[1]
    if k[0] == "f":
        return F(k[1], k[2])
    raise ValueError(s)


def raw_item(s):
    """Value if the percent sign is ignored (the classic ordering slip)."""
    k = parse(s)
    if k[0] == "p":
        return k[1]
    return val_item(s)


def split_items(text):
    return [x.strip() for x in re.split(r",\s*(?:and\s+|or\s+)?|\s+(?:and|or)\s+", text) if x.strip()]


def find_letter(q, key):
    hits = [L for L, c in q["choices"].items() if parse(c) == key]
    return hits


def build_mistakes(q, cands):
    """For each wrong choice, the first candidate whose key equals the choice's key."""
    out = {}
    ans = q["correctAnswer"]
    for L, c in sorted(q["choices"].items()):
        if L == ans:
            continue
        k = parse(c)
        for ck, sentence in cands:
            if ck == k:
                out[L] = sentence
                break
    return out


def times(a, b):
    return fs(F(a) * F(b))
