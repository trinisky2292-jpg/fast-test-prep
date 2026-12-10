"""Lesson 8-3 (line plots / dot plots). Program-written from the 'value V has N Xs' text; concept questions by hand."""
import re
from fractions import Fraction as Fr

from steps_t8_common import (Mismatch, assign, assert_key, cval, dec, letter_for, letter_num, lst, median, plural,
                             result, running, key_text)

PAIR_RE = re.compile(r"(\d+)\s+(?:has|with)\s+(\d+)\s+Xs?\b")


def pairs_of(text):
    return [(Fr(v), int(c)) for v, c in PAIR_RE.findall(text)]


def fin(q):
    return f"So the answer is {q['correctAnswer']}: {key_text(q)}"


def expand(pairs):
    out = []
    for v, c in pairs:
        out += [v] * c
    return out


def xs_word(c):
    return "1 X" if c == 1 else f"{c} Xs"


def stacks_txt(pairs):
    return ", ".join(f"value {dec(v)} has {xs_word(c)}" for v, c in pairs)


# ------------------------------------------------------------------ computational kinds
def total(q, pairs):
    cs = [c for _, c in pairs]
    run, t = running(cs)
    steps = [f"Each X is one data value, so add up all the Xs: {stacks_txt(pairs)}.",
             f"Add: {' + '.join(str(c) for c in cs)} = {t}." if len(cs) > 2 else f"Add: {cs[0]} + {cs[1]} = {t}.",
             f"So there are {t} data values in all."]
    check = "Check: count the Xs on the plot one stack at a time. You should reach " + str(t) + "."
    letter = letter_num(q, t)
    vals = [v for v, _ in pairs]
    cands = [(len(pairs), "k", f"{len(pairs)} is how many different values are on the number line. Count the Xs, not the values."),
             (sum(vals), "sv", f"{dec(sum(vals))} is the values themselves added up. Add the number of Xs instead."),
             (max(vals), "mv", f"{dec(max(vals))} is the greatest value on the number line, not the number of Xs."),
             (max(cs), "ms", f"{max(cs)} is the tallest stack only. Add all the stacks.")]
    for i, (v, c) in enumerate(pairs):
        cands.append((t - c, f"om{i}", f"{t - c} leaves out the {xs_word(c)} above {dec(v)}. Add every stack."))
    return letter, steps, check, cands


def mode(q, pairs):
    best = max(c for _, c in pairs)
    tops = [v for v, c in pairs if c == best]
    desc = ", ".join(f"{dec(v)} has {xs_word(c)}" for v, c in pairs)
    if len(tops) > 1:
        # every stack equal -> no single mode
        steps = [f"The mode is the value with the most Xs, so count the Xs above each value: {desc}.",
                 f"Every value has {xs_word(best)}. The stacks are all the same height.",
                 "No one value has more Xs than the others, so there is no single mode."]
        check = "Check: the stacks are all the same height, so no value is the most common."
        letter = letter_for(q, lambda t: "no single mode" in t.lower(), "no single mode")
        mist = {}
        for l, t in q["choices"].items():
            v = cval(t)
            if l != letter and v is not None:
                mist[l] = f"{dec(v)} has {xs_word(dict(pairs)[v])}, the same as every other value. No one value is the most common."
        return letter, steps, check, None, mist
    m = tops[0]
    steps = [f"The mode is the value with the most Xs. Count the Xs above each value: {desc}.",
             f"The tallest stack is over {dec(m)}, with {xs_word(best)}.",
             f"So the mode is {dec(m)}. The mode is the value, not the number of Xs."]
    check = f"Check: no other stack is as tall as the {xs_word(best)} above {dec(m)}."
    letter = letter_num(q, m)
    mist = {}
    d = dict(pairs)
    for l, t in q["choices"].items():
        if l == letter:
            continue
        v = cval(t)
        if v is None:
            continue
        if v == best and v not in d:
            mist[l] = f"{best} is how many Xs the tallest stack has. The mode is the value under the stack, {dec(m)}."
        elif v in d:
            mist[l] = f"{dec(v)} has only {xs_word(d[v])}. {dec(m)} has {xs_word(best)}, which is more."
    return letter, steps, check, None, mist


def median_q(q, pairs):
    xs = expand(pairs)
    n = len(xs)
    med = median(xs)
    listing = lst(xs)
    steps = [f"Write each value as many times as it has Xs, in order: {listing}.", f"There are {n} values."]
    if n % 2:
        steps.append(f"The middle one is number {n // 2 + 1} in the list: {dec(med)}.")
        check = f"Check: {n // 2} values come before it and {n // 2} come after it."
    else:
        a, b = xs[n // 2 - 1], xs[n // 2]
        steps.append(f"The two middle values are numbers {n // 2} and {n // 2 + 1}: {dec(a)} and {dec(b)}. "
                     f"Add and divide by 2: {dec(a)} + {dec(b)} = {dec(a + b)}, and {dec(a + b)} divided by 2 = {dec(med)}.")
        k = n // 2 - 1
        check = f"Check: {plural(k, 'value')} {'comes' if k == 1 else 'come'} before the middle pair and {k} {'comes' if k == 1 else 'come'} after it."
    steps.append(f"So the median is {dec(med)}.")
    letter = letter_num(q, med)
    vals = [v for v, _ in pairs]
    tot = sum(xs)
    cands = [(Fr(tot, n), "mean", f"{dec(Fr(tot, n))} is the mean, not the median."),
             (median(vals), "mv", f"{dec(median(vals))} is the middle of the values on the number line. Each X counts, so list a value once for every X."),
             (min(xs), "min", f"{dec(min(xs))} is the least value, not the middle one."),
             (max(xs), "max", f"{dec(max(xs))} is the greatest value, not the middle one.")]
    if n % 2 == 0:
        a, b = xs[n // 2 - 1], xs[n // 2]
        cands.append((a, "lo", f"{dec(a)} is only one of the two middle values."))
        cands.append((b, "hi", f"{dec(b)} is only one of the two middle values."))
    return letter, steps, check, cands


def mean_q(q, pairs):
    prods = [(v, c, v * c) for v, c in pairs]
    ptxt = ", ".join(f"{dec(v)} x {c} = {dec(p)}" for v, c, p in prods)
    prun, ptot = running([p for _, _, p in prods])
    crun, ctot = running([c for _, c, _ in prods])
    mean = ptot / ctot
    steps = [f"Multiply each value by its number of Xs: {ptxt}.",
             f"Add those to get the total of all the values: {prun}.",
             f"Add the Xs to count the values: {crun}.",
             f"Divide the total by the count: {dec(ptot)} divided by {dec(ctot)} = {dec(mean)}.",
             f"So the mean is {dec(mean)}."]
    check = f"Check: {dec(mean)} x {dec(ctot)} = {dec(ptot)}, the total of all the values."
    letter = letter_num(q, mean)
    vals = [v for v, _ in pairs]
    xs = expand(pairs)
    best = max(c for _, c in pairs)
    tops = [v for v, c in pairs if c == best]
    cands = [(Fr(sum(vals), len(vals)), "lv", f"{dec(Fr(sum(vals), len(vals)))} is the mean of the values on the number line. That ignores how many Xs each value has."),
             (ptot, "t", f"{dec(ptot)} is the total of the values. You still need to divide by {dec(ctot)}."),
             (median(xs), "med", f"{dec(median(xs))} is the median, not the mean.")]
    if len(tops) == 1:
        cands.append((tops[0], "mode", f"{dec(tops[0])} is the mode (the tallest stack), not the mean."))
    cands.append((max(xs), "max", f"{dec(max(xs))} is the greatest value, not the mean."))
    cands.append((min(xs), "min", f"{dec(min(xs))} is the least value, not the mean."))
    return letter, steps, check, cands


def range_q(q, pairs):
    vals = [v for v, _ in pairs]
    hi, lo = max(vals), min(vals)
    steps = [f"Find the greatest value on the plot: {dec(hi)}. Find the least value: {dec(lo)}.",
             f"Subtract: {dec(hi)} - {dec(lo)} = {dec(hi - lo)}.",
             f"So the range is {dec(hi - lo)}."]
    check = f"Check: {dec(lo)} + {dec(hi - lo)} = {dec(hi)}, the greatest value."
    cands = [(hi, "hi", f"{dec(hi)} is the greatest value. The range is greatest minus least."),
             (lo, "lo", f"{dec(lo)} is the least value. The range is greatest minus least."),
             (hi + lo, "add", f"{dec(hi)} + {dec(lo)} = {dec(hi + lo)}. You added, but the range means subtract.")]
    return letter_num(q, hi - lo), steps, check, cands


def threshold(q, pairs):
    text = q["question"]
    m = re.search(r"MORE than (\d+)|AT LEAST (\d+)|(\d+) or higher|FEWER than (\d+)|at least (\d+)|fewer than (\d+)", text)
    if not m:
        raise Mismatch(f"{q['id']}: no threshold phrase")
    g = [x for x in m.groups() if x is not None][0]
    N = Fr(int(g))
    phrase = m.group(0).lower()
    if "more than" in phrase:
        pred = lambda v: v > N
        note = f"'more than {dec(N)}' means bigger than {dec(N)}. The value {dec(N)} itself is not included."
        boundary_incl = lambda v: v >= N
    elif "at least" in phrase or "or higher" in phrase:
        pred = lambda v: v >= N
        note = f"'{phrase}' means {dec(N)} or more. The value {dec(N)} itself is included."
        boundary_incl = lambda v: v > N
    else:
        pred = lambda v: v < N
        note = f"'fewer than {dec(N)}' means smaller than {dec(N)}. The value {dec(N)} itself is not included."
        boundary_incl = lambda v: v <= N
    sel = [(v, c) for v, c in pairs if pred(v)]
    rest = [(v, c) for v, c in pairs if not pred(v)]
    vs = " and ".join(dec(v) for v, _ in sel)
    cs = [c for _, c in sel]
    t = sum(cs)
    steps = [note,
             (f"The values that fit are {vs}." if len(sel) > 1 else f"The value that fits is {vs}.") + " Their Xs: " + ", ".join(f"{dec(v)} has {xs_word(c)}" for v, c in sel) + ".",
             f"Add those Xs: {' + '.join(str(c) for c in cs)} = {t}." if len(cs) > 1 else f"That one stack has {xs_word(cs[0])}, so the total is {t}.",
             f"So the answer is {t}."]
    check = (f"Check: {t} + {sum(c for _, c in rest)} = {sum(c for _, c in pairs)}. "
             "The Xs that fit plus the Xs that do not fit make all the Xs on the plot.")
    letter = letter_num(q, t)
    allx = sum(c for _, c in pairs)
    cands = []
    incl = sum(c for v, c in pairs if boundary_incl(v))
    if incl != t:
        if incl > t:
            cands.append((incl, "bd", f"{incl} counts the Xs over the value {dec(N)} as well, but {dec(N)} itself is not included."))
        else:
            cands.append((incl, "bd", f"{incl} leaves out the Xs over the value {dec(N)}, but {dec(N)} itself is included."))
    cands.append((allx - t, "comp", f"{allx - t} counts the Xs on the other side. Re-read the words in the question."))
    cands.append((allx, "all", f"{allx} is every X on the plot, not just the ones that fit."))
    cands.append((len(sel), "nv", f"{len(sel)} is how many different values fit. Add up their Xs instead."))
    for v, c in sel:
        cands.append((c, f"s{dec(v)}", f"{c} is only the {xs_word(c)} above {dec(v)}. Add the Xs of every value that fits."))
    for v, c in rest:
        if v == N:
            cands.append((c, f"b{dec(v)}", f"{c} is the number of Xs above {dec(v)}, which is the cut-off value itself, not what we want."))
    return letter, steps, check, cands


# ------------------------------------------------------------------ concept questions by hand
def concept(q, n):
    key = q["correctAnswer"]
    f = fin(q)
    C = {
        1: (["On a line plot, the numbers on the line are the data values.", "Each X sits above a value and stands for one piece of data.",
             "So each X is one data value."],
            "Check: a stack of 3 Xs above a value means that value was found 3 times, one X each time.",
            {"A": "An X is one data value, not ten.", "C": "The mean is a single number we calculate. It is not what an X shows.",
             "D": "The number line is the line the Xs sit above, not what an X stands for."}),
        3: (["The Xs show how many times each value appears.", "The tallest stack is the value with the most Xs.",
             "The value that appears most often is the mode, so 5 is the mode."],
            "Check: the stack of Xs above 5 has more Xs than any other stack.",
            {"A": "The mean is found by adding and dividing, not by looking for the tallest stack.",
             "B": "The range is the greatest value minus the least value, not a stack height.",
             "D": "The smallest value is the leftmost X, not the tallest stack."}),
        8: (["Look for a value that sits far away from the rest.", "The Xs are clustered at 3, 4 and 5, and there is a gap before the lone X at 12.",
             "A value far from the cluster, with a gap, is a possible outlier, so 12 is a possible outlier."],
            "Check: 12 is 7 away from the nearest cluster value 5, while the cluster values are only 1 apart.",
            {"A": "The mode is the value with the most Xs. The lone X at 12 has only one X.",
             "B": "The median is the middle value, which is in the cluster, not at 12.",
             "D": "The mean is a calculated number. The lone X is not called the mean."}),
        10: (["Count the Xs: 10 has 1, 11 has 5, 12 has 5, 13 has 1.", "The tallest stacks are at 11 and 12, which are in the middle.",
              "The shorter stacks are at the ends, so the data clusters in the middle around 11 and 12."],
             "Check: 5 + 5 = 10 of the 12 Xs are at 11 or 12.",
             {"A": "The stacks are not all the same height. The Xs bunch up at 11 and 12.",
              "C": "The value 10 has only 1 X. The tallest stacks are at 11 and 12.",
              "D": "There is no gap. Every value from 10 to 13 has at least one X."}),
        14: (["A taller stack means more Xs above that value.", "Each X is one data value, so more Xs means that value was found more times.",
              "So a tall stack means that value appears many times."],
             "Check: a stack of 5 Xs means the value appears 5 times.",
             {"B": "A short stack means a rare value. A tall stack is the opposite.",
              "C": "The range uses the greatest and least values, not stack height.",
              "D": "The smallest value is the leftmost X, not the tallest stack."}),
        18: (["Look for a value that sits far away from the rest.", "The Xs are clustered at 20, 21 and 22, with a gap before the lone X at 35.",
              "A value far from the cluster, with a gap, is a possible outlier, so 35 is a possible outlier."],
             "Check: 35 is 13 away from 22, while the cluster values are only 1 apart.",
             {"A": "The mean is a calculated number, not the name for a far-away X.",
              "B": "The median is the middle value, which is in the cluster, not at 35.",
              "D": "The mode is the value with the most Xs. The lone X at 35 has only one X."}),
        24: (["Count the Xs: 3 has 4, 4 has 4, 9 has 1. That is 9 values in all.",
              "Most Xs sit at 3 and 4. After a gap, there is one lone X at 9, so 9 is a likely outlier.",
              "List the values in order: 3, 3, 3, 3, 4, 4, 4, 4, 9. The middle (5th) value is 4, and the range is 9 - 3 = 6.",
              "So the data clusters at 3 and 4, with 9 a likely outlier."],
             "Check: 8 of the 9 values are 3 or 4, and only one value is far away.",
             {"A": "9 has only 1 X, while 3 and 4 have 4 each. The mode is the value with the most Xs.",
              "C": "The values run from 3 to 9, so the range is 9 - 3 = 6, not 0.",
              "D": "The middle (5th) value of the 9 is 4, not 9."}),
        33: (["The mode is the value that appears most often.", "On a dot plot, each stack of dots counts how many times a value appears.",
              "So the tallest stack of dots shows the most common value."],
             "Check: a stack of 5 dots means that value appears 5 times, more than a stack of 2.",
             {"A": "A gap shows a missing value, not the most common one.",
              "B": "The leftmost dot is the least value, not the most common one.",
              "D": "The rightmost dot is the greatest value, not the most common one."}),
        34: (["Count the Xs: 1 has 4, 2 has 4, 3 has 4, 4 has 4.", "Every stack is the same height.",
              "Data with all stacks equal is spread evenly, which is a uniform shape."],
             "Check: every value from 1 to 4 has the same number of Xs, 4.",
             {"A": "The data is not clustered at one value. Every value has 4 Xs.",
              "C": "There is no gap. Every value from 1 to 4 has Xs.",
              "D": "No value is far from the others, so there is no outlier."}),
        38: (["Count the Xs: 1 has 3, 2 has 3, 3 has 2, 5 has 1. There is no X at 4.",
              "The gap at 4 means nobody ate 4 slices.",
              "The lone X at 5 sits apart from the cluster at 1, 2 and 3, so 5 may be an outlier."],
             "Check: the values 1, 2 and 3 are next to each other, and 5 is 2 away from 3.",
             {"A": "5 has only 1 X. The modes are 1 and 2, which have 3 Xs each.",
              "C": "5 is the greatest value. The mean is pulled toward the cluster at 1, 2 and 3, so it is much less than 5.",
              "D": "The range is 5 - 1 = 4, not 1."}),
    }
    steps, check, mist = C[n]
    return result(steps + [f], check, mist)


CONCEPT = {1, 3, 8, 10, 14, 18, 24, 33, 34, 38}


def handler(q):
    n = int(q["id"].split("-q")[1])
    if n in CONCEPT:
        return concept(q, n)
    text = q["question"]
    pairs = pairs_of(text)
    if re.search(r"value (\d+) up to value (\d+)", text):
        m = re.search(r"value (\d+) up to value (\d+)", text)
        lo, hi = int(m.group(1)), int(m.group(2))
        pairs = [(Fr(lo), 1), (Fr(hi), 1)]
        kind = "range"
    elif re.search(r"MORE than|AT LEAST|or higher|FEWER than|at least \d|fewer than \d", text):
        kind = "thr"
    elif re.search(r"data values|people are there|in all", text):
        kind = "total"
    elif "mode" in text:
        kind = "mode"
    elif "median" in text:
        kind = "median"
    elif "mean" in text:
        kind = "mean"
    elif "range" in text:
        kind = "range"
    else:
        raise Mismatch(f"{q['id']}: cannot classify")
    mist_direct = None
    if kind == "mode":
        letter, steps, check, cands, mist_direct = mode(q, pairs)
    else:
        fn = {"total": total, "median": median_q, "mean": mean_q, "range": range_q, "thr": threshold}[kind]
        letter, steps, check, cands = fn(q, pairs)
    assert_key(q, letter)
    mist = mist_direct if mist_direct is not None else assign(q, cands)
    return result(steps, check, mist)
