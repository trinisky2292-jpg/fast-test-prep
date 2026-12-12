"""Lessons 5-1, 5-2, 5-3: writing, scaling and comparing ratios."""
import re
from fractions import Fraction
from math import gcd

from steps_t5_compare import compare_items
from steps_t5_common import (F, fmt, lcm, cap, strip_end, c_num, c_ratio, c_text,
                             build_mistakes, answer_line, terminating, money)


def R(a, b):
    return f"{a}:{b}"


# =====================================================================
# 5-1
# =====================================================================
def parse_two(t):
    m = re.search(r"(?:has|have) (\d+) ([a-z ]+?) and (\d+) ([a-z ]+?)[.?]", t)
    if m:
        return int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
    m = re.search(r"(\d+) cups of (\w+) for every (\d+) cups of (\w+)", t)
    if m:
        return int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
    return None


def match_name(p, na, nb):
    p = p.strip()
    if p.startswith("the total"):
        return "T"
    for key, nm in (("a", na), ("b", nb)):
        if p == nm:
            return key
    for key, nm in (("a", na), ("b", nb)):
        if nm in p or p in nm:
            return key
    raise ValueError(p)


def l51(n, q):
    t = q["question"]
    ch = q["choices"]
    # ---------- another way to write a ratio ----------
    if n in (3, 23, 24, 25, 26):
        a, b = map(int, re.search(r"ratio (\d+):(\d+)", t).groups())

        def canon(x):
            x = x.strip().replace("−", "-")
            m = re.match(r"^(\d+)/(\d+)$", x)
            if m:
                return ("f", int(m.group(1)), int(m.group(2)))
            m = re.match(r"^(\d+) to (\d+)$", x)
            if m:
                return ("to", int(m.group(1)), int(m.group(2)))
            m = re.match(r"^(\d+) ([+-]) (\d+)$", x)
            if m:
                return ("op", int(m.group(1)), m.group(2), int(m.group(3)))
            return None
        steps = [f"A ratio can be written with a colon, with the word to, or as a fraction.",
                 f"In the fraction form the first number goes on top and the second number goes on the bottom.",
                 f"In {R(a, b)} the first number is {a} and the second number is {b}.",
                 f"So {R(a, b)} can also be written as {a}/{b}."]
        check = f"Check: the top of {a}/{b} is {a}, the first number of {R(a, b)}."
        cands = [(("to", b, a), f"{b} to {a} has the numbers in the reverse order. {R(a, b)} reads {a} to {b}."),
                 (("f", b, a), f"{b}/{a} has the numbers in the reverse order. The first number, {a}, goes on top."),
                 (("op", a, "+", b), f"{a} + {b} adds the two numbers. A ratio compares them, it does not add them."),
                 (("op", a, "-", b), f"{a} - {b} subtracts the two numbers. A ratio compares them, it does not subtract them.")]
        return steps, check, build_mistakes(q, canon, ("f", a, b), cands)

    # ---------- which statement is true ----------
    if n in (8, 27, 28):
        m = re.search(r"ratio of (\w+) to (\w+)[^\d]*?(\d+) to (\d+)", t)
        X, Y, x, y = m.group(1), m.group(2), int(m.group(3)), int(m.group(4))
        assert x != y
        big, small_, bn, sn = (X, Y, x, y) if x > y else (Y, X, y, x)

        def canon(s):
            s = c_text(s)
            m2 = re.match(r"there are more (\w+)(?: than (\w+))?$", s)
            if m2:
                return ("more", m2.group(1))
            if "equal" in s:
                return ("equal",)
            m2 = re.match(r"there are (\d+) (\w+)$", s)
            if m2:
                return ("count", int(m2.group(1)))
            return None
        steps = [f"The ratio {x} to {y} means {x} for {X} and {y} for {Y}.",
                 f"Compare the two numbers: {bn} is more than {sn}.",
                 f"The bigger number, {bn}, goes with {big}.",
                 answer_line(q, "So the true statement is:")]
        check = f"Check: {bn} is more than {sn}, so {big} are the bigger group and {small_} are the smaller group."
        cands = [(("more", small_), f"The smaller number, {sn}, goes with {small_}, so there are not more {small_}."),
                 (("count", x + y), f"{x + y} is {x} + {y}. A ratio compares amounts, it does not tell the real number of {X}.")]
        return steps, check, build_mistakes(q, canon, ("more", big), cands)

    # ---------- what does the ratio represent ----------
    if n in (10, 29, 30):
        a, na, b, nb = parse_two(t)
        m = re.search(r"ratio (\d+):(\d+)", t)
        x, y = int(m.group(1)), int(m.group(2))
        T = a + b
        assert (x, y) == (a, T)
        steps = [f"Find the total: {a} + {b} = {T}.",
                 f"The second number in {R(x, y)} is {y}, the total.",
                 f"The first number, {a}, is the number of {na}.",
                 f"So the answer is: {strip_end(ch[q['correctAnswer']])}."]
        check = f"Check: {a} + {b} = {T}, so the {T} in {R(x, y)} is the total."
        names = {"a": (na, a), "b": (nb, b), "T": ("the total", T)}
        mist = {}
        for L, txt in ch.items():
            if L == q["correctAnswer"]:
                p, qq = c_text(txt).split(" to ")
                assert match_name(p, na, nb) == "a" and match_name(qq, na, nb) == "T", (q["id"], txt)
                continue
            p, qq = c_text(txt).split(" to ")
            kp, kq = match_name(p, na, nb), match_name(qq, na, nb)
            vp, vq = names[kp][1], names[kq][1]
            mist[L] = f"{strip_end(txt)} would be {R(vp, vq)}, not {R(x, y)}."
        return steps, check, mist

    # ---------- conceptual ----------
    if n == 31:
        steps = ["6:9 means 6 wins to 9 losses, so wins come first.",
                 "9:6 means 9 losses to 6 wins, so losses come first.",
                 "The same two numbers name different things in a different order.",
                 f"So the answer is: {strip_end(ch['A'])}."]
        check = "Check: read each ratio out loud with the words wins and losses, and the order of the words changes."
        mist = {"B": "6:9 and 9:6 are not the same: 6:9 puts wins first and 9:6 puts losses first.",
                "C": "6 + 9 = 15 is the total, but 6:9 compares wins to losses. It does not name the total.",
                "D": "A ratio can be written in either order, but the order must match the question. 9:6 is losses to wins."}
        assert q["correctAnswer"] == "A"
        return steps, check, mist

    # ---------- fraction to colon ----------
    if n in (36, 37):
        a, b = map(int, re.search(r"written (\d+)/(\d+)", t).groups())
        steps = [f"In a fraction ratio the top number is the first number and the bottom number is the second.",
                 f"In {a}/{b} the top is {a} and the bottom is {b}.",
                 f"Write the top number, a colon, then the bottom number: {R(a, b)}.",
                 f"So {a}/{b} is {R(a, b)} as a colon ratio."]
        check = f"Check: the first number of {R(a, b)} is {a}, the number on top of {a}/{b}."
        cands = [((b, a), f"{R(b, a)} puts the bottom number first. The top number, {a}, comes first."),
                 ((a, a + b), f"{a + b} is {a} + {b}. The fraction already shows both numbers, so there is nothing to add."),
                 ((a + b, b), f"{a + b} is {a} + {b}. The fraction already shows both numbers, so there is nothing to add.")]
        return steps, check, build_mistakes(q, c_ratio, (a, b), cands)

    # ---------- ratio rewritten in the other order ----------
    if n == 32:
        m = re.search(r"ratio of (\w+) to (\w+) is (\d+):(\d+)", t)
        X, Y, a, b = m.group(1), m.group(2), int(m.group(3)), int(m.group(4))
        steps = [f"The ratio {R(a, b)} is {X} to {Y}, so {X} is {a} and {Y} is {b}.",
                 f"Written as {Y} to {X}, the {Y} number goes first.",
                 f"Put {b} first and {a} second: {R(b, a)}.",
                 f"So the ratio of {Y} to {X} is {R(b, a)}."]
        check = f"Check: the reverse of {R(b, a)} is {R(a, b)}, the ratio we started with."
        cands = [((a, b), f"{R(a, b)} is still {X} to {Y}. The order was not switched."),
                 ((b, a + b), f"{a + b} is {a} + {b}, the total. The question does not ask about the total."),
                 ((a + b, b), f"{a + b} is {a} + {b}, the total. The question does not ask about the total.")]
        return steps, check, build_mistakes(q, c_ratio, (b, a), cands)

    # ---------- name order / part to total / total to part ----------
    p = parse_two(t)
    a, na, b, nb = p
    T = a + b
    m = re.search(r"ratio of (.+?) to (.+?)\?", t)
    if m:
        X, Y = m.group(1), m.group(2)
    else:
        m = re.search(r"compares the total to the (.+?)\?", t)
        X, Y = "the total", m.group(1)
    kx, ky = match_name(X, na, nb), match_name(Y, na, nb)
    val = {"a": a, "b": b, "T": T}
    nm = {"a": na, "b": nb, "T": "the total"}
    # display names as the question words them
    if kx != "T":
        nm[kx] = X
    if ky != "T":
        nm[ky] = Y
    x, y = val[kx], val[ky]
    steps = []
    if "T" in (kx, ky):
        steps.append(f"Find the total first: {a} + {b} = {T}.")
    steps.append(f"The ratio of {nm[kx]} to {nm[ky]} puts {nm[kx]} first and {nm[ky]} second.")
    steps.append(f"{cap(nm[kx])}: {x}. {cap(nm[ky])}: {y}.")
    steps.append(f"Write the numbers in that order: {R(x, y)}.")
    steps.append(f"So the ratio is {R(x, y)}.")
    if "T" in (kx, ky):
        check = f"Check: {a} + {b} = {T}, so the total is right, and {R(x, y)} keeps the order the question asks for."
    else:
        check = f"Check: {R(x, y)} reads {x} {nm[kx]} to {y} {nm[ky]}, the same order as the question."
    cands = []
    for k1 in "abT":
        for k2 in "abT":
            if k1 == k2 or (k1, k2) == (kx, ky):
                continue
            if (k1, k2) == (ky, kx):
                s = f"{R(val[k1], val[k2])} has the order switched. It is {nm[k1]} to {nm[k2]}, but the question asks for {nm[kx]} to {nm[ky]}."
            else:
                s = f"{R(val[k1], val[k2])} is the ratio of {nm[k1]} to {nm[k2]}. The question asks for {nm[kx]} to {nm[ky]}."
            cands.append(((val[k1], val[k2]), s))
    # a repeated number would make two different sentences share one key; build_mistakes drops those
    return steps, check, build_mistakes(q, c_ratio, (x, y), cands)


# =====================================================================
# 5-2 helpers
# =====================================================================
def classify_equiv(a, b, c, d):
    """Describe how c:d was (wrongly) made from a:b. Returns a sentence or None."""
    if c * b == d * a:
        return None
    if c * a == d * b and a != b:
        return f"{R(c, d)} has the numbers in the reverse order. Keep the first number first."
    if d == b and c != a:
        if c % a == 0:
            return f"{R(c, d)} multiplies only the first number, {a} x {c // a} = {c}. Both numbers must be multiplied by {c // a}."
        if a % c == 0:
            return f"{R(c, d)} divides only the first number, {a} / {a // c} = {c}. Both numbers must be divided by {a // c}."
    if c == a and d != b:
        if d % b == 0:
            return f"{R(c, d)} multiplies only the second number, {b} x {d // b} = {d}. Both numbers must be multiplied by {d // b}."
        if b % d == 0:
            return f"{R(c, d)} divides only the second number, {b} / {b // d} = {d}. Both numbers must be divided by {b // d}."
    if c - a == d - b and c != a:
        return f"{R(c, d)} adds {c - a} to both numbers. Equivalent ratios come from multiplying or dividing, not adding."
    if a - c == b - d and c != a and c > 0 and d > 0:
        return f"{R(c, d)} subtracts {a - c} from both numbers. Equivalent ratios come from multiplying or dividing, not subtracting."
    if c % a == 0 and d % b == 0 and c // a != d // b:
        return f"{R(c, d)} multiplies the first number by {c // a} but the second by {d // b}. Both must be multiplied by the same number."
    # reversed equivalent ratio (e.g. 15:10 when 10:15 is right)
    if c * a == d * b:
        return f"{R(c, d)} has the numbers in the reverse order. Keep the first number first."
    return None


def equiv_find(q, a, b, extra_cands=()):
    ch = q["choices"]
    right = [L for L, tx in ch.items() if (lambda r: r[0] * b == r[1] * a)(c_ratio(tx))]
    assert right == [q["correctAnswer"]], (q["id"], right)
    c, d = c_ratio(ch[q["correctAnswer"]])
    if c >= a:
        assert c % a == 0 and d % b == 0 and c // a == d // b
        k = c // a
        steps = [f"Find what the first number was multiplied by: {c} / {a} = {k}.",
                 f"Multiply the second number by {k} too: {b} x {k} = {d}.",
                 f"Both numbers were multiplied by {k}, so {R(a, b)} and {R(c, d)} are equivalent.",
                 f"So the equivalent ratio is {R(c, d)}."]
        check = f"Check: divide both numbers of {R(c, d)} by {k}. {c} / {k} = {a} and {d} / {k} = {b}, which is {R(a, b)} again."
    else:
        assert a % c == 0 and b % d == 0 and a // c == b // d
        k = a // c
        steps = [f"Find what the first number was divided by: {a} / {c} = {k}.",
                 f"Divide the second number by {k} too: {b} / {k} = {d}.",
                 f"Both numbers were divided by {k}, so {R(a, b)} and {R(c, d)} are equivalent.",
                 f"So the equivalent ratio is {R(c, d)}."]
        check = f"Check: multiply both numbers of {R(c, d)} by {k}. {c} x {k} = {a} and {d} x {k} = {b}, which is {R(a, b)} again."
    cands = []
    for L, tx in ch.items():
        r = c_ratio(tx)
        s = classify_equiv(a, b, r[0], r[1])
        if s:
            cands.append((r, s))
    return steps, check, build_mistakes(q, c_ratio, (c, d), cands)


def simplest(q, a, b):
    g = gcd(a, b)
    s1, s2 = a // g, b // g
    steps = [f"Find the biggest number that divides both {a} and {b}. That number is {g}.",
             f"Divide both numbers by {g}: {a} / {g} = {s1} and {b} / {g} = {s2}.",
             f"Only 1 divides both {s1} and {s2}, so {R(s1, s2)} is in simplest form.",
             f"So {R(a, b)} in simplest form is {R(s1, s2)}."]
    check = f"Check: multiply {R(s1, s2)} back by {g}. {s1} x {g} = {a} and {s2} x {g} = {b}."
    cands = []
    for L, tx in q["choices"].items():
        r = c_ratio(tx)
        if r is None or r == (s1, s2):
            continue
        c, d = r
        if (c, d) == (a, b):
            cands.append((r, f"{R(a, b)} is the ratio we started with. Both numbers can still be divided by {g}."))
        elif c * b == d * a and gcd(c, d) > 1:
            cands.append((r, f"{R(c, d)} is equivalent, but both numbers can still be divided by {gcd(c, d)}. Keep dividing until only 1 fits."))
        elif c * a == d * b:
            cands.append((r, f"{R(c, d)} has the numbers in the reverse order. {R(a, b)} simplifies to {R(s1, s2)}."))
    return steps, check, build_mistakes(q, c_ratio, (s1, s2), cands)


def blank_fill(q, a, b, c, d, names=None):
    """a:b = c:d with exactly one of c, d missing (None)."""
    if d is None:
        # first numbers are known pair (a, c); find second
        src, new, other = a, c, b
        ans = F(Fraction(b) * Fraction(c, a))
        kn = "first"
        known_pair = (a, c)
        side = "second"
    else:
        src, new, other = b, d, a
        ans = Fraction(a) * Fraction(d, b)
        kn = "second"
        known_pair = (b, d)
        side = "first"
    assert ans.denominator == 1 or terminating(ans)
    ansv = ans
    sa = f"{a}:{b}"
    sc = f"{c if c is not None else '?'}:{d if d is not None else '?'}"
    steps = [f"Match the {kn} numbers of the two ratios: {src} in {sa} and {new} in {sc}."]
    if new % src == 0:
        k = new // src
        steps.append(f"{src} x {k} = {new}, so the {kn} number was multiplied by {k}.")
        steps.append(f"Do the same to the {side} number: {other} x {k} = {fmt(ansv)}.")
        op = "x"
        kk = Fraction(k)
    elif src % new == 0:
        k = src // new
        steps.append(f"{src} / {k} = {new}, so the {kn} number was divided by {k}.")
        steps.append(f"Do the same to the {side} number: {other} / {k} = {fmt(ansv)}.")
        op = "/"
        kk = Fraction(k)
    else:
        f_ = Fraction(new, src)
        steps.append(f"{new} / {src} = {fmt(f_)}, so the {kn} number was multiplied by {fmt(f_)}.")
        steps.append(f"Do the same to the {side} number: {other} x {fmt(f_)} = {fmt(ansv)}.")
        op = "x"
        kk = f_
    steps.append(f"So the missing number is {fmt(ansv)}.")
    full_c = c if c is not None else ansv
    full_d = d if d is not None else ansv
    check = f"Check: cross-multiply. {a} x {fmt(full_d)} = {fmt(a * full_d)} and {b} x {fmt(full_c)} = {fmt(b * full_c)}, which match."
    cands = []
    given = c if c is not None else d
    cands.append((Fraction(given), f"{given} is the number already written in the second ratio. The blank is a different number."))
    diff = new - src
    if diff > 0:
        wrong = other + diff
        cands.append((Fraction(wrong), f"{fmt(wrong)} comes from adding the same amount to both numbers: {src} + {diff} = {new}, so {other} + {diff} = {fmt(wrong)}. Equivalent ratios need multiplying or dividing, not adding."))
    if op == "x" and kk.denominator == 1:
        wrong = Fraction(other) / kk
        cands.append((wrong, f"{fmt(wrong)} divides {other} by {fmt(kk)}, but the {kn} number was multiplied by {fmt(kk)}. Multiply {other} instead."))
    if op == "/":
        wrong = Fraction(other) * kk
        cands.append((wrong, f"{fmt(wrong)} multiplies {other} by {fmt(kk)}, but the {kn} number was divided by {fmt(kk)}. Divide {other} instead."))
    return steps, check, build_mistakes(q, c_num, Fraction(ansv), cands)


def not_equiv(q, base, rows, title_first=True):
    """rows: list of (label_text, (c,d)). base (a,b). exactly one row not equivalent."""
    a, b = base
    bad = [lt for lt, (c, d) in rows if c * b != d * a]
    assert len(bad) == 1, (q["id"], bad)
    steps = [f"Equivalent ratios come from multiplying both numbers by the same number. Compare each ratio with {R(a, b)}."]
    mist_text = {}
    for lt, (c, d) in rows:
        if c * b == d * a:
            if c >= a:
                k = c // a
                steps.append(f"{R(c, d)}: {a} x {k} = {c} and {b} x {k} = {d}. This one is equivalent.")
                mist_text[lt] = f"{R(c, d)} is equivalent to {R(a, b)}: both numbers are multiplied by {k}. It is not the odd one out."
            else:
                k = a // c
                steps.append(f"{R(c, d)}: {c} x {k} = {a} and {d} x {k} = {b}. This one is equivalent.")
                mist_text[lt] = f"{R(c, d)} is equivalent to {R(a, b)}: both numbers are multiplied by {k}. It is not the odd one out."
        else:
            k = c // a if c % a == 0 else None
            if k:
                steps.append(f"{R(c, d)}: {a} x {k} = {c} but {b} x {k} = {b * k}, not {d}. This one is NOT equivalent.")
            else:
                k = max(1, round(c / a))
                steps.append(f"{R(c, d)}: {a} x {k} = {a * k} but {c} is not that, so the numbers do not scale together. This one is NOT equivalent.")
    return steps, bad[0], mist_text


# =====================================================================
# 5-2
# =====================================================================
def l52(n, q):
    t = q["question"]
    ch = q["choices"]
    if n in (1, 6, 11, 12, 13, 14, 15, 16, 37, 38, 39, 40):
        a, b = map(int, re.search(r"equivalent to (\d+):(\d+)", t).groups())
        return equiv_find(q, a, b)
    if n in (2, 7, 17, 18, 19, 20, 21, 22):
        a, b = map(int, re.search(r"ratio (\d+):(\d+) in", t).groups())
        return simplest(q, a, b)
    if n in (3, 5, 9, 23, 24, 25, 26, 27, 28, 29):
        m = re.search(r"(\d+):(\d+) = (\?|\d+):(\?|\d+)", t)
        a, b = int(m.group(1)), int(m.group(2))
        c = None if m.group(3) == "?" else int(m.group(3))
        d = None if m.group(4) == "?" else int(m.group(4))
        return blank_fill(q, a, b, c, d)
    if n in (4, 30, 31):
        a, b = map(int, re.search(r"equivalent to (\d+):(\d+)", t).groups())
        rows = [(L, c_ratio(tx)) for L, tx in ch.items()]
        steps, odd, mt = not_equiv(q, (a, b), rows)
        assert odd == q["correctAnswer"]
        steps.append(f"So the ratio that is NOT equivalent is {strip_end(ch[odd])}.")
        oc, od = c_ratio(ch[odd])
        check = f"Check: cross-multiply {R(a, b)} and {R(oc, od)}. {a} x {od} = {a * od} and {b} x {oc} = {b * oc}, which are not equal."
        return steps, check, {L: s for L, s in mt.items()}
    if n == 8:
        m = re.search(r"shows (\d+):(\d+), (\d+):(\d+), and (\d+):\?", t)
        a, b, a2, b2, c = map(int, m.groups())
        return blank_fill(q, a, b, c, None)
    if n in (32, 33):
        m = re.search(r"starts at (\d+):(\d+).*first number is (\d+)", t)
        a, b, c = map(int, m.groups())
        return blank_fill(q, a, b, c, None)
    if n in (10, 34, 35):
        m = re.search(r"uses (\d+) eggs for every (\d+) cups of flour. To use (\d+) cups", t)
        a, b, K = map(int, m.groups())
        ans = Fraction(a * K, b)
        assert ans.denominator == 1
        k = K // b
        steps = [f"The recipe uses {a} eggs for every {b} cups of flour, so the ratio of eggs to flour is {R(a, b)}.",
                 f"Find how many times as much flour: {K} / {b} = {k}.",
                 f"Use {k} times as many eggs: {a} x {k} = {int(ans)}.",
                 f"So {int(ans)} eggs are needed."]
        check = f"Check: {int(ans)} eggs for {K} cups should be the ratio {R(a, b)} scaled by {k}. {int(ans)} / {k} = {a} and {K} / {k} = {b}."
        cands = [(Fraction(K), f"{K} is the number of cups of flour, not the number of eggs."),
                 (Fraction(a + (K - b)), f"{a + K - b} comes from adding the same amount to both numbers: {b} + {K - b} = {K}, so {a} + {K - b} = {a + K - b}. Scale a ratio by multiplying, not adding."),
                 (Fraction(K, a), f"{fmt(Fraction(K, a))} is {K} / {a}. That divides the cups by the eggs. Divide {K} by {b} to see how many batches there are."),
                 (Fraction(K * b, a), f"{fmt(Fraction(K * b, a))} comes from using the ratio upside down: {K} x {b} / {a}. Eggs come first in the ratio, so scale the {a}."),
                 (Fraction(K - b), f"{K - b} is {K} - {b}. Subtracting does not scale a ratio. Multiply both parts by the same number.")]
        return steps, check, build_mistakes(q, c_num, ans, cands)
    if n == 36:
        steps = ["An equivalent ratio names the same comparison, so both parts must change in the same way.",
                 "Multiplying both parts by the same number keeps the comparison. Dividing both parts by the same number does too.",
                 "Adding to both parts, subtracting from both parts, or changing only one part changes the comparison.",
                 "So you must multiply or divide BOTH parts by the same number."]
        check = "Check with 1:2. Multiply both by 3 to get 3:6, which still has the second number twice the first. Adding 1 to both gives 2:3, which does not."
        mist = {"A": "Adding the same number to both parts changes the comparison. For example 1:2 becomes 2:3, which is not equivalent.",
                "B": "Multiplying only the first part changes the comparison. For example 1:2 becomes 2:2, which is not equivalent to 1:2.",
                "C": "Subtracting the same number from both parts changes the comparison. For example 3:4 becomes 2:3, which is not equivalent."}
        assert q["correctAnswer"] == "D"
        return steps, check, mist
    raise KeyError(n)


# =====================================================================
# 5-3
# =====================================================================
def simp(a, b):
    g = gcd(a, b)
    return a // g, b // g


def l53(n, q):
    t = q["question"]
    ch = q["choices"]
    if n in (1, 11, 12, 13, 14, 33, 34, 35):
        (a, b), (c, d) = [tuple(map(int, x)) for x in re.findall(r"(\d+):(\d+)", t)]
        s1, s2 = simp(a, b), simp(c, d)
        eq = s1 == s2

        def one(x, y, s):
            g = gcd(x, y)
            if g == 1:
                return f"{R(x, y)} is already in simplest form."
            return f"Simplify {R(x, y)}: divide both numbers by {g}. {x} / {g} = {s[0]} and {y} / {g} = {s[1]}, so it is {R(*s)}."
        steps = [one(a, b, s1), one(c, d, s2)]
        if eq:
            steps.append(f"Both are {R(*s1)}, so the ratios are the same.")
            steps.append(f"So {R(a, b)} and {R(c, d)} are equivalent. The answer is: {strip_end(ch[q['correctAnswer']])}.")
            check = f"Check: cross-multiply. {a} x {d} = {a * d} and {b} x {c} = {b * c}, which are equal."
        else:
            steps.append(f"{R(*s1)} and {R(*s2)} are different.")
            steps.append(f"So {R(a, b)} and {R(c, d)} are not equivalent. The answer is: {strip_end(ch[q['correctAnswer']])}.")
            check = f"Check: cross-multiply. {a} x {d} = {a * d} and {b} x {c} = {b * c}, which are not equal."

        def canon(x):
            x = strip_end(x)
            m = re.match(r"^Yes, both equal (\d+):(\d+)$", x)
            if m:
                return ("yes", int(m.group(1)), int(m.group(2)))
            if x.startswith("No, they are different"):
                return ("no",)
            return None
        ans = ("yes",) + s1 if eq else ("no",)
        cands = []
        if eq:
            cands.append((("no",), f"They simplify to the same ratio, {R(*s1)}, so they are equivalent."))
            for (x, y), s in (((a, b), s1), ((c, d), s2)):
                g = gcd(x, y)
                if g > 1:
                    cands.append((("yes", x // g, y), f"{R(x, y)} divided by {g} on the first number only gives {R(x // g, y)}. Both numbers must be divided: {R(x, y)} = {R(*s)}."))
                    cands.append((("yes", x, y // g), f"{R(x, y)} divided by {g} on the second number only gives {R(x, y // g)}. Both numbers must be divided: {R(x, y)} = {R(*s)}."))
        else:
            for (x, y), s, (ox, oy), os_ in (((a, b), s1, (c, d), s2), ((c, d), s2, (a, b), s1)):
                first = f"{R(x, y)} stays {R(*s)}" if (x, y) == s else f"{R(x, y)} simplifies to {R(*s)}"
                cands.append((("yes",) + s, f"{first}, but {R(ox, oy)} simplifies to {R(*os_)}, so the two ratios are different."))
        return steps, check, build_mistakes(q, canon, ans, cands)

    if n in (7, 27, 28):
        a, b = map(int, re.search(r"equivalent to (\d+):(\d+)", t).groups())
        return equiv_find(q, a, b)

    if n in (10, 23, 24):
        rs = [tuple(map(int, x)) for x in re.findall(r"(\d+):(\d+)", t)]
        base = rs[0]
        rows = [(L, c_ratio(tx)) for L, tx in ch.items() if c_ratio(tx)]
        steps = [f"Equivalent ratios come from multiplying both numbers by the same number. Compare the entries with {R(*base)}."]
        mist = {}
        odd = None
        for r in rs[1:]:
            c, d = r
            a, b = base
            if c * b == d * a:
                k = c // a
                steps.append(f"{R(c, d)}: {a} x {k} = {c} and {b} x {k} = {d}. This one matches.")
            else:
                k = c // a
                steps.append(f"{R(c, d)}: {a} x {k} = {c} but {b} x {k} = {b * k}, not {d}. This one does not match.")
                odd = r
        assert odd is not None
        steps.append(f"So the entry that is NOT equivalent is {R(*odd)}.")
        check = f"Check: cross-multiply {R(*base)} and {R(*odd)}. {base[0]} x {odd[1]} = {base[0] * odd[1]} and {base[1]} x {odd[0]} = {base[1] * odd[0]}, which are not equal."
        for L, tx in ch.items():
            r = c_ratio(tx)
            if r and r != odd:
                if r == base:
                    other = [x for x in rs[1:] if x[0] * base[1] == x[1] * base[0]][0]
                    k = other[0] // base[0]
                    mist[L] = f"{R(*r)} matches {R(*other)} (both numbers x {k}), so it is not the odd one out."
                else:
                    k = r[0] // base[0]
                    mist[L] = f"{R(*r)} matches {R(*base)} (both numbers x {k}), so it is not the odd one out."
            elif r is None and tx.startswith("All are equal"):
                mist[L] = f"{R(*odd)} does not match: {base[0]} x {odd[0] // base[0]} = {odd[0]} but {base[1]} x {odd[0] // base[0]} = {base[1] * (odd[0] // base[0])}, not {odd[1]}."
        assert ch[q["correctAnswer"]] == R(*odd)
        return steps, check, mist

    if n in (2, 4, 9, 15, 16, 17, 18, 29, 32, 36, 37, 38):
        rs = [tuple(map(int, x)) for x in re.findall(r"(\d+):(\d+)", t)]
        small = "smallest" in t
        return compare_fracs(q, rs, small)

    if n == 31:
        steps = ["Simplify the first ratio: 4:6, divide both numbers by 2, is 2:3.",
                 "Simplify the second ratio: 6:9, divide both numbers by 3, is 2:3.",
                 "Both are 2:3, so the sugar-to-butter ratios are equal.",
                 "So both equal 2:3."]
        check = "Check: cross-multiply. 4 x 9 = 36 and 6 x 6 = 36, which are equal."
        mist = {"B": "4:6 is 2:3 and 6:9 is also 2:3, so recipe A does not have more sugar for its butter.",
                "C": "6:9 is 2:3 and 4:6 is also 2:3, so recipe B does not have more sugar for its butter."}
        assert q["correctAnswer"] == "A"
        return steps, check, mist

    # ---- comparing per-unit amounts with two items ----
    return compare_items(q)


def compare_fracs(q, rs, small):
    """Greater / smallest ratio, read as fractions first/second."""
    ch = q["choices"]
    fr = [Fraction(a, b) for a, b in rs]
    best = min(fr) if small else max(fr)
    assert fr.count(best) == 1
    bi = fr.index(best)
    word = "smaller" if small else "greater"
    fr_txt = [f"{a}/{b}" for a, b in rs]
    steps = ["Write each ratio as a fraction: " + (", ".join(fr_txt[:-1]) + " and " + fr_txt[-1]) + "."]
    bs = [b for _, b in rs]
    L = bs[0]
    for b in bs[1:]:
        L = lcm(L, b)
    if len(set(bs)) == 1:
        steps.append(f"The bottom numbers are the same, so compare the top numbers.")
        tops = [a for a, _ in rs]
    else:
        parts = []
        tops = []
        for a, b in rs:
            m = L // b
            if m == 1:
                parts.append(f"{a}/{b} is already {a}/{L}.")
                tops.append(a)
            else:
                parts.append(f"{a}/{b}: {a} x {m} = {a * m} and {b} x {m} = {L}, so it is {a * m}/{L}.")
                tops.append(a * m)
        steps.append(f"Use the common bottom number {L}. " + " ".join(parts))
    three = len(rs) == 3
    topword = ("smallest" if small else "biggest") if three else ("smaller" if small else "bigger")
    steps.append("Compare the top numbers: " + ", ".join(str(x) for x in tops) + f". {tops[bi]} is the {topword}.")
    steps.append(f"So the {word if len(rs) == 2 else ('smallest' if small else 'greatest')} ratio is {R(*rs[bi])}.")
    chk = []
    for j, (c, d) in enumerate(rs):
        if j == bi:
            continue
        a, b = rs[bi]
        rel = "less" if small else "more"
        chk.append(f"{a} x {d} = {a * d} is {rel} than {c} x {b} = {c * b}, so {a}/{b} is {rel} than {c}/{d}")
    check = "Check: cross-multiply. " + ". ".join(chk) + "."
    cands = []
    for j, r in enumerate(rs):
        if j == bi:
            continue
        w = rs[bi]
        if not small and r[0] > w[0]:
            cands.append((r, f"{R(*r)} has the bigger first number, but the first number alone does not decide. Compare the fractions: {r[0]}/{r[1]} is less than {w[0]}/{w[1]}."))
        if small and r[0] < w[0]:
            cands.append((r, f"{R(*r)} has the smaller first number, but the first number alone does not decide. Compare the fractions: {r[0]}/{r[1]} is more than {w[0]}/{w[1]}."))

    def canon(x):
        return c_ratio(strip_end(x))
    return steps, check, build_mistakes(q, canon, rs[bi], cands)


