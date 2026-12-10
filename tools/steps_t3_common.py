"""Shared helpers for the t3 (numeric and algebraic expressions) worked-answer generators.

Two engines live here:
  * a step-by-step order-of-operations engine over numeric token lists
    (used for exponents, order of operations and substituting into expressions);
  * small helpers to compare algebra expressions (by evaluating at points).
"""
import itertools
import re
from decimal import Decimal
from fractions import Fraction
from math import gcd

LET = "ABCD"


class Mismatch(Exception):
    """Our computed answer disagrees with the answer key."""


# ---------------------------------------------------------------- numbers
def fmt(v):
    v = Fraction(v)
    if v.denominator == 1:
        return str(v.numerator)
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d != 1:
        return f"{v.numerator}/{v.denominator}"
    return format((Decimal(v.numerator) / Decimal(v.denominator)).normalize(), "f")


def terminating(v):
    v = Fraction(v)
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    return d == 1


def norm(s):
    return (s.replace("×", "x").replace("÷", "÷").replace("−", "-")
            .replace("“", '"').replace("”", '"'))


def choice_num(text):
    m = re.fullmatch(r"\$?(-?\d+(?:\.\d+)?)(?: [A-Za-z ]+)?", norm(text).strip())
    return Fraction(Decimal(m.group(1))) if m else None


# ---------------------------------------------------------------- expression eval (algebra or numeric)
_SAMPLE_POINTS = [
    (2, 3, 5, 7), (3, 5, 2, 11), (5, 2, 7, 3), (7, 11, 3, 2), (4, 9, 6, 5),
]
_VARS = "abcdefghijklmnopqrstuvwxyz"


def _to_py(s):
    # Inputs are our own question/choice strings; ascii x is always a letter here, the times sign is U+00D7.
    s = s.replace("\u00d7", "*").replace("\u00f7", "/").replace("\u2212", "-").replace("^", "**")
    s = re.sub(r"(?<=\d)(?=[a-z(])", "*", s)
    s = re.sub(r"(?<=[a-z])(?=[a-z(])", "*", s)
    s = re.sub(r"(?<=\))(?=[\da-z(])", "*", s)
    s = re.sub(r"(\d+(?:\.\d+)?)", r"_F('\1')", s)
    return s


def eval_expr(s, env=None):
    env = dict(env or {})
    env["_F"] = lambda t: Fraction(Decimal(t))
    # Safe enough: restricted builtins, and the text comes from our own data files, never from users.
    return eval(_to_py(s), {"__builtins__": {}}, env)


def letters(s):
    return sorted(set(re.findall(r"[a-z]", s)))


def same_expr(a, b):
    """True when two expressions are equal as formulas (compared at several points)."""
    try:
        vs = sorted(set(letters(a)) | set(letters(b)))
        for pt in _SAMPLE_POINTS:
            env = {v: Fraction(pt[i % len(pt)] + i) for i, v in enumerate(vs)}
            if eval_expr(a, env) != eval_expr(b, env):
                return False
        return True
    except (SyntaxError, ZeroDivisionError, TypeError, NameError):
        return False


# ---------------------------------------------------------------- order-of-operations engine
OPS = {"+": "+", "-": "-", "x": "x", "X": "x", "÷": "÷"}
NAME = {"+": "adding", "-": "subtracting", "x": "multiplying", "÷": "dividing"}


def tokenize(text):
    """Numeric expression text -> tokens.  Numbers become Fractions."""
    text = norm(text)
    toks = []
    for m in re.finditer(r"\d+(?:\.\d+)?|[()+\-x÷^]", text):
        t = m.group(0)
        toks.append(Fraction(Decimal(t)) if t[0].isdigit() else t)
    return toks


def render(toks):
    out = ""
    for t in toks:
        if isinstance(t, Fraction):
            s = fmt(t)
            out += f"({s})" if t < 0 else s
        elif t in ("+", "-", "x", "X", "÷"):
            out += f" {OPS[t]} "
        else:
            out += t
    return out


def _apply(a, op, b):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op in ("x", "X"):
        return a * b
    if op == "÷":
        return a / b
    if op == "^":
        return a ** int(b)
    raise ValueError(op)


def _action_text(a, op, b, r):
    if op == "^":
        n = int(b)
        if n == 1:
            return f"{fmt(a)}^1 = {fmt(r)}"
        if n <= 4:
            chain = " x ".join([fmt(a)] * n)
            return f"{fmt(a)}^{n} = {chain} = {fmt(r)}"
        return f"{fmt(a)}^{n} = {fmt(r)}"
    sa = f"({fmt(a)})" if a < 0 else fmt(a)
    sb = f"({fmt(b)})" if b < 0 else fmt(b)
    return f"{sa} {OPS[op]} {sb} = {fmt(r)}"


def run(toks, exp="first", prec="normal", ignore_parens=False):
    """Evaluate tokens step by step.

    exp: 'first' (exponents before x and /), 'ltr' (exponent treated like any other left-to-right op)
    prec: 'normal' or 'ltr' (all of x / + - strictly left to right) or 'addfirst'.
    Returns (value, actions) with action = dict(kind, a, op, b, r, text, state).
    """
    toks = list(toks)
    if ignore_parens:
        toks = [t for t in toks if t not in ("(", ")")]
    actions = []
    guard = 0
    while True:
        guard += 1
        if guard > 60:
            raise ValueError("loop")
        if "(" in toks:
            i = max(k for k, t in enumerate(toks) if t == "(")
            j = toks.index(")", i)
            s, e, inparen = i + 1, j, True
        else:
            s, e, inparen = 0, len(toks), False
        sub = toks[s:e]
        if len(sub) == 1:
            if inparen:
                toks[i:j + 1] = sub
                continue
            break
        if not sub:
            raise ValueError("empty")
        idx = None
        kind = None
        if exp == "first" and "^" in sub:
            idx = sub.index("^")
            kind = "exp"
        elif prec == "ltr" or exp == "ltr":
            cand = [k for k, t in enumerate(sub) if t in ("+", "-", "x", "X", "÷", "^")]
            if prec == "normal" and exp == "ltr":
                cand = [k for k in cand if sub[k] in ("x", "X", "÷", "^")] or cand
            idx = cand[0]
        elif prec == "addfirst":
            cand = [k for k, t in enumerate(sub) if t in ("+", "-")] or \
                   [k for k, t in enumerate(sub) if t in ("x", "X", "÷")]
            idx = cand[0]
        else:
            cand = [k for k, t in enumerate(sub) if t in ("x", "X", "÷")] or \
                   [k for k, t in enumerate(sub) if t in ("+", "-")]
            idx = cand[0]
        op = sub[idx]
        if kind is None:
            kind = ("exp" if op == "^" else "muldiv" if op in ("x", "X", "÷") else "addsub")
        a, b = sub[idx - 1], sub[idx + 1]
        if not (isinstance(a, Fraction) and isinstance(b, Fraction)):
            raise ValueError("operand")
        r = _apply(a, op, b)
        if op == "^" and (b < 0 or b.denominator != 1):
            raise ValueError("exp")
        txt = _action_text(a, op, b, r)
        sub[idx - 1:idx + 2] = [r]
        toks[s:e] = sub
        if inparen and len(sub) == 1:
            toks[i:i + 3] = [r]
        actions.append(dict(kind="brackets" if inparen else kind, a=a, op=op, b=b, r=r,
                            text=txt, state=render(toks)))
    return toks[0], actions


def merge_stages(actions):
    """Group consecutive actions of the same kind into stages."""
    stages = []
    for ac in actions:
        if stages and stages[-1]["kind"] == ac["kind"]:
            stages[-1]["acts"].append(ac)
        else:
            stages.append(dict(kind=ac["kind"], acts=[ac]))
    return stages


def stage_prefix(st):
    ops = {a["op"] for a in st["acts"]}
    k = st["kind"]
    if k == "brackets":
        return "Work inside the brackets first: "
    if k == "exp":
        return "Do the exponent: " if len(st["acts"]) == 1 else "Do the exponents: "
    if k == "muldiv":
        if ops <= {"x", "X"}:
            return "Multiply: "
        if ops <= {"÷"}:
            return "Divide: "
        return "Multiply and divide from left to right: "
    if ops <= {"+"}:
        return "Add: "
    if ops <= {"-"}:
        return "Subtract: "
    return "Add and subtract from left to right: "


def stage_steps(actions):
    stages = merge_stages(actions)
    out = []
    for n, st in enumerate(stages):
        last = n == len(stages) - 1
        txt = stage_prefix(st) + ", ".join(a["text"] for a in st["acts"]) + "."
        if not last:
            txt += f" Now: {st['acts'][-1]['state']}."
        out.append(txt)
    return out


def back_check(actions):
    """One sentence checking the last action backwards."""
    ac = actions[-1]
    a, op, b, r = ac["a"], ac["op"], ac["b"], ac["r"]
    if op == "+":
        return f"Check the last step backwards: {fmt(r)} - {fmt(b)} = {fmt(a)}."
    if op == "-":
        return f"Check the last step backwards: {fmt(r)} + {fmt(b)} = {fmt(a)}."
    if op in ("x", "X"):
        if b == 0:
            return "Check: any number times 0 is 0."
        return f"Check the last step backwards: {fmt(r)} ÷ {fmt(b)} = {fmt(a)}."
    if op == "÷":
        return f"Check the last step backwards: {fmt(r)} x {fmt(b)} = {fmt(a)}."
    n = int(b)
    return f"Check by multiplying again: " + " x ".join([fmt(a)] * n) + f" = {fmt(r)}."


# ---------------------------------------------------------------- common mistakes on a numeric token list
def _try(toks, **kw):
    try:
        v, acts = run(toks, **kw)
    except (ZeroDivisionError, ValueError, OverflowError):
        return None
    if not terminating(v) or abs(v) > 10**9:
        return None
    return v, acts


def _trace(acts):
    return ", then ".join(a["text"] for a in acts)


def numeric_candidates(toks, correct, implicit_concat=False):
    """List of (value, sentence) for slips that give exactly that value.  Priority order."""
    toks = list(toks)
    out = []

    def add(res, desc, shown=None):
        if res is None:
            return
        v, acts = res
        if v == correct:
            return
        lead = f"{fmt(v)} comes from {desc}"
        if not acts:
            out.append((v, f"{lead}."))
            return
        if shown and len(acts) > 1:
            lead += f" ({shown})"
        out.append((v, f"{lead}: {_trace(acts)}."))

    has_low = any(t in ("+", "-") for t in toks)
    has_high = any(t in ("x", "X", "÷") for t in toks)
    has_par = "(" in toks
    has_exp = "^" in toks

    if has_low and has_high:
        add(_try(toks, prec="ltr"), "working strictly left to right instead of doing multiplication and division first")
    if has_exp and (has_low or has_high):
        add(_try(toks, exp="ltr", prec="ltr"), "working strictly left to right, so the exponent is done too late")
        add(_try(toks, exp="ltr"), "multiplying or dividing before the exponent instead of doing the exponent first")
    if has_par:
        add(_try(toks, ignore_parens=True), "ignoring the brackets and using the normal order",
            render([t for t in toks if t not in ("(", ")")]))
    # (a + b)^2 -> a^2 + b^2
    if len(toks) == 7 and toks[0] == "(" and toks[2] == "+" and toks[4] == ")" and toks[5] == "^" and toks[6] == 2:
        a, b = toks[1], toks[3]
        v = a * a + b * b
        if v != correct:
            out.append((v, f"{fmt(v)} comes from squaring each number inside the brackets separately: "
                           f"{fmt(a)}^2 + {fmt(b)}^2 = {fmt(a*a)} + {fmt(b*b)} = {fmt(v)}."))
    # every ^ treated as x / + / ignored
    if has_exp and sum(1 for t in toks if t == "^") >= 2:
        def swap_all(newop):
            t2 = []
            k = 0
            while k < len(toks):
                if toks[k] == "^":
                    t2.append(newop)
                else:
                    t2.append(toks[k])
                k += 1
            return t2
        t2 = swap_all("x")
        add(_try(t2), "treating each exponent as multiplication", render(t2))
        t2 = swap_all("+")
        add(_try(t2), "adding the base and the exponent instead of using the exponent", render(t2))
        # drop the exponent
        t2 = []
        k = 0
        while k < len(toks):
            if toks[k] == "^":
                k += 2
                continue
            t2.append(toks[k])
            k += 1
        add(_try(t2), "forgetting the exponent", render(t2))
    # per-position variants
    for k, t in enumerate(toks):
        if t == "^":
            a, b = toks[k - 1], toks[k + 1]
            if not (isinstance(a, Fraction) and isinstance(b, Fraction)):
                continue
            # swap base and exponent
            t2 = toks[:k - 1] + [b, "^", a] + toks[k + 2:]
            add(_try(t2), "swapping the base and the exponent", render(t2))
            # concat
            if a.denominator == 1 and b.denominator == 1 and 0 <= a < 10 and 0 <= b < 10:
                t2 = toks[:k - 1] + [Fraction(int(f"{int(a)}{int(b)}"))] + toks[k + 2:]
                add(_try(t2), f"writing the base and exponent side by side as {int(a)}{int(b)}", render(t2))
            # only this exponent as x
            t2 = toks[:k] + ["x"] + toks[k + 1:]
            add(_try(t2), f"treating {fmt(a)}^{fmt(b)} as {fmt(a)} x {fmt(b)}", render(t2))
            t2 = toks[:k] + ["+"] + toks[k + 1:]
            add(_try(t2), f"adding {fmt(a)} and {fmt(b)} instead of using the exponent", render(t2))
            # forget this exponent
            t2 = toks[:k] + toks[k + 2:]
            add(_try(t2), f"forgetting the exponent on {fmt(a)}", render(t2))
    # implicit multiplication written side by side
    if implicit_concat:
        for k, t in enumerate(toks):
            if t == "X":
                a, b = toks[k - 1], toks[k + 1]
                if isinstance(a, Fraction) and isinstance(b, Fraction) and a.denominator == 1 and b.denominator == 1 \
                        and a >= 0 and b >= 0:
                    t2 = toks[:k - 1] + [Fraction(int(f"{int(a)}{int(b)}"))] + toks[k + 2:]
                    add(_try(t2), f"writing {int(a)} and {int(b)} side by side as {int(a)}{int(b)} instead of multiplying",
                        render(t2))
    # addition/subtraction before multiplication
    if has_low and has_high and not has_par and not has_exp:
        add(_try(toks, prec="addfirst"), "adding or subtracting before multiplying or dividing")
    # stopping early
    if len(toks) >= 3 and toks[-2] in ("+", "-") and isinstance(toks[-1], Fraction) and "(" not in toks:
        word = "adding" if toks[-2] == "+" else "subtracting"
        add(_try(toks[:-2]), f"forgetting the last step of {word} {fmt(toks[-1])}", render(toks[:-2]))
    # operation swaps
    alt = {"+": ["-", "x"], "-": ["+", "x"], "x": ["+", "÷"], "X": ["+", "÷"],
           "÷": ["x", "+", "-"]}
    for k, t in enumerate(toks):
        if t in alt:
            for new in alt[t]:
                t2 = toks[:k] + [new] + toks[k + 1:]
                add(_try(t2), f"{NAME[new]} instead of {NAME[OPS[t]]}", render(t2))
    return out


def match_candidates(cands, choices, correct_letter, kind="num"):
    """Return {letter: sentence} for wrong choices that equal a candidate value."""
    notes = {}
    for letter, text in choices.items():
        if letter == correct_letter:
            continue
        for tgt, sentence in cands:
            if _same(kind, text, tgt):
                notes[letter] = sentence
                break
    return notes


def _same(kind, text, tgt):
    if kind == "num":
        v = choice_num(text)
        return v is not None and v == tgt
    if kind == "expr":
        return same_expr(text, tgt)
    if kind == "text":
        return norm(text).strip().lower() == norm(tgt).strip().lower()
    raise ValueError(kind)


def check_key(choices, correct_letter, kind, target):
    """Assert the keyed choice equals our computed target."""
    text = choices[correct_letter]
    if not _same(kind, text, target):
        raise Mismatch(f"key {correct_letter}={text!r} but computed {target!r}")


# ---------------------------------------------------------------- algebra helpers
def alg_tokens(text):
    """Tokenise an algebra expression from a question.  The question text uses the unicode
    multiplication sign for times and ordinary letters (including x) for variables."""
    text = text.replace("−", "-")
    toks = []
    for m in re.finditer(r"\d+(?:\.\d+)?|[A-Za-z]|[()+\-×÷^]", text):
        t = m.group(0)
        if t[0].isdigit():
            toks.append(Fraction(Decimal(t)))
        elif t.isalpha():
            toks.append(("v", t))
        elif t == "×":
            toks.append("x")
        else:
            toks.append(t)
    # implicit multiplication
    out = []
    for t in toks:
        if out:
            p = out[-1]
            p_val = isinstance(p, (Fraction, tuple)) or p == ")"
            t_open = isinstance(t, (Fraction, tuple)) or t == "("
            if p_val and t_open and not (isinstance(p, Fraction) and isinstance(t, Fraction)):
                out.append("X")
            elif p == ")" and isinstance(t, Fraction):
                out.append("X")
        out.append(t)
    return out


def subst(toks, env):
    return [Fraction(env[t[1]]) if isinstance(t, tuple) else t for t in toks]


def pick_value(expr_text, var, prefer=(4, 5, 6, 10, 8, 3, 2, 12, 9, 7), positive=False):
    """A small whole number for var that keeps every step a whole number."""
    toks = alg_tokens(expr_text)
    for val in prefer:
        try:
            v, acts = run(subst(toks, {var: val}))
        except (ZeroDivisionError, ValueError):
            continue
        if all(a["r"].denominator == 1 and a["r"] >= 0 for a in acts) and v.denominator == 1 and (v > 0 or not positive):
            return val
    raise ValueError("no value")


# ---------------------------------------------------------------- number theory
def factors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def prime_factors(n):
    out = []
    d = 2
    while n > 1:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    return out


def lcm(a, b):
    return a * b // gcd(a, b)


def join_list(items, last="and"):
    items = [str(i) for i in items]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + f" {last} " + items[-1]


# ---------------------------------------------------------------- polynomial helpers (3-6, 3-7)
def term_str(coef, var, first=True):
    """Format one signed term."""
    coef = int(coef)
    mag = abs(coef)
    body = (f"{mag}{var}" if mag != 1 or not var else var) if var else str(mag)
    if first:
        return ("-" if coef < 0 else "") + body
    return (" - " if coef < 0 else " + ") + body


def terms_str(terms):
    """terms: list of (coef, var) -> 'a + b - c' (zero terms dropped; empty -> '0')."""
    terms = [(c, v) for c, v in terms if c != 0]
    if not terms:
        return "0"
    s = ""
    for i, (c, v) in enumerate(terms):
        s += term_str(c, v, first=(i == 0))
    return s


def combine(terms):
    """Combine like terms.  Variable groups first in order of first appearance, constants last."""
    order = []
    acc = {}
    for c, v in terms:
        if v not in acc:
            acc[v] = 0
            order.append(v)
        acc[v] += c
    vs = [v for v in order if v != ""]
    res = [(acc[v], v) for v in vs]
    if "" in acc:
        res.append((acc[""], ""))
    return res


# ---------------------------------------------------------------- generic helpers
def final_text(choice_text):
    """Choice text safe to paste mid-sentence (no stray capital)."""
    t = choice_text
    if len(t) > 1 and t[0].isupper() and t[1].islower():
        t = t[0].lower() + t[1:]
    return t


def all_whole(acts):
    return all(a["r"].denominator == 1 for a in acts)


def flatten(lists):
    return list(itertools.chain.from_iterable(lists))
