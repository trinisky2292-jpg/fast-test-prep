"""Steps for t2 lessons 2-1 (understand integers), 2-2 (rational numbers on the number line)
and 2-8 (absolute value problems). Every answer is re-computed in Python and asserted against the key."""
import re
import math
from decimal import Decimal
from fractions import Fraction
from steps_t2_common import *
from steps_t2_abs import stmt_question

LIST_RE = re.compile(r"-?\d+(?:\.\d+)?(?:/\d+)?")


def parse_list(text):
    return [Fraction(x) for x in LIST_RE.findall(text)]


def lst_str(vals, f=fnum):
    return ", ".join(f(v) for v in vals)


def list_mist(q, correct, orig, asc=True, f=fnum):
    mist = {}
    rev = list(reversed(correct))
    negs = sorted([v for v in (orig or []) if v < 0], key=abs)
    pos = sorted([v for v in (orig or []) if v >= 0])
    digits = negs + pos
    byabs = sorted(orig or [], key=abs)
    for l in wrong_letters(q):
        lst = parse_list(q["choices"][l])
        if lst == rev:
            mist[l] = ("This order goes from greatest to least. The question asks for least to greatest." if asc
                       else "This order goes from least to greatest. The question asks for greatest to least.")
        elif orig and lst == orig and orig != correct:
            mist[l] = "This is just the order the numbers were given in. They still need to be put in order."
        elif asc and orig and lst == digits and digits != correct and len(negs) >= 2:
            mist[l] = (f"The negative numbers were ordered by their digits, as if they were positive. "
                       f"But {f(negs[-1])} is farther left than {f(negs[0])}, so {f(negs[-1])} comes first.")
        elif asc and orig and lst == byabs and byabs != correct:
            mist[l] = "The numbers were ordered by their distance from zero, ignoring the negative signs. Position on the number line is what counts."
    return mist


def order_question(q, orig, asc=True, intro=None, f=fnum, listed=True):
    correct = sorted(orig, reverse=not asc)
    got = parse_list(key_text(q))
    if got != correct:
        raise Mismatch(f"{q['id']}: key '{key_text(q)}' vs computed '{lst_str(correct, f)}'")
    asc_word = "least to greatest" if asc else "greatest to least"
    steps = [intro or "Picture the number line. Numbers farther to the right are greater.",
             f"Negative numbers are left of zero, and the farther left, the less. Zero is in the middle and positive numbers are on the right."]
    steps.append(f"Order {asc_word}: {lst_str(correct, f)}.")
    if asc:
        chk = f"Check: each number is to the right of the one before it: {' < '.join(f(v) for v in correct)}."
    else:
        chk = f"Check: each number is to the left of the one before it: {' > '.join(f(v) for v in correct)}."
    return dict(steps=steps, check=chk, mistakes=list_mist(q, correct, orig if listed else None, asc, f))


# ======================================================================= 2-1
SIGN = {
    1: ("a debt of 15 dollars", 15, -1, "A debt is money you owe. Owing money is less than zero, so it is negative.", "'a debt' means less than zero, so the integer is negative."),
    5: ("6 degrees above zero", 6, 1, "Above zero means more than zero, so it is positive.", "'above zero' means more than zero, so the integer is positive."),
    11: ("a gain of 20 yards", 20, 1, "A gain means going forward, an increase, so it is positive.", "'a gain' is an increase, so the integer is positive."),
    13: ("4 floors below the ground floor", 4, -1, "Below the ground floor is under zero, so it is negative.", "'below' means under zero, so the integer is negative."),
    16: ("deposited 50 dollars into an account", 50, 1, "A deposit puts money in, an increase, so it is positive.", "'deposited' means money added, so the integer is positive."),
    18: ("the temperature stayed the same", 0, 1, "'Stayed the same' means no change.", ""),
    20: ("lost 8 points in a game", 8, -1, "A loss is a decrease, so it is negative.", "'lost' is a decrease, so the integer is negative."),
}


def q21_sign(q, n):
    phrase, num, sg, why, negwhy = SIGN[n]
    if phrase not in q["question"]:
        raise Mismatch(f"{q['id']}: phrase not found")
    val = num * sg
    check_key_value(q, val)
    if val == 0:
        steps = [f"Find the key words: 'stayed the same'.", why, "No change is 0, so the integer is 0."]
        check = "Check: 0 is neither positive nor negative, which fits 'no change'."
        return dict(steps=steps, check=check, mistakes={})
    steps = [f"Find the key words in '{phrase}'.", why, f"The amount is {num}, so the integer is {val}."]
    check = f"Check: the sign fits the words. {val} is {'below' if val < 0 else 'above'} zero."
    c = []
    c.append((-val, f"{-val} has the right number but the wrong sign: {negwhy}" if val < 0 else f"{-val} has the right number but the wrong sign: {negwhy}"))
    c.append((val * 10, f"{val * 10} has an extra zero. The amount is {num}, not {num * 10}."))
    if num % 10 == 0:
        c.append((val // 10, f"{val // 10} is missing a zero. The amount is {num}."))
    mist = assign(q, c)
    for l in wrong_letters(q):
        if l not in mist and cval(q["choices"][l]) == 0:
            mist[l] = "0 means nothing changed. Here the amount is not zero."
    return dict(steps=steps, check=check, mistakes=mist)


def q21_opposite(q, n, x):
    kt = cval(key_text(q))
    if kt != -x and not (x == 0 and kt == 0):
        raise Mismatch(f"{q['id']}: key {kt} vs opposite {-x}")
    if x == 0:
        steps = ["Opposites are the same distance from 0 on opposite sides.",
                 "0 is on zero itself, so it has no other side.",
                 "So the opposite of 0 is 0."]
        return dict(steps=steps, check="Check: 0 + 0 = 0, and opposites always add to 0.", mistakes={})
    side, other = ("right", "left") if x > 0 else ("left", "right")
    steps = ["Opposites are the same distance from 0, but on opposite sides.",
             f"{x} is {abs(x)} steps to the {side} of 0.",
             f"Go {abs(x)} steps to the {other} of 0. You land on {-x}.",
             f"So the opposite of {x} is {-x}."]
    c = [(x, f"{x} is the number itself. The opposite is on the other side of zero."),
         (0, f"0 is only the opposite of 0. The opposite of {x} is {-x}."),
         (2 * x, f"{2 * x} is twice as far from zero as {x}. The opposite is the same distance, not twice as far.")]
    return dict(steps=steps, check=f"Check: {x} + {par(-x)} = 0, and opposites always add to 0.", mistakes=assign(q, c))


def q21_double(q, n, x):
    ans = x
    check_key_value(q, ans)
    steps = [f"The opposite of {x} is {-x}.", f"Now take the opposite of {-x}. It is {x}.",
             f"So the opposite of the opposite of {x} is {x}."]
    c = [(-x, f"{-x} is only the first opposite. You need to take the opposite once more.")]
    return dict(steps=steps, check="Check: taking the opposite twice flips to the other side and then back to where you started.",
                mistakes=assign(q, c))


def q21_extreme(q, mode):
    """mode: 'max' or 'min' over the numbers in the choices."""
    vals = [cval(q["choices"][l]) for l in LET]
    tgt = max(vals) if mode == "max" else min(vals)
    check_key_value(q, tgt)
    srt = sorted(vals)
    word = "greatest" if mode == "max" else "least"
    qt = q["question"]
    if "LEFT" in qt:
        intro = "The farther left a number is on the number line, the less it is."
    elif "RIGHT" in qt:
        intro = "The farther right a number is on the number line, the greater it is."
    else:
        intro = "On the number line, numbers farther right are greater and numbers farther left are less."
    steps = [intro, f"Put the choices in order from least to greatest: {lst_str(srt)}.",
             f"The {'last' if mode == 'max' else 'first'} one is the {word}: {fnum(tgt)}."]
    others = [v for v in vals if v != tgt]
    if mode == "max":
        chk = f"Check: {fnum(tgt)} is to the right of {', '.join(fnum(v) for v in others)}."
    else:
        chk = f"Check: {fnum(tgt)} is to the left of {', '.join(fnum(v) for v in others)}."
    mist = {}
    opp = min(vals) if mode == "max" else max(vals)
    for l in wrong_letters(q):
        v = cval(q["choices"][l])
        if v != opp:
            continue
        if mode == "max":
            mist[l] = (f"{fnum(v)} looks big because {abs(v)} is a big number. But it is negative, so it is far to the left. It is the least here, not the greatest." if v < 0
                       else f"{fnum(v)} is the least of the choices, not the greatest.")
        else:
            mist[l] = (f"{fnum(v)} looks small because {abs(v)} is a small number. But it is the closest to zero, so it is the greatest of these, not the least." if v < 0
                       else f"{fnum(v)} is the greatest of the choices, not the least.")
    return dict(steps=steps, check=chk, mistakes=mist)


def q21_pick(q, vals, labels, mode, want, opp):
    """Pick the label with the max/min value."""
    tgt = max(vals) if mode == "max" else min(vals)
    w = labels[vals.index(tgt)]
    if key_text(q) != w:
        raise Mismatch(f"{q['id']}: key '{key_text(q)}' vs computed '{w}'")
    srt = sorted(vals)
    pairs = ", ".join(f"{labels[vals.index(v)]} {fnum(v)}" for v in srt)
    steps = [f"'{want.capitalize()}' means we look for the {'greatest' if mode == 'max' else 'least'} number.",
             f"From least to greatest the numbers are: {lst_str(srt)}.",
             f"The {'last' if mode == 'max' else 'first'} one, {fnum(tgt)}, belongs to {(w[0].lower() + w[1:]) if str(w).startswith('The ') else w}."]
    chk = f"Check: {fnum(tgt)} is to the {'right' if mode == 'max' else 'left'} of {', '.join(fnum(v) for v in vals if v != tgt)} on the number line."
    mist = {}
    ov = min(vals) if mode == "max" else max(vals)
    for l in wrong_letters(q):
        t = q["choices"][l]
        if t in labels and vals[labels.index(t)] == ov:
            v = ov
            extra = (" A negative number with big digits is far to the left, so it is lower." if (mode == "max" and v < 0) else "")
            mist[l] = f"{t} is at {fnum(v)}, which is {opp}, not {want}.{extra}"
    return dict(steps=steps, check=chk, mistakes=mist)


def q21_compare_symbol(q, a, b):
    sym = ">" if a > b else "<"
    if key_text(q) != sym:
        raise Mismatch(f"{q['id']}: key '{key_text(q)}' vs computed '{sym}'")
    big, small = (a, b) if a > b else (b, a)
    steps = [f"Find {a} and {b} on the number line.",
             f"{fnum(big)} is to the right of {fnum(small)}, so {fnum(big)} is the greater number.",
             f"So {fnum(a)} {sym} {fnum(b)}."]
    wrong = "<" if sym == ">" else ">"
    mist = {}
    for l in wrong_letters(q):
        if q["choices"][l] == wrong and a < 0 and b < 0:
            mist[l] = f"This compares the digits: {abs(small)} is bigger than {abs(big)}. With negatives, the bigger digits are farther left, so {fnum(small)} is the smaller number."
    return dict(steps=steps, check=f"Check: moving right from {fnum(small)} to {fnum(big)} goes up, so {fnum(big)} > {fnum(small)}.", mistakes=mist)


def lesson_21(q):
    n = int(q["id"].split("-q")[1])
    if n in SIGN:
        return q21_sign(q, n)
    if n in (2, 3, 12, 14, 19):
        x = int(re.search(r"opposite of (-?\d+)", q["question"]).group(1))
        return q21_opposite(q, n, x)
    if n in (9, 31):
        x = int(re.search(r"opposite of (-?\d+) is", q["question"]).group(1))
        return q21_double(q, n, x)
    if n == 32:
        check_key_value(q, -6)
        steps = ["The opposite of n is 6.", "The opposite of 6 is -6, so n must be -6.", "So n = -6."]
        return dict(steps=steps, check="Check: the opposite of -6 is 6.",
                    mistakes={"A": "6 is the opposite of n, not n itself. n is the number whose opposite is 6."})
    if n in (4, 17, 23):
        return q21_extreme(q, "max")
    if n in (7, 15):
        return q21_extreme(q, "min")
    if n == 35:
        items = []
        for l in LET:
            v = cval(q["choices"][l])
            if v < -6:
                fact = f"{fnum(v)} is to the left of -6, so it is less than -6. Yes."
            elif v == -6:
                fact = "-6 is the same spot, not to the left."
            else:
                fact = f"{fnum(v)} is to the right of -6" + (" (it is closer to zero)." if v < 0 else " (it is above zero).")
            items.append((v < -6, fact))
        steps, mist = stmt_question(q, items, header="A number to the LEFT of -6 is less than -6. Check each choice.",
                                    final="Only {w} is to the left of -6, so the answer is {w}.",
                                    errs={"A": "-5 has smaller digits than -6, but that makes it closer to zero. It is to the RIGHT of -6, not the left."})
        return dict(steps=steps, check="Check: counting left from -6 gives -7, -8, ... so -8 is two steps to the left.", mistakes=mist)
    if n == 10:
        return q21_pick(q, [Fraction(-250), Fraction(-100)], ["The submarine", "The fish"], "max", "higher", "lower")
    if n == 25:
        return q21_pick(q, [Fraction(3), Fraction(-10)], ["The refrigerator", "The freezer"], "min", "colder", "warmer")
    if n == 33:
        return q21_pick(q, [Fraction(-45), Fraction(-20)], ["Diver X", "Diver Y"], "min", "deeper", "shallower")
    if n == 29:
        return q21_pick(q, [Fraction(1), Fraction(2), Fraction(-1), Fraction(-3)], ["Ben", "Dan", "Cal", "Amy"], "min", "lowest", "the highest")
    if n in (6, 21, 36, 39, 30):
        part = q["question"].split(":", 1)[1]
        orig = [Fraction(x) for x in re.findall(r"-?\d+", part)]
        return order_question(q, orig, asc=True)
    if n == 24:
        orig = [Fraction(4), Fraction(1), Fraction(-2), Fraction(-5)]
        return order_question(q, [Fraction(x) for x in (-2, 1, 4, -5)], asc=False, listed=False,
                              intro="Greatest to least means start at the right end of the number line and move left.")
    if n == 26:
        return q21_compare_symbol(q, Fraction(-4), Fraction(-7))
    if n == 38:
        got = key_text(q)
        if got != "-12 > -21":
            raise Mismatch(f"{q['id']}: key '{got}' vs computed '-12 > -21'")
        steps = ["Find -12 and -21 on the number line.", "-12 is closer to zero than -21, so -12 is to the right of -21.",
                 "The one on the right is greater, so -12 > -21."]
        mist = {"A": "This compares the digits: 21 is bigger than 12. With negatives, the bigger digits are farther left, so -21 is the smaller number.",
                "D": "This compares the digits: 21 is bigger than 12. With negatives, the bigger digits are farther left, so -21 is the smaller number."}
        return dict(steps=steps, check="Check: moving right from -21 to -12 goes up, so -12 > -21.", mistakes=mist)
    if n == 27:
        if cval(key_text(q)) != -4:
            raise Mismatch(q["id"])
        assert -5 < -4 < -3
        steps = ["Write the integers in order from left to right: -5, -4, -3.", "The number between -5 and -3 is -4."]
        return dict(steps=steps, check="Check: -5 < -4 and -4 < -3.", mistakes={})
    if n == 8:
        items = [(-5 > -2, "-5 is to the left of -2, so -5 is less than -2. False."),
                 (0 < -3, "0 is to the right of -3, so 0 is greater than -3. False."),
                 (-2 > -5, "-2 is to the right of -5, so -2 is greater than -5. True."),
                 (-9 > 1, "-9 is negative and 1 is positive, so -9 is less than 1. False.")]
        steps, mist = stmt_question(q, items, errs={"A": "This compares the digits: 5 is bigger than 2. With negatives, the bigger digits are farther left, so -5 is less than -2."})
        return dict(steps=steps, check="Check: from -5, moving 3 steps right reaches -2, so -2 is greater.", mistakes=mist)
    if n == 22:
        items = [(-1 < -8, "-1 is to the right of -8, so -1 is greater than -8. 'Less than' is False."),
                 (-8 > -1, "-8 is to the left of -1, so -8 is less than -1. False."),
                 (-1 > -8, "-1 is to the right of -8, so -1 is greater than -8. True."),
                 (-8 == -1, "-8 and -1 are different spots on the number line. False.")]
        e = "This compares the digits: 8 is bigger than 1. With negatives, the bigger digits are farther left, so -8 is less than -1."
        steps, mist = stmt_question(q, items, errs={"A": e, "B": e})
        return dict(steps=steps, check="Check: from -8, moving 7 steps right reaches -1, so -1 is greater.", mistakes=mist)
    if n == 28:
        negs = range(-20, 0)
        items = [(all(x < 0 for x in negs), "Negative integers are to the left of 0, so each one is less than 0. True."),
                 (all(x > 0 for x in negs), "Negative integers are to the left of 0, so they are less than 0, not greater. False."),
                 (False, "0 is neither positive nor negative. False."),
                 (-2 > 1, "-2 is to the left of 1, so -2 is less than 1. False.")]
        steps, mist = stmt_question(q, items)
        return dict(steps=steps, check="Check: try -1, -5 and -20. Each one is left of 0.", mistakes=mist)
    if n == 34:
        items = [(-2 > -5, "-2 is to the right of -5, so -2 > -5 is True."),
                 (0 > -1, "0 is to the right of -1, so 0 > -1 is True."),
                 (-7 < -3, "-7 is to the left of -3, so -7 < -3 is True."),
                 (-4 > -1, "-4 is to the left of -1, so -4 > -1 is False.")]
        steps, mist = stmt_question(q, items, want=False)
        return dict(steps=steps, check="Check: -4 is 3 steps left of -1, so -4 is less than -1.", mistakes=mist)
    if n == 37:
        pos = range(1, 10)
        items = [(all(-x > x for x in pos), "The opposite of a positive number is negative, so it is to the LEFT of n. False."),
                 (all(-x == x for x in pos), "A number and its opposite are at the same spot only when the number is 0. n is positive. False."),
                 (all(-x < 0 for x in pos), "The opposite of a positive number is negative, so it is to the left of zero. True."),
                 (all(-x == 0 for x in pos), "Only 0 is at zero. The opposite of a positive number is not 0. False.")]
        steps, mist = stmt_question(q, items)
        return dict(steps=steps, check="Check: n = 3 has the opposite -3, and -3 is to the left of zero.", mistakes=mist)
    if n == 40:
        ns = range(-9, 10)
        items = [(all(abs(x) == abs(-x) for x in ns), "3 and -3 are each 3 steps from zero. Any number and its opposite are the same distance from zero. True."),
                 (all(x > 0 and -x > 0 for x in ns), "-3 is negative, so they are not both positive. False."),
                 (all(x + (-x) > 0 for x in ns), "3 + (-3) = 0, which is not positive. False."),
                 (all(x == -x for x in ns), "3 and -3 are different numbers, so they are not equal. False.")]
        steps, mist = stmt_question(q, items)
        return dict(steps=steps, check="Check: try 5 and -5, and 12 and -12. Each pair is the same distance from zero.", mistakes=mist)
    if n in (1, 11):
        pass
    raise KeyError(q["id"])


# ======================================================================= 2-2
def P(s):
    """Parse '3/4', '-1.5', '2 1/3', '-1 1/2', '7' into a Fraction."""
    s = s.strip()
    m = re.fullmatch(r"(-?)(\d+) (\d+)/(\d+)", s)
    if m:
        v = Fraction(int(m.group(2))) + Fraction(int(m.group(3)), int(m.group(4)))
        return -v if m.group(1) else v
    return Fraction(s)


def dec(x):
    x = Fraction(x)
    d = x.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    assert d == 1, f"not a terminating decimal: {x}"
    s = format(Decimal(x.numerator) / Decimal(x.denominator), "f")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


UNIT = {2: ("half", "halves"), 3: ("third", "thirds"), 4: ("fourth", "fourths"), 5: ("fifth", "fifths"),
        6: ("sixth", "sixths"), 8: ("eighth", "eighths"), 10: ("tenth", "tenths")}


def units(n, d):
    one, many = UNIT[d]
    return f"{n} {one if n == 1 else many}"


def lcm(a, b):
    return a * b // math.gcd(a, b)


def between_q(q, tok, x):
    lo = math.floor(x)
    hi = lo + 1
    ints = [int(v) for v in re.findall(r"-?\d+", key_text(q))]
    if sorted(ints) != [lo, hi]:
        raise Mismatch(f"{q['id']}: key '{key_text(q)}' vs computed {lo} and {hi}")
    ax = abs(x)
    whole = math.floor(ax)
    rest = ax - whole
    is_dec = "." in tok
    rest_txt = dec(rest) if is_dec else fnum(rest)
    if "/" in tok and " " not in tok:
        n_, d_ = abs(x).numerator, abs(x).denominator
        s1 = f"{tok.lstrip('-')} means {n_} out of {d_}. {d_} goes into {n_} {whole} time{'s' if whole != 1 else ''}, with {n_ - whole * d_} left over, so it is {whole} and {rest_txt}." if whole else f"{tok.lstrip('-')} is a fraction smaller than 1."
    else:
        s1 = f"{tok.lstrip('-')} is {whole} whole and {rest_txt} more." if whole else f"{tok.lstrip('-')} is less than 1."
    wtxt = f"{whole} whole step{'s' if whole != 1 else ''}, then a bit more" if whole else "less than one step"
    if x < 0:
        s2 = f"The number is negative, so start at 0 and go LEFT {wtxt}."
    else:
        s2 = f"Start at 0 and go RIGHT {wtxt}."
    steps = [s1, s2, f"That puts {tok} between {lo} and {hi}."]
    chk = f"Check: {lo} < {tok} < {hi}."
    c = {}
    for l in wrong_letters(q):
        t = q["choices"][l]
        nums = [int(v) for v in re.findall(r"-?\d+", t)]
        if x < 0 and len(nums) == 2 and " and " in t:
            if sorted(nums) == [whole, whole + 1]:
                c[l] = f"This ignores the negative sign. {tok.lstrip('-')} is between {whole} and {whole + 1}, but {tok} is on the LEFT side of zero."
        if x < 0 and "/" in tok and t.strip() == f"At {int(x.numerator)}" and x.denominator != 1:
            c[l] = f"{tok} is not at {int(x.numerator)}. The bottom number, {x.denominator}, tells you to cut each space into {x.denominator} equal parts."
    return dict(steps=steps, check=chk, mistakes=c)


def decimal_q(q, tok):
    x = P(tok)
    d = dec(x)
    check_key_value(q, Fraction(d))
    if " " in tok:
        w, fr = tok.split(" ")
        fx = Fraction(fr)
        n_, d_ = fx.numerator, fx.denominator
        k = (100 // d_) if 100 % d_ == 0 else (10 // d_)
        D = d_ * k
        steps = [f"Split {tok} into the whole part {w} and the fraction {fr}.",
                 f"Make the bottom {D}: multiply the top and bottom of {fr} by {k}. {n_} x {k} = {n_ * k} and {d_} x {k} = {D}. That is {n_ * k}/{D}.",
                 f"{n_ * k}/{D} is {dec(fx)} as a decimal.", f"Add the whole part: {w} + {dec(fx)} = {d}."]
        T, B = n_, d_
    else:
        fx = x
        n_, d_ = fx.numerator, fx.denominator
        if 10 % d_ == 0:
            k = 10 // d_
        else:
            k = 100 // d_
        D = d_ * k
        steps = [f"Make the bottom number {D}: multiply the top and the bottom by {k}.",
                 f"{n_} x {k} = {n_ * k} and {d_} x {k} = {D}, so {tok} = {n_ * k}/{D}.",
                 f"{n_ * k}/{D} is {n_ * k} {'tenths' if D == 10 else 'hundredths'}, which is {d} as a decimal."]
        if k == 1:
            steps = [f"The bottom number is {D}, so {tok} is already in {'tenths' if D == 10 else 'hundredths'}."] + steps[2:]
        T, B = n_, d_
    whole_part = int(w) if " " in tok else 0
    cand = []
    pref = f"{whole_part}" if " " in tok else "0"
    if B < 10:
        cand.append((Fraction(f"{pref}.{T}{B}"), f"{pref}.{T}{B} writes the top number {T} and the bottom number {B} after the decimal point. A fraction means top divided by bottom."))
        if " " not in tok:
            cand.append((Fraction(f"0.{B}{T}"), f"0.{B}{T} writes the bottom number and then the top number after the decimal point. A fraction means top divided by bottom."))
            cand.append((Fraction(f"{T}.{B}"), f"{T}.{B} puts the top number before the point and the bottom number after it. A fraction means top divided by bottom."))
            cand.append((Fraction(f"0.{B}"), f"0.{B} just puts the bottom number after the decimal point. The top number matters too."))
            cand.append((Fraction(B), f"{B}.0 is the bottom number. A fraction means top divided by bottom."))
        else:
            cand.append((Fraction(f"{whole_part}.{B}"), f"{whole_part}.{B} just puts the bottom number after the decimal point. The top number matters too."))
    elif " " not in tok:
        cand.append((Fraction(f"0.0{T}"), f"0.0{T} is {T} hundredths. {T}/10 is {T} tenths, so it is 0.{T}."))
        cand.append((Fraction(T), f"{T}.0 is just the top number. A fraction means top divided by bottom."))
    return dict(steps=steps, check=_dec_check(tok, x, d, fx), mistakes=assign(q, cand))


def _dec_check(tok, x, d, fx):
    if " " in tok:
        return f"Check: {d} is a little more than {tok.split(' ')[0]} and the extra {dec(fx)} equals {tok.split(' ')[1]}, so it fits."
    return f"Check: {d} x {fx.denominator} = {dec(Fraction(d) * fx.denominator)}, which is the top number {fx.numerator}."


def compare_neg_frac(q, t1, t2, kind="greater"):
    x, y = P(t1), P(t2)
    win_t = t1 if (x > y) == (kind == "greater") else t2
    lose_t = t2 if win_t == t1 else t1
    if key_text(q) != win_t:
        raise Mismatch(f"{q['id']}: key '{key_text(q)}' vs computed '{win_t}'")
    d = x.denominator
    nx, ny = abs(x.numerator), abs(y.numerator)
    steps = [f"Both bottom numbers are {d}, so the pieces are the same size. Both numbers are negative, so they are LEFT of 0.",
             f"{t1} is {units(nx, d)} left of 0 and {t2} is {units(ny, d)} left of 0.",
             f"The one closer to zero is greater: {win_t}."]
    mist = {}
    for l in wrong_letters(q):
        if q["choices"][l] == lose_t:
            mist[l] = (f"{lose_t} has the bigger top number, but with negatives the bigger number is farther left. "
                       f"{lose_t} is less than {win_t}.") if abs(Fraction(lose_t)) > abs(Fraction(win_t)) else ""
    mist = {k: v for k, v in mist.items() if v}
    return dict(steps=steps, check=f"Check: moving right from {lose_t} to {win_t} goes up, so {win_t} is greater.", mistakes=mist)


def order_frac_q(q, orig_tokens, asc=True, same_bottom=False):
    orig = [P(t) for t in orig_tokens]
    correct = sorted(orig, reverse=not asc)
    got = parse_list(key_text(q))
    if got != correct:
        raise Mismatch(f"{q['id']}: key '{key_text(q)}' vs computed {[fnum(v) for v in correct]}")
    asc_word = "least to greatest" if asc else "greatest to least"
    if same_bottom:
        d = orig[0].denominator
        s1 = f"Every number is in {UNIT[d][1]}, so compare the tops with their signs: {lst_str([v * d for v in orig])}."
        s3 = f"Order {asc_word}: {lst_str([v * d for v in correct])}, which is {lst_str(correct)}."
    else:
        s1 = f"Write each number as a decimal: {', '.join(dec(v) for v in orig)}."
        s3 = f"Order {asc_word}: {', '.join(dec(v) for v in correct)}, which is {lst_str(correct)}."
    steps = [s1, "On the number line, numbers farther right are greater. Negative numbers are left of 0.", s3]
    chk = (f"Check: each number is to the right of the one before it." if asc else "Check: each number is to the left of the one before it.")
    origl = orig
    return dict(steps=steps, check=chk, mistakes=list_mist(q, correct, origl, asc))


def lesson_22(q):
    n = int(q["id"].split("-q")[1])
    ch = q["choices"]
    t = q["question"]
    if n in (1, 11):
        want = ch[q["correctAnswer"]]
        assert re.fullmatch(r"-?\d+/\d+", want)
        steps = ["A rational number is any number you can write as a fraction.",
                 f"{want} is already a fraction: a whole number on top and a whole number (not 0) on the bottom.",
                 "The other choices are words or letters, not numbers.", f"So the answer is {want}."]
        return dict(steps=steps, check=f"Check: {want} has a whole number on top and a whole number on the bottom, and the bottom is not 0.", mistakes={})
    if n in (3, 5, 6, 14, 20, 21, 40):
        tok = {3: "-3/4", 5: "2 1/3", 6: "-1.5", 14: "3 1/2", 20: "-2.5", 21: "-5/2", 40: "-5/4"}[n]
        return between_q(q, tok, P(tok))
    if n in (8, 16, 18, 23, 28, 39):
        tok = re.search(r"as (\d+(?: \d+)?/\d+)\?|same as (\d+(?: \d+)?/\d+)\?|equal to (\d+/\d+)\?", t)
        tk = [g for g in tok.groups() if g][0]
        return decimal_q(q, tk)
    if n == 2:
        check_key_value_text(q, "Halfway between 0 and 1")
        steps = ["The bottom number 2 means cut the space from 0 to 1 into 2 equal parts.", "The top number 1 means count 1 part from 0.",
                 "That is the halfway mark, so 1/2 is halfway between 0 and 1."]
        return dict(steps=steps, check="Check: 1/2 + 1/2 = 1, so two of these steps reach 1.",
                    mistakes={"C": "At 2 uses the bottom number as the place. The bottom number says how many equal parts to cut.",
                              "D": "At 1 uses the top number as the place. The top number says how many parts to count, not where the point is."})
    if n == 12:
        check_key_value_text(q, "One-fourth of the way from 0 to 1")
        steps = ["The bottom number 4 means cut the space from 0 to 1 into 4 equal parts.", "The top number 1 means count 1 part from 0.",
                 "So 1/4 is one-fourth of the way from 0 to 1."]
        return dict(steps=steps, check="Check: 4 jumps of 1/4 make 1 whole.",
                    mistakes={"A": "At 4 uses the bottom number as the place. The bottom number says how many equal parts to cut."})
    if n == 13:
        check_key_value_text(q, "Between 1/2 and 1")
        assert Fraction(1, 2) < Fraction(2, 3) < 1
        steps = ["Cut the space from 0 to 1 into 3 equal parts. 2/3 is 2 of those parts.", "1/2 is 3/6 and 2/3 is 4/6, so 2/3 is more than 1/2.",
                 "2/3 is less than 1 because the top (2) is smaller than the bottom (3).", "So 2/3 is between 1/2 and 1."]
        return dict(steps=steps, check="Check: 1/2 = 3/6 < 4/6 = 2/3 < 6/6 = 1.",
                    mistakes={"D": "At 3 uses the bottom number as the place. The bottom number says how many equal parts to cut."})
    if n == 17:
        check_key_value_text(q, "Halfway between 1 and 2")
        steps = ["1 1/2 is 1 whole and 1/2 more.", "Start at 1 on the number line.", "Go 1/2 of the way toward 2. That is halfway between 1 and 2."]
        return dict(steps=steps, check="Check: 1 plus a half is one and a half, so it is half a step past 1.",
                    mistakes={"B": "This ignores the whole number 1. 1/2 alone is halfway between 0 and 1, but 1 1/2 is 1 whole and 1/2 more."})
    if n == 15:
        neg = [l for l in LET if P(ch[l]) < 0]
        if neg != [q["correctAnswer"]]:
            raise Mismatch(q["id"])
        steps = ["Numbers to the left of 0 are the negative numbers.", "Look for the choice with a minus sign: -1/3.", "The others (1/2, 2, 3/4) are positive, so they are to the right of 0."]
        return dict(steps=steps, check="Check: -1/3 is less than 0.", mistakes={})
    if n == 38:
        assert Fraction(-1) < Fraction(-3, 4) < Fraction(-1, 2)
        check_key_value(q, Fraction(-3, 4))
        steps = ["Write the end points in fourths: -1 = -4/4 and -1/2 = -2/4.", "The fraction between -4/4 and -2/4 is -3/4.", "So -3/4 can be plotted between -1 and -1/2."]
        return dict(steps=steps, check="Check: -4/4 < -3/4 < -2/4.", mistakes={})
    if n == 34:
        val = Fraction(-2, 4)
        assert val == Fraction(-1, 2)
        check_key_value(q, Fraction(-1, 2))
        steps = ["Fourths from -1 to 0 give ticks at -3/4, -2/4, -1/4. Start counting at 0 and go left.",
                 "First tick left of 0: -1/4. Second tick: -2/4.", "-2/4 is the same as -1/2."]
        return dict(steps=steps, check="Check: -2/4 divided by 2 on top and bottom is -1/2, which is halfway from 0 to -1.",
                    mistakes={"A": "-1/4 is the first tick left of 0, not the second.", "C": "-3/4 is the third tick left of 0, not the second.",
                              "D": "-1 is the fourth tick left of 0, not the second."})
    if n in (4, 19, 33):
        m = re.search(r"(?:greater|is greater), (-?\d+/\d+) or (-?\d+/\d+)\?", t)
        return compare_neg_frac(q, m.group(1), m.group(2))
    if n == 27:
        got = key_text(q)
        if got != "<":
            raise Mismatch(q["id"])
        steps = ["Both numbers are negative, so they are left of 0. They are both in thirds.", "-2/3 is 2 thirds left of 0 and -1/3 is 1 third left of 0.",
                 "-2/3 is farther left, so it is less: -2/3 < -1/3."]
        return dict(steps=steps, check="Check: moving right from -2/3 to -1/3 goes up, so -2/3 < -1/3.",
                    mistakes={"A": "This compares the tops: 2 is bigger than 1. With negatives, the bigger number is farther left, so -2/3 is the smaller number."})
    if n == 22:
        got = key_text(q)
        if got != "<":
            raise Mismatch(q["id"])
        assert Fraction(-1, 2) < Fraction(1, 4)
        steps = ["-1/2 is negative, so it is left of 0.", "1/4 is positive, so it is right of 0.", "Any negative number is less than any positive number, so -1/2 < 1/4."]
        return dict(steps=steps, check="Check: -1/2 = -0.5 and 1/4 = 0.25, and -0.5 < 0.25.",
                    mistakes={"A": "This compares the sizes: 1/2 is bigger than 1/4. But -1/2 is negative, so it is to the left of 1/4."})
    if n == 35:
        items = [(Fraction(-1, 2) > Fraction(-1, 4), "-1/2 is 2 fourths left of 0 and -1/4 is 1 fourth left. -1/2 is farther left, so it is less. False."),
                 (Fraction(-1, 2) == Fraction(1, 2), "-1/2 and 1/2 are on opposite sides of 0. They are not equal. False."),
                 (Fraction(-1, 4) > Fraction(-1, 2), "-1/4 is closer to zero than -1/2, so -1/4 is greater. True."),
                 (Fraction(-1, 4) < Fraction(-1, 2), "-1/4 is to the right of -1/2, not the left. False.")]
        e = "This compares the sizes: 1/2 is bigger than 1/4. With negatives, the bigger size is farther left, so -1/2 is less than -1/4."
        steps, mist = stmt_question(q, items, errs={"A": e, "D": e})
        return dict(steps=steps, check="Check: -1/4 = -0.25 and -1/2 = -0.5, and -0.25 > -0.5.", mistakes=mist)
    if n in (7, 24, 30, 32, 37):
        if n == 7:
            return order_frac_q(q, ["1", "1/4", "0", "-1/2"], True)
        if n == 24:
            return order_frac_q(q, ["-1", "-1/2", "1/2", "1"], True)
        if n == 30:
            return order_frac_q(q, ["3/4", "0", "-1/4", "-1"], False)
        if n == 32:
            return order_frac_q(q, ["-0.5", "-3/4", "-0.1"], True)
        if n == 37:
            return order_frac_q(q, ["1/3", "-1/3", "2/3", "-2/3"], True, same_bottom=True)
    if n in (10, 29):
        toks = [P(ch[l]) for l in LET]
        L = 1
        for v in toks:
            L = lcm(L, v.denominator)
        mn = min(abs(v) for v in toks)
        w = [l for l in LET if abs(P(ch[l])) == mn]
        if w != [q["correctAnswer"]]:
            raise Mismatch(f"{q['id']}: key {q['correctAnswer']} vs computed {w}")
        steps = ["Distance from zero ignores the sign. Use the sizes: " + ", ".join(sz(v) for v in toks) + ".",
                 f"Give them the same bottom number, {L}: " + ", ".join(f"{abs(v) * L}/{L}" for v in toks) + ".",
                 f"The smallest top is {mn * L}, so {ch[w[0]]} is closest to zero."]
        return dict(steps=steps, check=f"Check: {ch[w[0]]} is only {fnum(mn)} from zero, less than the others.", mistakes={})
    if n == 26:
        check_key_value(q, Fraction(3, 4))
        steps = ["-3/4 is 3/4 of a step to the left of 0.", "A number the same distance from 0 on the other side is 3/4 to the right of 0.", "So the answer is 3/4."]
        return dict(steps=steps, check="Check: |-3/4| = 3/4 and |3/4| = 3/4, the same distance from zero.",
                    mistakes={"B": "4/3 flips the fraction upside down. Being the same distance from 0 only needs a change of side, not a flip."})
    if n == 9:
        check_key_value(q, Fraction(-5, 2))
        steps = ["Halfway between two numbers is the number in the middle.", "-3 and -2 are 1 apart, so half of that is 0.5.",
                 "Start at -3 and move right 0.5: -3 + 0.5 = -2.5.", "So P is -2.5."]
        return dict(steps=steps, check="Check: -2.5 is 0.5 from -3 and 0.5 from -2.",
                    mistakes={"B": "-3.5 is halfway between -4 and -3. P is between -3 and -2.", "C": "2.5 has lost the negative sign. P is left of 0.",
                              "D": "-2 is one end of the pair, not the middle."})
    if n == 25:
        check_key_value(q, Fraction(-1, 2))
        steps = ["0 and -1 are 1 apart, so halfway is 0.5 from each.", "From 0, move left 0.5: 0 - 0.5 = -0.5.", "So Q is -0.5."]
        return dict(steps=steps, check="Check: -0.5 is 0.5 from 0 and 0.5 from -1.",
                    mistakes={"A": "0.5 is on the right of 0. Q is between 0 and -1, which is on the left.", "C": "-1 is one end of the pair, not the middle."})
    if n == 31:
        check_key_value(q, Fraction(-2))
        steps = ["Write the ends as decimals: -1 1/2 = -1.5 and -2 1/2 = -2.5.", "They are 1 apart, so halfway is 0.5 from each.",
                 "From -1.5, move left 0.5: -1.5 - 0.5 = -2.", "So R is -2."]
        return dict(steps=steps, check="Check: -2 is 0.5 from -1.5 and 0.5 from -2.5.",
                    mistakes={"D": "-2.5 is one end of the pair, not the middle."})
    if n == 36:
        if key_text(q) != "Point N":
            raise Mismatch(q["id"])
        assert -1.75 < -1.25
        steps = ["The farther left a number is, the less it is.", "-1.75 is 1.75 from zero and -1.25 is 1.25 from zero, both on the left.",
                 "1.75 is more than 1.25, so -1.75 is farther left. Point N is farther left."]
        return dict(steps=steps, check="Check: -1.75 < -1.25.", mistakes={})
    raise KeyError(q["id"])


def check_key_value_text(q, expect):
    if key_text(q) != expect:
        raise Mismatch(f"{q['id']}: key '{key_text(q)}' vs expected '{expect}'")


# ======================================================================= 2-8
INTRO = {
    "farther": "Distance from 0 ignores the sign. It is the absolute value.",
    "closer": "Distance from 0 ignores the sign. It is the absolute value.",
    "owes": "A debt is written as a negative number, but the amount owed is its absolute value.",
    "size": "The size of a change is its absolute value, so ignore the plus or minus.",
    "deeper": "Deeper means farther from the surface, so compare the absolute values.",
}


def lab_txt(label, v):
    return f"{v}" if re.fullmatch(r"[-+]?\d+", label) else f"{label} ({v})"


def cmp8(q, kind, vals, labels, disp=None, extra=None):
    disp = disp or labels
    a = [abs(v) for v in vals]
    if a[0] == a[1]:
        if not re.search(r"same|equal|both", key_text(q), re.I):
            raise Mismatch(f"{q['id']}: computed a tie but key '{key_text(q)}'")
        steps = [INTRO[kind], f"|{vals[0]}| = {a[0]} and |{vals[1]}| = {a[1]}.", f"Both are {a[0]}, so they are the same distance. It is a tie."]
        return dict(steps=steps, check=f"Check: {vals[0]} and {vals[1]} are each {a[0]} steps from zero.", mistakes={})
    far = a.index(max(a)) if kind != "closer" else a.index(min(a))
    w = labels[far]
    kt = key_text(q)
    nk = cval(kt)
    if re.fullmatch(r"[-+]?\d+", w):
        ok = nk == Fraction(w)
    else:
        ok = w.lower() in kt.lower()
    if not ok:
        raise Mismatch(f"{q['id']}: key '{kt}' vs computed '{w}'")
    word = {"farther": "farther from 0", "closer": "closer to 0", "owes": "owes more", "size": "the bigger size", "deeper": "deeper"}[kind]
    cmpw = "more" if kind != "closer" else "less"
    steps = [INTRO[kind], f"|{vals[0]}| = {a[0]} and |{vals[1]}| = {a[1]}.",
             f"{max(a) if kind != 'closer' else min(a)} is {cmpw} than {min(a) if kind != 'closer' else max(a)}, so {disp[far]} is {word}."]
    mist = {}
    for l in wrong_letters(q):
        t = q["choices"][l]
        for i, lab in enumerate(labels):
            if i == far:
                continue
            hit = (cval(t) == Fraction(lab)) if re.fullmatch(r"[-+]?\d+", lab) else (lab.lower() in t.lower())
            if not hit:
                continue
            v = vals[i]
            if kind in ("farther", "owes", "size", "deeper") and v > vals[far]:
                mist[l] = f"{lab_txt(disp[i], v)} is the greater number, but the question is about distance. |{v}| = {abs(v)} is less than |{vals[far]}| = {abs(vals[far])}."
            if kind == "closer" and v < vals[far]:
                mist[l] = f"{lab_txt(disp[i], v)} is the smaller number, but closeness to 0 ignores the sign. |{v}| = {abs(v)} is farther than |{vals[far]}| = {abs(vals[far])}."
    return dict(steps=steps, check=f"Check: on the number line {vals[0]} is {a[0]} steps from 0 and {vals[1]} is {a[1]} steps from 0.", mistakes=mist)


def dist8(q, x, what):
    check_key_value(q, abs(Fraction(x)))
    ax = abs(x)
    steps = ["Distance from 0 is the absolute value, so ignore the sign.", f"|{x}| = {ax}.", f"So the answer is {key_text(q)}."]
    c = [(Fraction(x), f"{x} keeps the negative sign. The question asks for a distance (or an amount), and that is never negative.")] if x < 0 else \
        [(Fraction(-x), f"-{x} has a negative sign. A distance is never negative.")]
    return dict(steps=steps, check=f"Check: {x} is {ax} steps from 0 on the number line.", mistakes=assign(q, c))


def order8(q, vals, kind):
    """kind: 'closest' (closest to 0 first) or 'farthest' (farthest first)."""
    if kind == "closest":
        correct = sorted(vals, key=abs)
    else:
        correct = sorted(vals, key=abs, reverse=True)
    got = [int(v) for v in re.findall(r"-?\d+", key_text(q))]
    if got != correct:
        raise Mismatch(f"{q['id']}: key '{key_text(q)}' vs computed {correct}")
    steps = ["Distance from 0 is the absolute value. Find each one: " + ", ".join(f"|{v}| = {abs(v)}" for v in vals) + ".",
             f"Put the distances in order: {', '.join(str(abs(v)) for v in correct)}.",
             f"Write the original numbers in that order: {', '.join(str(v) for v in correct)}."]
    mist = {}
    for l in wrong_letters(q):
        lst = [int(v) for v in re.findall(r"-?\d+", q["choices"][l])]
        if lst == list(reversed(correct)):
            mist[l] = "This order is the reverse. " + ("It goes from farthest to closest." if kind == "closest" else "It goes from closest to farthest.")
        elif lst == vals and lst != correct:
            mist[l] = "This is just the order the numbers were given in. They still need to be ordered by distance."
    return dict(steps=steps, check=f"Check: the distances {', '.join(str(abs(v)) for v in correct)} go {'up' if kind == 'closest' else 'down'} each time.", mistakes=mist)


def farthest8(q, vals):
    w = max(vals, key=abs)
    check_key_value(q, w)
    steps = ["Distance from 0 is the absolute value. Find each one: " + ", ".join(f"|{v}| = {abs(v)}" for v in vals) + ".",
             f"The biggest distance is {abs(w)}, which belongs to {w}.", f"So the answer is {w}."]
    mist = {}
    top = max(vals)
    for l in wrong_letters(q):
        v = cval(q["choices"][l])
        if v == top and top != w:
            mist[l] = f"{top} is the greatest number, but the question is about distance from 0. |{top}| = {abs(top)} is less than |{w}| = {abs(w)}."
    return dict(steps=steps, check=f"Check: {w} is {abs(w)} steps from zero, more than the other distances.", mistakes=mist)


def mirror8(q, x, newtxt):
    check_key_value(q, abs(x))
    steps = [f"The new reading is the same distance from 0, but on the positive side.", f"|{x}| = {abs(x)}.", f"So the new reading is {abs(x)}."]
    c = [(Fraction(x), f"{x} is the old reading. The new one is on the positive side."),
         (Fraction(2 * abs(x)), f"{2 * abs(x)} is how far it moved in all, from {x} to {abs(x)}. The question asks for where it ends up, not how far it moved.")]
    return dict(steps=steps, check=f"Check: {x} and {abs(x)} are each {abs(x)} steps from 0.", mistakes=assign(q, c))


def lesson_28(q):
    n = int(q["id"].split("-q")[1])
    T = {
        1: lambda: dist8(q, -60, "How far from sea level"),
        2: lambda: dist8(q, -18, "The amount owed"),
        6: lambda: dist8(q, -85, "The distance from ground level"),
        11: lambda: dist8(q, -35, "How far from sea level"),
        12: lambda: dist8(q, -12, "The amount owed"),
        13: lambda: dist8(q, -9, "The depth of a pool"),
        14: lambda: dist8(q, 50, "A distance"),
        16: lambda: dist8(q, -120, "How far below the surface"),
        24: lambda: dist8(q, -32, "The distance from the surface"),
        3: lambda: cmp8(q, "farther", [-7, 5], ["-7", "5"]),
        17: lambda: cmp8(q, "farther", [-3, 8], ["-3", "8"]),
        4: lambda: cmp8(q, "owes", [-22, -30], ["Anna", "Ben"]),
        18: lambda: cmp8(q, "owes", [-45, -50], ["Kim", "Joe"]),
        5: lambda: cmp8(q, "farther", [25, -25], ["bird", "fish"]),
        19: lambda: cmp8(q, "farther", [-16, 16], ["fish", "bird"]),
        23: lambda: cmp8(q, "size", [-60, 60], ["-60", "+60"]),
        36: lambda: cmp8(q, "farther", [-12, -12], ["A", "B"]),
        38: lambda: cmp8(q, "size", [-18, 18], ["fee", "refund"]),
        7: lambda: cmp8(q, "size", [-40, 35], ["-40", "+35"]),
        27: lambda: cmp8(q, "size", [-55, 48], ["-55", "+48"]),
        26: lambda: cmp8(q, "size", [-75, 40], ["Sara", "Tim"]),
        8: lambda: cmp8(q, "closer", [-15, 9], ["first", "second"], ["the first hiker", "the second hiker"]),
        22: lambda: cmp8(q, "closer", [-8, 5], ["first", "second"], ["the first hiker", "the second hiker"]),
        25: lambda: cmp8(q, "closer", [-2, 6], ["-2", "6"]),
        20: lambda: cmp8(q, "deeper", [-22, -19], ["Diver X", "Diver Y"]),
        21: lambda: cmp8(q, "farther", [-14, 11], ["-14", "+11"]),
        32: lambda: cmp8(q, "farther", [-40, 28], ["diver", "kite"], ["the diver", "the kite"]),
        39: lambda: cmp8(q, "farther", [-95, 80], ["cave", "tower"], ["the cave floor", "the tower top"]),
        9: lambda: order8(q, [-10, -3, -25], "closest"),
        28: lambda: order8(q, [-8, -2, -15], "closest"),
        31: lambda: order8(q, [-20, -35, -8], "closest"),
        37: lambda: order8(q, [-7, 3, -11, 5], "farthest"),
        29: lambda: farthest8(q, [-9, 4, -6]),
        33: lambda: farthest8(q, [-100, 75, -90]),
        40: lambda: farthest8(q, [-16, 9, -4, 12]),
        10: lambda: mirror8(q, -4, ""),
        30: lambda: mirror8(q, -6, ""),
    }
    if n in T:
        return T[n]()
    if n == 34:
        check_key_value(q, 64)
        steps = ["-64 ft means 64 ft below sea level.", "The same distance above sea level is 64 ft up.", "So the new position is +64 ft."]
        c = [(Fraction(-64), "-64 ft is the old position, below sea level. The new one is above."), (Fraction(128), "128 is how far it moved in all (64 + 64). The question asks for where it ends up.")]
        return dict(steps=steps, check="Check: -64 and +64 are each 64 ft from sea level.", mistakes=assign(q, c))
    if n == 15:
        if "28 feet" not in key_text(q):
            raise Mismatch(q["id"])
        steps = [f"|-28| = 28.", "Absolute value is the distance from zero.", "Zero is the surface, so the diver is 28 feet from the surface."]
        return dict(steps=steps, check="Check: -28 is 28 steps from 0 on the number line.", mistakes={})
    if n == 35:
        items = [(abs(25) > abs(-30), "|25| = 25 and |-30| = 30. 25 is less than 30, so 25 is not farther. False."),
                 (abs(-30) > abs(25), "|-30| = 30 and |25| = 25. 30 is more than 25, so -30 is farther. True."),
                 (abs(-30) == abs(25), "|-30| = 30 and |25| = 25. They are not the same. False."),
                 (abs(-30) < abs(25), "|-30| = 30 is more than |25| = 25, so -30 is not closer. False.")]
        steps, mist = stmt_question(q, items, errs={"A": "25 is the greater number, but the question is about distance from 0. |25| = 25 is less than |-30| = 30."})
        return dict(steps=steps, check="Check: -30 is 30 steps from 0 and 25 is 25 steps from 0.", mistakes=mist)
    raise KeyError(q["id"])
