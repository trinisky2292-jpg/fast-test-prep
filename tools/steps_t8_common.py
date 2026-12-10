"""Shared helpers for the t8 (data and statistics) worked-answer generators."""
import re
from fractions import Fraction as Fr

LET = "ABCD"


class Mismatch(Exception):
    """Our computed answer disagrees with the answer key."""


def dec(x):
    """Fraction -> plain text: 7, 7.5, 4.6 (or 1/3 if it does not terminate)."""
    x = Fr(x)
    if x.denominator == 1:
        return str(x.numerator)
    d = x.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d == 1:
        s = f"{float(x):.4f}".rstrip("0").rstrip(".")
        assert Fr(s) == x, (x, s)
        return s
    return f"{x.numerator}/{x.denominator}"


NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")


def cval(text):
    m = NUM_RE.search(text)
    return Fr(m.group(0)) if m else None


def lst(xs):
    return ", ".join(dec(x) for x in xs)


def running(xs):
    """'3 + 7 = 10, 10 + 5 = 15, ...' (or a single sum for two values)."""
    xs = [Fr(x) for x in xs]
    parts = []
    t = xs[0]
    for x in xs[1:]:
        parts.append(f"{dec(t)} + {dec(x)} = {dec(t + x)}")
        t += x
    return ", ".join(parts), t


def median(xs):
    s = sorted(Fr(x) for x in xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def halves(xs):
    s = sorted(Fr(x) for x in xs)
    n = len(s)
    return s[: n // 2], s[(n + 1) // 2:]


def quartiles(xs):
    lo, hi = halves(xs)
    return median(lo), median(xs), median(hi)


def counts(xs):
    c = {}
    for x in xs:
        c[Fr(x)] = c.get(Fr(x), 0) + 1
    return c


def modes(xs):
    c = counts(xs)
    m = max(c.values())
    if m == 1:
        return []
    return sorted(k for k, v in c.items() if v == m)


def plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def times(n):
    return "1 time" if n == 1 else f"{n} times"


def key_text(q):
    return q["choices"][q["correctAnswer"]]


def letter_for(q, pred, what=""):
    """The single choice letter whose text satisfies pred; Mismatch if none or several."""
    ls = [l for l, t in q["choices"].items() if pred(t)]
    if len(ls) != 1:
        raise Mismatch(f"{q['id']}: {len(ls)} choices match computed answer {what}")
    return ls[0]


def letter_num(q, v):
    return letter_for(q, lambda t: cval(t) == Fr(v) and "out of" not in t, dec(v))


def assert_key(q, letter):
    if letter != q["correctAnswer"]:
        raise Mismatch(
            f"{q['id']}: key {q['correctAnswer']} = '{key_text(q)}' but computed {letter} = '{q['choices'][letter]}'")


def assign(q, cands, merge=None):
    """cands: list of (value, name, message). Wrong choice gets a note only if exactly one
    distinct message matches its numeric value (never guess)."""
    out = {}
    key = q["correctAnswer"]
    for l, t in q["choices"].items():
        if l == key:
            continue
        v = cval(t)
        if v is None or "out of" in t:
            continue
        msgs = []
        for cv, name, msg in cands:
            if Fr(cv) == v and msg not in msgs:
                msgs.append(msg)
        if len(msgs) == 1:
            out[l] = msgs[0]
        elif merge and len(msgs) > 1:
            m = merge(v, msgs)
            if m:
                out[l] = m
    return out


def result(steps, check, mistakes):
    return {"steps": steps, "check": check, "mistakes": mistakes}


def final_for(q, text):
    """Last step stating the keyed answer."""
    kt = key_text(q)
    return f"{text} That is choice {q['correctAnswer']}: {kt}"
