"""Steps for t2 lesson 2-3 (absolute value) and the four concept questions of 2-6 / 2-7."""
import re
from fractions import Fraction
from steps_t2_common import *

OPNAME = {"+": "adding", "-": "subtracting", "x": "multiplying", "/": "dividing"}


def apply(op, a, b):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "x":
        return a * b
    return Fraction(a) / b


def stmt_question(q, items, want=True, header=None, final=None, errs=None):
    """items: 4 tuples (truth, fact). Exactly one letter must match `want`."""
    letters = [l for l, (tr, _) in zip(LET, items) if tr == want]
    if letters != [q["correctAnswer"]]:
        raise Mismatch(f"{q['id']}: key {q['correctAnswer']} but computed {letters}")
    steps = [header or "Check each statement, one at a time."]
    for l, (tr, fact) in zip(LET, items):
        steps.append(f"{l}: {fact}")
    w = letters[0]
    steps.append(final.format(w=w) if final else f"Only {w} is {'true' if want else 'false'}, so the answer is {w}.")
    mist = {l: m for l, m in (errs or {}).items() if l != w}
    return steps, mist


ABS_DEF = "Absolute value means the distance from zero on the number line."


def abs_single(q, tok):
    x = Fraction(tok)
    ax = tok.lstrip("-")
    check_key_value(q, abs(x))
    if x == 0:
        steps = [ABS_DEF, "0 is at zero, so its distance from zero is 0.", "So |0| = 0."]
        check = "Check: the distance from 0 to 0 is 0."
    else:
        side = "left" if x < 0 else "right"
        steps = [ABS_DEF, f"{tok} is {ax} steps to the {side} of 0.",
                 f"A distance is never negative, so |{tok}| = {ax}."]
        check = f"Check: {tok} and {('-' + ax) if x > 0 else ax} are the same distance from zero, so they have the same absolute value, {ax}."
    c = []
    if x < 0:
        c.append((x, f"{tok} keeps the negative sign. Absolute value is a distance, and a distance is never negative."))
        if "/" in tok:
            c.append((1 / abs(x), f"{fnum(1 / abs(x))} flips the fraction upside down. Absolute value does not flip anything; it only drops the negative sign."))
    elif x > 0:
        c.append((-x, f"-{tok} has a negative sign. A distance is never negative, so |{tok}| is just {tok}."))
    return dict(steps=steps, check=check, mistakes=assign(q, c))


def abs_compare(q, kind, t1, t2):
    x, y = Fraction(t1), Fraction(t2)
    ax, ay = abs(x), abs(y)
    if ax == ay:
        raise ValueError("tie")
    greater = kind == "greater"
    win = t1 if ((ax > ay) == greater) else t2
    lose = t2 if win == t1 else t1
    win_txt = f"|{win}|"
    keyt = key_text(q)
    if keyt != win_txt:
        raise Mismatch(f"{q['id']}: key '{keyt}' but computed '{win_txt}'")
    wv, lv = abs(Fraction(win)), abs(Fraction(lose))
    steps = [f"|{t1}| = {t1.lstrip('-')} and |{t2}| = {t2.lstrip('-')}.",
             f"Compare the two distances: {win.lstrip('-')} is {'greater' if greater else 'less'} than {lose.lstrip('-')}." if True else "",
             f"So {win_txt} is the {'greater' if greater else 'smaller'} one."]
    steps = [steps[0], f"{win.lstrip('-')} is {'more' if greater else 'less'} than {lose.lstrip('-')}.", steps[2]]
    check = f"Check: {win} is {win.lstrip('-')} steps from zero and {lose} is {lose.lstrip('-')} steps from zero."
    mist = {}
    for l in wrong_letters(q):
        tx = q["choices"][l]
        if tx == f"|{lose}|":
            sv_l, sv_w = Fraction(lose), Fraction(win)
            if (greater and sv_l > sv_w) or ((not greater) and sv_l < sv_w):
                mist[l] = (f"This compares {lose} and {win} as signed numbers. Absolute values are distances: "
                           f"|{lose}| = {lose.lstrip('-')} and |{win}| = {win.lstrip('-')}.")
        elif tx == "Both are negative":
            mist[l] = "An absolute value is never negative."
    return dict(steps=steps, check=check, mistakes=mist)


def abs_arith(q, t1, op, t2):
    a, b = int(t1), int(t2)
    A, B = abs(a), abs(b)
    r = Fraction(apply(op, A, B))
    check_key_value(q, r)
    ri = fnum(r)
    steps = [f"Replace each absolute value with its distance from zero: |{a}| = {A} and |{b}| = {B}.",
             f"Now do the math: {A} {op} {B} = {ri}.",
             f"So |{a}| {op} |{b}| = {ri}."]
    inv = {"+": f"{ri} - {B} = {A}", "-": f"{ri} + {B} = {A}", "x": f"{ri} / {B} = {A}", "/": f"{ri} x {B} = {A}"}[op]
    check = f"Check: undo the last step. {inv}."
    c = []
    wb = Fraction(apply(op, a, b))
    c.append((wb, f"{fnum(wb)} comes from ignoring the bars: {a} {op} {par(b)} = {fnum(wb)}. Each absolute value must be turned into a positive number first."))
    for o in "+-x/":
        if o == op:
            continue
        if o == "/" and B == 0:
            continue
        v = Fraction(apply(o, A, B))
        c.append((v, f"{fnum(v)} comes from {OPNAME[o]} ({A} {o} {B}) instead of {OPNAME[op]}."))
    if r != 0:
        c.append((-r, f"{fnum(-r)} has the wrong sign. Absolute values are positive, so this answer is positive."))
    return dict(steps=steps, check=check, mistakes=assign(q, c))


def list_by_abs(vals):
    return sorted(vals, key=abs)


def abs_question(q):
    t = q["question"]
    n = int(q["id"].split("-q")[1])
    m = re.fullmatch(r"What is (?:the value of )?\|([^|]+)\| ([-+x/]) \|([^|]+)\|\?", t)
    if m:
        return abs_arith(q, m.group(1), m.group(2), m.group(3))
    m = re.fullmatch(r"What is \|([^|]+)\|\?", t)
    if m:
        return abs_single(q, m.group(1))
    m = re.fullmatch(r"Which is (greater|smaller), \|([^|]+)\| or \|([^|]+)\|\?", t)
    if m:
        return abs_compare(q, m.group(1), m.group(2), m.group(3))
    return abs_hand(q, n)


def pair_items(q, text_fn):
    items = []
    for l in LET:
        nums = [int(x) for x in re.findall(r"-?\d+", q["choices"][l])]
        items.append(nums)
    return items


def abs_hand(q, n):
    ch = q["choices"]
    # --- same absolute value pairs (q7, q22)
    if n in (7, 22):
        items = []
        for l in LET:
            a, b = [int(x) for x in re.findall(r"-?\d+", ch[l])]
            same = abs(a) == abs(b)
            fact = (f"|{a}| = {abs(a)} and |{b}| = {abs(b)}. " + ("They match." if same else "They are not the same."))
            items.append((same, fact))
        steps, mist = stmt_question(q, items)
        a, b = [int(x) for x in re.findall(r"-?\d+", ch[q["correctAnswer"]])]
        return dict(steps=steps, check=f"Check: {a} and {b} are both {abs(a)} steps from zero.", mistakes=mist)
    if n == 10:
        items = [
            (abs(-8) < abs(5), f"|-8| = 8 and |5| = 5. 8 is not less than 5, so this is false."),
            (abs(-8) == -8, "|-8| = 8, and 8 is not equal to -8, so this is false."),
            (abs(-8) > abs(5), "|-8| = 8 and |5| = 5. 8 is greater than 5, so this is true."),
            (abs(5) == -5, "|5| = 5, and 5 is not equal to -5, so this is false."),
        ]
        steps, mist = stmt_question(q, items, errs={
            "A": "This treats |-8| as -8. But |-8| = 8, so |-8| is not less than |5|.",
            "B": "|-8| = 8, not -8. Absolute value drops the negative sign."})
        return dict(steps=steps, check="Check: 8 steps from zero is farther than 5 steps from zero.", mistakes=mist)
    if n == 27:
        items = [
            (abs(-3) == -3, "|-3| = 3, and 3 is not equal to -3, so this is false."),
            (abs(0) == 1, "|0| = 0, not 1, so this is false."),
            (abs(-3) == 3, "|-3| = 3, so this is true."),
            (abs(3) == -3, "|3| = 3, not -3, so this is false."),
        ]
        steps, mist = stmt_question(q, items, errs={"A": "|-3| = 3, not -3. Absolute value drops the negative sign."})
        return dict(steps=steps, check="Check: -3 is 3 steps from zero, so its absolute value is 3.", mistakes=mist)
    if n == 32:
        items = [
            (abs(-5) == 5, "|-5| = 5, so this is true."),
            (abs(5) == 5, "|5| = 5, so this is true."),
            (abs(-5) == -5, "|-5| = 5, not -5, so this is false."),
            (abs(-5) == abs(5), "|-5| = 5 and |5| = 5, so this is true."),
        ]
        steps, mist = stmt_question(q, items, want=False)
        return dict(steps=steps, check="Check: a distance is never negative, so |-5| can not be -5.", mistakes=mist)
    if n == 38:
        items = [
            (abs(-4) > abs(4), "|-4| = 4 and |4| = 4. 4 is not greater than 4, so this is false."),
            (abs(4) > abs(-4), "|4| = 4 and |-4| = 4. 4 is not greater than 4, so this is false."),
            (abs(-4) == abs(4), "|-4| = 4 and |4| = 4. They are equal, so this is true."),
            (abs(-4) == -4 and abs(4) == -4, "|-4| = 4 and |4| = 4, not -4, so this is false."),
        ]
        steps, mist = stmt_question(q, items, errs={"D": "|-4| = 4 and |4| = 4, not -4. Absolute value drops the negative sign."})
        return dict(steps=steps, check="Check: -4 and 4 are both 4 steps from zero.", mistakes=mist)
    if n == 15:
        samples = range(-20, 21)
        items = [
            (all(abs(x) < 0 for x in samples), "|-5| = 5, which is not negative, so this is false."),
            (all(abs(x) == 0 for x in samples), "|-5| = 5, which is not 0, so this is false."),
            (all(abs(x) >= 0 for x in samples), "|-5| = 5 and |0| = 0. A distance is positive or zero, so this is true."),
            (all(abs(x) != int(abs(x)) for x in samples), "|-5| = 5 is a whole number, not a fraction, so this is false."),
        ]
        steps, mist = stmt_question(q, items)
        return dict(steps=steps, check="Check: try |-7| = 7, |7| = 7 and |0| = 0. None of them is negative.", mistakes=mist)
    if n == 26:
        sol = {x for x in range(-20, 21) if abs(x) == 4}
        items = [
            (sol == {4, -4}, "|4| = 4 and |-4| = 4, so both numbers work. This is the full answer."),
            (sol == {4}, "|-4| = 4 also works, so '4 only' misses a number."),
            (sol == {-4}, "|4| = 4 also works, so '-4 only' misses a number."),
            (sol == {2, 8}, "|2| = 2 and |8| = 8, not 4."),
        ]
        steps, mist = stmt_question(q, items, errs={"B": "-4 is also 4 steps from zero, so '4 only' misses a number.",
                                                    "C": "4 is also 4 steps from zero, so '-4 only' misses a number."})
        return dict(steps=steps, check="Check: 4 and -4 are each 4 steps from zero.", mistakes=mist)
    if n == 33:
        vals = [-3, 1, -5]
        order = sorted(vals, key=abs)
        want = ", ".join(f"|{v}|" for v in order)
        if ch[q["correctAnswer"]] != want:
            raise Mismatch(f"{q['id']}: key '{ch[q['correctAnswer']]}' vs computed '{want}'")
        steps = ["Find each absolute value: |-3| = 3, |1| = 1, |-5| = 5.",
                 "Put 3, 1, 5 in order from least to greatest: 1, 3, 5.",
                 f"Write the original numbers in that order: {want}."]
        orig = ", ".join(f"|{v}|" for v in vals)
        rev = ", ".join(f"|{v}|" for v in reversed(order))
        mist = {}
        for l in wrong_letters(q):
            if ch[l] == orig:
                mist[l] = "This is just the order the numbers were given in. Order them by their absolute values."
            elif ch[l] == rev:
                mist[l] = "This order is greatest to least. The question asks for least to greatest."
        return dict(steps=steps, check="Check: the distances 1, 3, 5 go up each time.", mistakes=mist)
    if n == 34:
        sol = sorted(x for x in range(-30, 31) if abs(x) == 6)
        if ch[q["correctAnswer"]] != "-6 or 6" or sol != [-6, 6]:
            raise Mismatch(q["id"])
        steps = ["|x| = 6 means x is 6 steps from zero.",
                 "6 steps to the right of 0 is 6. 6 steps to the left of 0 is -6.",
                 "So x can be -6 or 6."]
        mist = {"A": "-6 is also 6 steps from zero, so 'only 6' misses a number."}
        return dict(steps=steps, check="Check: |-6| = 6 and |6| = 6.", mistakes=mist)
    if n == 36:
        return abs_compare_named(q, -15, 12, "greater", {"12": 12, "-15": -15})
    if n == 40:
        return abs_compare_named(q, -18, 11, "greater", {"The kite": 11, "The diver": -18},
                                 intro="The diver is at -18 ft and the kite is at +11 ft. Distance from sea level is the absolute value.")
    raise KeyError(q["id"])


def abs_compare_named(q, x, y, kind, label, intro=None):
    ax, ay = abs(x), abs(y)
    win_val = x if ax > ay else y
    win_label = [k for k, v in label.items() if v == win_val][0]
    lose_val = y if win_val == x else x
    if key_text(q) != win_label:
        raise Mismatch(f"{q['id']}: key '{key_text(q)}' vs computed '{win_label}'")
    steps = [intro or "Absolute value is the distance from zero, so ignore the signs.",
             f"|{x}| = {ax} and |{y}| = {ay}.",
             f"{max(ax, ay)} is more than {min(ax, ay)}, so the answer is {win_label}."]
    check = f"Check: {x} is {ax} steps from zero and {y} is {ay} steps from zero."
    mist = {}
    lose_label = [k for k, v in label.items() if v == lose_val][0]
    for l in wrong_letters(q):
        if ch_eq(q["choices"][l], lose_label) and lose_val > win_val:
            mist[l] = f"{lose_val} is the greater number, but absolute value measures distance from zero, and {ax if win_val == x else ay} is a longer distance than {abs(lose_val)}."
    return dict(steps=steps, check=check, mistakes=mist)


def ch_eq(a, b):
    return a.strip() == b.strip()


# ---------------------------------------------------------------- concept questions in 2-6 and 2-7
def mult_concept(q, n):
    ch = q["choices"]
    if n == 28:
        sample = [(a, b) for a in range(-9, 0) for b in range(1, 10)]
        assert all(a * b < 0 for a, b in sample)
        if ch[q["correctAnswer"]] != "negative":
            raise Mismatch(q["id"])
        steps = ["A negative number and a positive number have different signs.",
                 "Try one: -2 x 3. Multiply the sizes: 2 x 3 = 6.",
                 "The signs are different, so the answer is negative: -6.",
                 "So (negative) x (positive) is negative."]
        return dict(steps=steps, check="Check: 3 groups of -2 is -2 + (-2) + (-2) = -6, which is negative.",
                    mistakes={"A": "A positive answer needs two numbers with the SAME sign. Here the signs are different."})
    if n == 36:
        sol = [b for b in range(-9, 10) if b != 0 and (-3) * b < 0]
        assert all(b > 0 for b in sol)
        if ch[q["correctAnswer"]] != "positive":
            raise Mismatch(q["id"])
        steps = ["The product a x b is negative, so a and b have different signs.",
                 "a is negative, so b must not be negative.",
                 "b can not be 0 either, because then the product would be 0, not negative.",
                 "So b is positive. Example: -3 x 4 = -12."]
        return dict(steps=steps, check="Check: if b were negative, -3 x (-4) = 12, which is positive, not negative.",
                    mistakes={"A": "Two negatives multiply to a positive, so b can not be negative here.",
                              "C": "Anything times 0 is 0, not negative."})
    raise KeyError(q["id"])


def div_concept(q, n):
    ch = q["choices"]
    if n == 26:
        sample = [Fraction(a, b) for a in range(-30, 0) for b in range(-9, 0) if a % b == 0]
        assert all(x > 0 for x in sample)
        if ch[q["correctAnswer"]] != "positive":
            raise Mismatch(q["id"])
        steps = ["Both numbers are negative, so the signs are the same.",
                 "Try one: -12 / (-4). Divide the sizes: 12 / 4 = 3.",
                 "The signs are the same, so the answer is positive: 3.",
                 "So (negative) / (negative) is positive."]
        return dict(steps=steps, check="Check: 3 x (-4) = -12, so -12 / (-4) = 3 is right.",
                    mistakes={"A": "A negative answer needs different signs. Here both are negative, so the signs are the same."})
    if n == 36:
        sol = [b for b in range(-9, 10) if b != 0 and Fraction(-12, b) > 0]
        assert all(b < 0 for b in sol)
        if ch[q["correctAnswer"]] != "negative":
            raise Mismatch(q["id"])
        steps = ["a / b is positive, so a and b have the same sign.",
                 "a is negative, so b must be negative too.",
                 "Try one: -12 / (-3) = 4, which is positive."]
        return dict(steps=steps, check="Check: if b were positive, -12 / 3 = -4, which is negative, not positive.",
                    mistakes={"A": "A negative divided by a positive is negative. We need a positive answer.",
                              "C": "You can not divide by 0."})
    raise KeyError(q["id"])
