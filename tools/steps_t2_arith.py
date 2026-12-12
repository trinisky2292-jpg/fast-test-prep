"""Steps for t2 lessons 2-4 (add), 2-5 (subtract), 2-6 (multiply), 2-7 (divide).
Each step list is computed by program and the final value is asserted against the key."""
import re
from fractions import Fraction
from steps_t2_common import *

NAME = lambda n: "negative" if n < 0 else "positive"

# ---------------------------------------------------------------- addition
def add_pair(a, b):
    """Two short sentences that add a + b. Returns (list, result)."""
    r = a + b
    if a == 0 or b == 0:
        return [f"Adding 0 changes nothing, so the answer is {r}."], r
    if a == -b:
        return [f"{a} and {b} are opposites: the same distance from zero on opposite sides.",
                "Opposites add to 0."], r
    if (a < 0) == (b < 0):
        nm = NAME(a)
        return [f"Both numbers are {nm}. Add the sizes: {abs(a)} + {abs(b)} = {abs(r)}.",
                f"Keep the {nm} sign: {r}."], r
    big, small = (a, b) if abs(a) > abs(b) else (b, a)
    return [f"The signs are different. Subtract the smaller size from the bigger size: {abs(big)} - {abs(small)} = {abs(big) - abs(small)}.",
            f"The bigger size, {abs(big)}, belongs to the {NAME(big)} number {big}, so the answer is {NAME(big)}: {r}."], r


def add_mistakes(terms):
    r = sum(terms)
    c = []
    if len(terms) == 2:
        a, b = terms
        if a != 0 and b != 0:
            if a == -b:
                s = abs(a) + abs(b)
                for v in (s, -s):
                    c.append((v, f"{v} comes from adding the sizes {abs(a)} + {abs(b)}. But {a} and {b} are opposites, and opposites add to 0."))
            elif (a < 0) != (b < 0):
                s = abs(a) + abs(b)
                for v in (s, -s):
                    c.append((v, f"{v} comes from adding the sizes {abs(a)} + {abs(b)}. When the signs are different, subtract the sizes instead."))
                big = a if abs(a) > abs(b) else b
                c.append((-r, f"{-r} has the right size but the wrong sign. The bigger size, {abs(big)}, belongs to the {NAME(big)} number {big}, so the answer is {NAME(big)}."))
            else:
                nm = NAME(a)
                c.append((-r, f"{-r} has the wrong sign. Both numbers are {nm}, so the sum is {nm} too."))
                d = abs(abs(a) - abs(b))
                for v in (d, -d):
                    c.append((v, f"{v} comes from subtracting the sizes. When the signs are the same, add the sizes instead."))
        elif r != 0:
            c.append((-r, f"{-r} has the right size but the wrong sign."))
    else:
        a, b, cc = terms[0], terms[1], terms[2]
        c.append((a + b, f"{a + b} is only the first two numbers added. The last number, {cc}, was left out."))
        c.append((a + b - cc, f"{a + b - cc} comes from subtracting {cc} at the end instead of adding it."))
        s = sum(abs(t) for t in terms)
        c.append((s, f"{s} comes from adding the sizes and ignoring the signs."))
        if r != 0:
            c.append((-r, f"{-r} has the right size but the wrong sign."))
    return c


def which_question(q, kind):
    """Handles 'Which sum/difference/product/quotient ...' with an expression in each choice."""
    t = q["question"]
    vals = {}
    exprs = {}
    for l, ch in q["choices"].items():
        p = parse_expr(ch)
        assert p, (q["id"], ch)
        exprs[l] = p[0]
        vals[l] = ev(p[1], p[2])
    m = re.search(r"equals (-?\d+)", t)
    if m:
        target = int(m.group(1))
        good = [l for l in vals if vals[l] == target]
        cond = f"equals {target}"
    elif "POSITIVE" in t:
        good = [l for l in vals if vals[l] > 0]
        cond = "is positive"
    elif "NEGATIVE" in t:
        good = [l for l in vals if vals[l] < 0]
        cond = "is negative"
    elif "LARGEST" in t:
        mx = max(vals.values())
        good = [l for l in vals if vals[l] == mx]
        cond = "is the largest"
    elif "SMALLEST" in t:
        mn = min(vals.values())
        good = [l for l in vals if vals[l] == mn]
        cond = "is the smallest"
    else:
        raise ValueError(q["id"])
    if good != [q["correctAnswer"]]:
        raise Mismatch(f"{q['id']}: key {q['correctAnswer']} but computed {good} values {vals}")
    w = good[0]
    steps = ["Work out every choice, one at a time."]
    for l in LET:
        steps.append(f"{l}: {exprs[l]} = {fnum(vals[l])}.")
    steps.append(f"Only {w} {cond}, so the answer is {w}: {exprs[w]}.")
    allv = ", ".join(fnum(vals[l]) for l in LET)
    check = f"Check: the four values are {allv}. Only {fnum(vals[w])} {cond}."
    mist = {}
    for l in []:
        v = vals[l]
        if m:
            mist[l] = f"{exprs[l]} = {fnum(v)}, not {target}."
        elif "POSITIVE" in t:
            mist[l] = f"{exprs[l]} = {fnum(v)}, which is not positive."
        elif "NEGATIVE" in t:
            mist[l] = f"{exprs[l]} = {fnum(v)}, which is not negative."
        elif "LARGEST" in t:
            mist[l] = f"{exprs[l]} = {fnum(v)}, which is less than {fnum(vals[w])}."
        else:
            mist[l] = f"{exprs[l]} = {fnum(v)}, which is more than {fnum(vals[w])}."
    return dict(steps=steps, check=check, mistakes=mist)


OVERRIDE = {"2-4-q8": "-3 + 10"}


def get_expr(q):
    ov = OVERRIDE.get(q["id"])
    if ov:
        p = parse_expr(ov)
        return p
    return parse_expr(q["question"])


def add_question(q):
    t = q["question"]
    if t.startswith("Which sum"):
        return which_question(q, "sum")
    p = get_expr(q)
    expr, terms, ops = p
    assert all(o == "+" for o in ops), (q["id"], ops)
    r = sum(terms)
    check_key_value(q, r)
    steps = []
    if len(terms) == 2:
        s, _ = add_pair(*terms)
        steps += s
        a, b = terms
        check = f"Check: take {b} away from the answer. {r} - {par(b)} = {a}, the number you started with."
        assert r - b == a
    else:
        a, b, c = terms
        s1, r1 = add_pair(a, b)
        s2, r2 = add_pair(r1, c)
        steps.append("Work from left to right. First add " + f"{a} + {par(b)}. " + s1[0])
        steps += s1[1:]
        steps.append(f"Now add the last number: {r1} + {par(c)}. " + s2[0])
        steps += s2[1:]
        assert r2 == r
        ac = a + c
        check = f"Check: add in a different order. {a} + {par(c)} = {ac}, then {ac} + {par(b)} = {ac + b}."
        assert ac + b == r
    steps.append(final_line(q, expr, r))
    mist = assign(q, add_mistakes(terms))
    return dict(steps=steps, check=check, mistakes=mist)


# ---------------------------------------------------------------- subtraction
def sub_convert(a, b):
    return f"Subtracting means adding the opposite. The opposite of {b} is {-b}, so {a} - {par(b)} becomes {a} + {par(-b)}."


def sub_mistakes(terms, take_size=False):
    r = terms[0] - sum(terms[1:])
    c = []
    if len(terms) == 2:
        a, b = terms
        if b != 0:
            c.append((a + b, f"{a + b} comes from {a} + {par(b)}: the minus was changed to a plus, but {b} was not changed to its opposite."))
        if b - a != r and b != 0:
            c.append((b - a, f"{b - a} comes from taking {a} away from {b} instead of taking {b} away from {a}. In subtraction the order matters."))
        if r != 0:
            c.append((-r, f"{-r} has the right size but the wrong sign."))
        s = abs(a) + abs(b)
        for v in (s, -s):
            c.append((v, f"{v} comes from adding the sizes {abs(a)} + {abs(b)} without thinking about the signs."))
        c.append((a, f"{a} is just the first number. The subtraction was left out."))
    else:
        a, b, cc = terms
        c.append(((a + b) - cc, f"{(a + b) - cc} comes from the first step: {a} - {par(b)} was turned into {a} + {par(b)}, not {a} + {par(-b)}."))
        c.append((a - b, f"{a - b} is only the first subtraction. The last number, {cc}, was never taken away."))
        s = sum(abs(t) for t in terms)
        c.append((s, f"{s} comes from adding all the sizes and ignoring the signs."))
        if r != 0:
            c.append((-r, f"{-r} has the right size but the wrong sign."))
    return c


def sub_question(q):
    t = q["question"]
    if t.startswith("Which difference"):
        return which_question(q, "difference")
    expr, terms, ops = parse_expr(t)
    assert all(o == "-" for o in ops), (q["id"], ops)
    r = terms[0] - sum(terms[1:])
    size = "take the size" in t
    val = abs(r) if size else r
    check_key_value(q, val)
    steps = []
    if "How far apart" in t:
        steps.append("To find how far apart two numbers are, subtract: bigger number minus smaller number.")
        assert r > 0
    if len(terms) == 2:
        a, b = terms
        steps.append(sub_convert(a, b))
        s, rr = add_pair(a, -b)
        steps += s
        check = f"Check: add back what you took away. {r} + {par(b)} = {a}."
        assert r + b == a
    else:
        a, b, c = terms
        r1 = a - b
        p1 = add_pair(a, -b)[0]
        p2 = add_pair(r1, -c)[0]
        steps.append(sub_convert(a, b) + " " + p1[0])
        steps += p1[1:]
        steps.append(sub_convert(r1, c) + " " + p2[0])
        steps += p2[1:]
        assert r1 - c == r
        check = f"Check: add back what you took away, one number at a time. {r} + {par(c)} = {r1}, then {r1} + {par(b)} = {a}."
        assert r + c == r1 and r1 + b == a
    if size:
        steps.append(f"The question asks for the size of the change, so drop the sign: {abs(r)}.")
        steps.append(f"So {expr} = {r}, and its size is {abs(r)}. That is choice {q['correctAnswer']}: {key_text(q)}.")
    else:
        steps.append(final_line(q, expr, r))
    mist = assign(q, sub_mistakes(terms))
    return dict(steps=steps, check=check, mistakes=mist)


# ---------------------------------------------------------------- multiplication
def mult_pair(a, b):
    r = a * b
    if a == 0 or b == 0:
        return [f"Any number times 0 is 0, so {par(a)} x {par(b)} = 0."], r
    sa = f"Multiply the sizes: {abs(a)} x {abs(b)} = {abs(r)}."
    if (a < 0) == (b < 0):
        why = "both numbers are negative" if a < 0 else "both numbers are positive"
        sg = f"The signs are the same ({why}), so the answer is positive: {r}."
    else:
        sg = f"The signs are different, so the answer is negative: {r}."
    return [sa, sg], r


def mult_mistakes(terms):
    r = 1
    for t in terms:
        r *= t
    c = []
    s = sum(terms)
    ss = sum(abs(t) for t in terms)
    ex = " + ".join(par(t) for t in terms)
    if r != 0:
        c.append((s, f"{s} comes from adding the numbers ({ex}) instead of multiplying."))
        for v in (ss, -ss):
            c.append((v, f"{v} comes from adding the sizes instead of multiplying them."))
    if r != 0:
        negs = sum(1 for t in terms if t < 0)
        if len(terms) == 2:
            why = "The signs are different, so the answer is negative." if r < 0 else "The signs are the same, so the answer is positive."
        else:
            why = (f"There are {negs} negative signs, an {'odd' if negs % 2 else 'even'} number, so the answer is "
                   f"{'negative' if r < 0 else 'positive'}.")
        c.append((-r, f"{-r} has the right size but the wrong sign. {why}"))
    else:
        for t in terms:
            if t != 0:
                c.append((t, f"{t} is just the other number. Anything times 0 is 0."))
    return c


def mult_question(q):
    t = q["question"]
    if t.startswith("Which product"):
        return which_question(q, "product")
    expr, terms, ops = parse_expr(t)
    assert all(o == "x" for o in ops), (q["id"], ops)
    r = 1
    for x in terms:
        r *= x
    check_key_value(q, r)
    steps = []
    if len(terms) == 2:
        s, _ = mult_pair(*terms)
        steps += s
        a, b = terms
        if r == 0:
            check = "Check: any number times 0 is 0, so the answer must be 0."
        else:
            check = f"Check: divide the answer by one of the numbers. {r} / {par(a)} = {b}, the other number."
            assert Fraction(r, a) == b
    else:
        acc = terms[0]
        for i, x in enumerate(terms[1:]):
            s, nr = mult_pair(acc, x)
            lead = "Work from left to right. " if i == 0 else ""
            word = "First" if i == 0 else "Next"
            steps.append(f"{lead}{word}: {par(acc)} x {par(x)}. " + " ".join(s))
            acc = nr
        assert acc == r
        negs = sum(1 for x in terms if x < 0)
        check = (f"Check: count the negative signs. There are {negs}, which is an {'odd' if negs % 2 else 'even'} number, "
                 f"so the answer is {'negative' if negs % 2 else 'positive'}. {r} is {'negative' if r < 0 else 'positive'}.")
        assert (r < 0) == (negs % 2 == 1)
    steps.append(final_line(q, expr, r))
    return dict(steps=steps, check=check, mistakes=assign(q, mult_mistakes(terms)))


# ---------------------------------------------------------------- division
def div_pair(a, b):
    assert b != 0
    r = Fraction(a, b)
    assert r.denominator == 1
    r = int(r)
    if a == 0:
        return ["Zero divided by any number (except 0) is 0."], 0
    sa = f"Divide the sizes: {abs(a)} / {abs(b)} = {abs(r)}."
    if (a < 0) == (b < 0):
        sg = f"The signs are the same, so the answer is positive: {r}."
    else:
        sg = f"The signs are different, so the answer is negative: {r}."
    return [sa, sg], r


def div_mistakes(terms):
    a, b = terms[0], terms[1]
    r1 = Fraction(a, b)
    c = []
    if len(terms) == 2:
        r = int(r1)
        d = abs(abs(a) - abs(b))
        if r != 0:
            for v in (d, -d):
                c.append((v, f"{v} comes from subtracting the sizes ({abs(a)} - {abs(b)}) instead of dividing."))
            s = abs(a) + abs(b)
            for v in (s, -s):
                c.append((v, f"{v} comes from adding the sizes ({abs(a)} + {abs(b)}) instead of dividing."))
        if r != 0:
            c.append((-r, f"{-r} has the right size but the wrong sign. " +
                      ("The signs are the same, so the answer is positive." if r > 0 else "The signs are different, so the answer is negative.")))
        else:
            c.append((b, f"{b} is the number you divided by, not the answer. Zero divided by any number is 0."))
    else:
        cc = terms[2]
        r1 = int(r1)
        r = int(Fraction(r1, cc))
        c.append((r1 * cc, f"{r1 * cc} comes from multiplying {r1} by {cc} in the last step instead of dividing."))
        c.append((r1, f"{r1} is only the result of the first division. The second division, by {cc}, was never done."))
        if r != 0:
            c.append((-r, f"{-r} has the right size but the wrong sign."))
    return c


def div_question(q):
    t = q["question"]
    if t.startswith("Which quotient"):
        return which_question(q, "quotient")
    expr, terms, ops = parse_expr(t)
    assert all(o == "/" for o in ops), (q["id"], ops)
    r = ev(terms, ops)
    assert r.denominator == 1
    r = int(r)
    check_key_value(q, r)
    steps = []
    if len(terms) == 2:
        a, b = terms
        s, _ = div_pair(a, b)
        steps += s
        if r == 0:
            check = f"Check: multiply back. 0 x {par(b)} = 0, which is the number we started with."
        else:
            check = f"Check: multiply the answer by the number you divided by. {r} x {par(b)} = {a}."
            assert r * b == a
    else:
        a, b, c = terms
        s1, r1 = div_pair(a, b)
        s2, r2 = div_pair(r1, c)
        steps.append(f"Work from left to right. First divide {a} / {par(b)}. " + " ".join(s1))
        steps.append(f"Now divide that answer by the last number: {r1} / {par(c)}. " + " ".join(s2))
        assert r2 == r
        check = f"Check: multiply back, last number first. {r} x {par(c)} = {r1}, then {r1} x {par(b)} = {a}."
        assert r * c == r1 and r1 * b == a
    steps.append(final_line(q, expr, r))
    return dict(steps=steps, check=check, mistakes=assign(q, div_mistakes(terms)))
