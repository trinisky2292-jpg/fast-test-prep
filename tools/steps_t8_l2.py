"""Lesson 8-2 (mean, median, mode, range). Program-written: numbers are parsed from the question."""
import re
from fractions import Fraction as Fr

from steps_t8_common import (plural, Mismatch, assign, assert_key, cval, counts, dec, letter_for, letter_num, lst, median,
                             modes, result, running, times, key_text)

LIST_RE = re.compile(r"\d+(?:\.\d+)?(?:, (?:and )?\d+(?:\.\d+)?)+")


def parse_list(text, start=0):
    m = LIST_RE.search(text, start)
    return [Fr(x) for x in re.findall(r"\d+(?:\.\d+)?", m.group(0))]


def fin_num(q, text):
    return text


# ---------------------------------------------------------------- the four measures
def mean_steps(xs, q):
    run, total = running(xs)
    n = len(xs)
    m = total / n
    steps = [
        f"Add the values one at a time: {run}.",
        f"Count the values: there are {n}.",
        f"Divide the total by the count: {dec(total)} divided by {n} = {dec(m)}.",
        f"So the mean is {dec(m)}.",
    ]
    check = f"Check: {dec(m)} x {n} = {dec(total)}, which is the total."
    return m, steps, check


def median_steps(xs, q):
    s = sorted(xs)
    n = len(s)
    if s == list(xs):
        first = f"The values are already in order from least to greatest: {lst(s)}."
    else:
        first = f"Put the values in order from least to greatest: {lst(s)}."
    if n % 2:
        mid = s[n // 2]
        steps = [first,
                 f"There are {n} values, so the median is the middle one, number {n // 2 + 1} in the list: {dec(mid)}.",
                 f"So the median is {dec(mid)}."]
        check = f"Check: {n // 2} values come before {dec(mid)} and {n // 2} values come after it."
    else:
        a, b = s[n // 2 - 1], s[n // 2]
        mid = (a + b) / 2
        steps = [first,
                 f"There are {n} values, so the median is halfway between the two middle ones, numbers {n // 2} and {n // 2 + 1}: {dec(a)} and {dec(b)}.",
                 f"Add them and divide by 2: {dec(a)} + {dec(b)} = {dec(a + b)}, and {dec(a + b)} divided by 2 = {dec(mid)}.",
                 f"So the median is {dec(mid)}."]
        k = n // 2 - 1
        check = (f"Check: {plural(k, 'value')} {'comes' if k == 1 else 'come'} before the two middle values and {k} {'comes' if k == 1 else 'come'} after them.")
    return mid, steps, check


def mode_steps(xs, q):
    c = counts(xs)
    ks = sorted(c)
    counted = ", ".join(f"{dec(k)} appears {times(c[k])}" for k in ks)
    md = modes(xs)
    if not md:
        steps = [f"Count how many times each value appears: {counted}.",
                 "Every value appears only 1 time. No value repeats.",
                 "So there is no mode."]
        check = "Check: look down the list again. No number shows up twice."
        return None, steps, check
    m = md[0]
    steps = [f"Count how many times each value appears: {counted}.",
             f"The value that appears most often is {dec(m)}, which appears {times(c[m])}.",
             f"So the mode is {dec(m)}."]
    check = f"Check: count the {dec(m)}s in the list again. There are {c[m]}, more than any other value."
    return m, steps, check


def range_steps(xs, q):
    hi, lo = max(xs), min(xs)
    r = hi - lo
    steps = [f"Find the greatest value: {dec(hi)}. Find the least value: {dec(lo)}.",
             f"Subtract: {dec(hi)} - {dec(lo)} = {dec(r)}.",
             f"So the range is {dec(r)}."]
    check = f"Check: {dec(lo)} + {dec(r)} = {dec(hi)}, the greatest value."
    return r, steps, check


# ---------------------------------------------------------------- wrong-choice candidates
def cands_mean(xs):
    n = len(xs)
    total = sum(xs)
    s = sorted(xs)
    c = [(total, "t", f"{dec(total)} is the total of the values. You still need to divide by {n}."),
         (median(xs), "med", f"{dec(median(xs))} is the middle value, the median, not the mean."),
         (max(xs), "max", f"{dec(max(xs))} is the greatest value. The mean is the total divided by the count."),
         (min(xs), "min", f"{dec(min(xs))} is the least value. The mean is the total divided by the count."),
         (max(xs) - min(xs), "rng", f"{dec(max(xs) - min(xs))} is the range (greatest minus least), not the mean."),
         (total / (n - 1), "n-1", f"You divided the total by {n - 1}, but there are {n} values."),
         (total / (n + 1), "n+1", f"You divided the total by {n + 1}, but there are {n} values.")]
    md = modes(xs)
    if len(md) == 1:
        c.append((md[0], "mode", f"{dec(md[0])} is the value that appears most often (the mode), not the mean."))
    if n % 2:
        um = list(xs)[n // 2]
        if um != median(xs):
            c.append((um, "unord", f"{dec(um)} is the middle number of the list as written. The mean is the total divided by the count."))
    return c


def cands_median(xs):
    n = len(xs)
    s = sorted(xs)
    total = sum(xs)
    c = [(total / n, "mean", f"{dec(total / n)} is the mean (total divided by count), not the median."),
         (max(xs), "max", f"{dec(max(xs))} is the greatest value, not the middle one."),
         (min(xs), "min", f"{dec(min(xs))} is the least value, not the middle one."),
         (max(xs) - min(xs), "rng", f"{dec(max(xs) - min(xs))} is the range, not the median.")]
    md = modes(xs)
    if len(md) == 1:
        c.append((md[0], "mode", f"{dec(md[0])} is the value that appears most often (the mode), not the median."))
    if n % 2:
        if list(xs)[n // 2] != s[n // 2]:
            um = list(xs)[n // 2]
            c.append((um, "unord", f"{dec(um)} is the middle number of the list as written. Put the values in order first."))
    else:
        a, b = s[n // 2 - 1], s[n // 2]
        c.append((a, "low", f"{dec(a)} is only one of the two middle values. With an even count, find the number halfway between them."))
        c.append((b, "up", f"{dec(b)} is only one of the two middle values. With an even count, find the number halfway between them."))
        c.append((a + b, "sum", f"{dec(a + b)} is the two middle values added together. Divide by 2 to find the number halfway between them."))
    return c


def cands_mode(xs):
    n = len(xs)
    c = counts(xs)
    total = sum(xs)
    md = modes(xs)
    tail = "not the one that appears most often" if md else "not a mode, because no value repeats"
    out = [(median(xs), "med", f"{dec(median(xs))} is the middle value (the median), {tail}."),
           (Fr(total, n), "mean", f"{dec(Fr(total, n))} is the mean, {tail}."),
           (max(xs), "max", f"{dec(max(xs))} is the greatest value, {tail}."),
           (min(xs), "min", f"{dec(min(xs))} is the least value, {tail}."),
           (max(xs) - min(xs), "rng", f"{dec(max(xs) - min(xs))} is the range, not the mode.")]
    if md:
        out.append((c[md[0]], "cnt", f"{c[md[0]]} is how many times {dec(md[0])} appears. The mode is the value itself, {dec(md[0])}."))
    return out


def merge_mean_median(v, msgs):
    if len(msgs) == 2 and any("the median" in m for m in msgs) and any("is the mean" in m for m in msgs):
        return f"{dec(v)} is both the mean and the median of the data. The mode is about repeats, and no value repeats."
    return None


def cands_range(xs):
    n = len(xs)
    hi, lo = max(xs), min(xs)
    if hi == lo:
        out = [(hi, "same", f"{dec(hi)} is the value itself. Every value is the same, so greatest minus least is 0.")]
    else:
        out = [(hi, "max", f"{dec(hi)} is the greatest value. The range is greatest minus least."),
               (lo, "min", f"{dec(lo)} is the least value. The range is greatest minus least."),
               (hi + lo, "add", f"{dec(hi)} + {dec(lo)} = {dec(hi + lo)}. You added, but the range means subtract: greatest minus least.")]
    out += [(Fr(sum(xs), n), "mean", f"{dec(Fr(sum(xs), n))} is the mean, not the range."),
            (median(xs), "med", f"{dec(median(xs))} is the median, not the range."),
            (sum(xs), "sum", f"{dec(sum(xs))} is the total of all the values. The range is greatest minus least."),
            (n, "cnt", f"{n} is how many values there are. The range is greatest minus least.")]
    return out


def present_fallback(q, xs, mist, target_mode_msg):
    """For a mode question: a wrong choice that is a value in the list gets a count note if nothing else matched."""
    c = counts(xs)
    md = modes(xs)
    for l, t in q["choices"].items():
        if l == q["correctAnswer"] or l in mist:
            continue
        v = cval(t)
        if v is not None and v in c and md:
            mist[l] = f"{dec(v)} appears only {times(c[v])}. {dec(md[0])} appears {times(c[md[0]])}, which is more."
    return mist


# ---------------------------------------------------------------- simple one-measure questions
def simple(q):
    text = q["question"]
    if ":" in text:
        xs = parse_list(text, text.index(":"))
    else:
        xs = parse_list(text)
    meas = re.search(r"\b(mean|median|mode|range)\b", text).group(1)
    if meas == "mean":
        v, steps, check = mean_steps(xs, q)
        cands = cands_mean(xs)
    elif meas == "median":
        v, steps, check = median_steps(xs, q)
        cands = cands_median(xs)
    elif meas == "range":
        v, steps, check = range_steps(xs, q)
        cands = cands_range(xs)
    else:
        v, steps, check = mode_steps(xs, q)
        cands = cands_mode(xs)
    if v is None:
        letter = letter_for(q, lambda t: t.strip().lower() == "no mode", "no mode")
    else:
        letter = letter_num(q, v)
    assert_key(q, letter)
    mist = assign(q, cands, merge_mean_median if meas == "mode" else None)
    if meas == "mode":
        mist = present_fallback(q, xs, mist, None)
        if v is not None:
            for l, t in q["choices"].items():
                if t.strip().lower() == "no mode" and l != letter:
                    mist[l] = f"{dec(v)} appears {times(counts(xs)[v])}, so some value does repeat and there is a mode."
    if meas == "mean" and len(set(xs)) == 1:
        pass
    # shared-value merge: mean and median can coincide (rare); nothing extra
    return result(steps, check, mist)


# ---------------------------------------------------------------- special families
def sum_from_mean(q):
    text = q["question"]
    m = re.search(r"mean of (\d+) numbers is (\d+)", text)
    n, mean = int(m.group(1)), int(m.group(2))
    total = mean * n
    steps = [f"The mean is the total divided by the count. So the total is the mean times the count.",
             f"Multiply: {mean} x {n} = {total}.",
             f"So the sum of the {n} numbers is {total}."]
    check = f"Check: {total} divided by {n} = {mean}, the mean we started with."
    assert_key(q, letter_num(q, total))
    mist = assign(q, [(mean, "m", f"{mean} is the mean itself. The sum is the mean times the count."),
                      (mean + n, "a", f"{mean} + {n} = {mean + n}. You added, but the sum is the mean times the count."),
                      (n, "c", f"{n} is just how many numbers there are, not their sum.")])
    return result(steps, check, mist)


def missing_value(q):
    text = q["question"]
    m = re.search(r"(?:are|is) ((?:\d+, )+(?:and )?\d+)\.", text.replace("The mean of four numbers is 20. ", ""))
    known = [int(x) for x in re.findall(r"\d+", m.group(1))]
    if "exactly" in text:
        target = int(re.search(r"exactly (\d+)", text).group(1))
    else:
        target = int(re.search(r"mean of four numbers is (\d+)", text).group(1))
    n = len(known) + 1
    need = target * n
    run, tot = running(known)
    ans = need - tot
    steps = [f"There will be {n} numbers with a mean of {target}, so the total must be {target} x {n} = {need}.",
             f"Add the numbers we know: {run}.",
             f"Subtract: {need} - {tot} = {ans}.",
             f"So the missing number is {ans}."]
    check = f"Check: {tot} + {ans} = {need}, and {need} divided by {n} = {target}."
    assert_key(q, letter_num(q, ans))
    mist = assign(q, [(target, "t", f"{target} is the mean we want. The missing number has to bring the total up to {need}."),
                      (need, "n", f"{need} is the total needed for all {n} numbers. Subtract the {tot} we already have."),
                      (Fr(tot, len(known)), "cm", f"{dec(Fr(tot, len(known)))} is the mean of the numbers we know, not the missing number.")])
    return result(steps, check, mist)


def add_to_mean(q):
    text = q["question"]
    words = {"Three": 3, "Four": 4, "Five": 5, "Six": 6}
    n = words[re.match(r"(\w+) numbers", text).group(1)]
    old_mean = int(re.search(r"mean of (\d+)", text).group(1))
    added = int(re.search(r"number, (\d+), is added", text).group(1))
    old_total = old_mean * n
    new_total = old_total + added
    new_mean = Fr(new_total, n + 1)
    steps = [f"The old total is the mean times the count: {old_mean} x {n} = {old_total}.",
             f"Add the new number: {old_total} + {added} = {new_total}. Now there are {n + 1} numbers.",
             f"Divide: {new_total} divided by {n + 1} = {dec(new_mean)}.",
             f"So the new mean is {dec(new_mean)}."]
    check = f"Check: {dec(new_mean)} x {n + 1} = {new_total}, the new total."
    assert_key(q, letter_num(q, new_mean))
    mist = assign(q, [(old_mean, "o", f"{old_mean} is the old mean. Adding {added} changes the total, so the mean changes too."),
                      (Fr(old_mean + added, 2), "avg", f"You averaged the old mean and the new number: ({old_mean} + {added}) divided by 2 = {dec(Fr(old_mean + added, 2))}. The old mean stands for {n} numbers, so it counts {n} times, not once."),
                      (old_mean + added, "add", f"{old_mean} + {added} = {old_mean + added} just adds the old mean and the new number. It is not a mean.")])
    return result(steps, check, mist)


def statements(q, xs, claims):
    """claims: letter -> list of (measure, value). Hand-listed claims, truth computed here."""
    s = sorted(xs)
    c = counts(xs)
    n = len(xs)
    md = modes(xs)
    actual = {"mean": Fr(sum(xs), n), "median": median(xs), "range": max(xs) - min(xs), "mode": md[0] if len(md) == 1 else None}
    true_letters = [l for l, cl in claims.items() if all(actual[m] == Fr(v) for m, v in cl)]
    if len(true_letters) != 1:
        raise Mismatch(f"{q['id']}: {len(true_letters)} true statements computed")
    assert_key(q, true_letters[0])
    run, total = running(s)
    steps = [f"Put the values in order: {lst(s)}. There are {n} values.",
             f"Mean: add the values in order: {run}. Then {dec(total)} divided by {n} = {dec(actual['mean'])}.",
             (f"Median: " + (f"the middle value is {dec(actual['median'])}." if n % 2 else
                              f"the two middle values are {dec(s[n // 2 - 1])} and {dec(s[n // 2])}, so ({dec(s[n // 2 - 1])} + {dec(s[n // 2])}) divided by 2 = {dec(actual['median'])}.")),
             f"Mode: {dec(actual['mode'])} appears {times(c[actual['mode']])}, more than any other value. Range: {dec(max(xs))} - {dec(min(xs))} = {dec(actual['range'])}.",
             ]
    # verdicts for wrong choices
    mist = {}
    names = {"mean": "mean", "median": "median", "range": "range", "mode": "mode"}
    for l, cl in claims.items():
        if l == true_letters[0]:
            continue
        bad = [(m, v) for m, v in cl if actual[m] != Fr(v)]
        m, v = bad[0]
        mist[l] = f"This says the {names[m]} is {dec(Fr(v))}, but the {names[m]} is {dec(actual[m])}."
    steps.append(f"Compare with each choice. The only true statement is choice {true_letters[0]}: "
                 + ", ".join(f"{m} {dec(actual[m])}" for m, v in claims[true_letters[0]]) + ".")
    steps.append(f"So the answer is {true_letters[0]}: {key_text(q)}")
    check = "Check: say each statement out loud and compare it with the numbers above. Only one matches all the way through."
    return result(steps, check, mist)


def stmt_q9(q):
    xs = parse_list(q["question"])
    return statements(q, xs, {"A": [("mode", 21)], "B": [("range", 18)], "C": [("mode", 18), ("range", 9)], "D": [("mean", 18)]})


def stmt_q24(q):
    xs = parse_list(q["question"])
    return statements(q, xs, {"A": [("mode", 4)], "B": [("median", 9), ("mode", 9)], "C": [("range", 5)], "D": [("mean", 14)]})


def stmt_q29(q):
    xs = parse_list(q["question"])
    return statements(q, xs, {"A": [("mean", 10), ("median", Fr(19, 2)), ("mode", 8)],
                              "B": [("mean", 8), ("median", 8), ("mode", 8)],
                              "C": [("mean", 10), ("median", 11), ("mode", 8)],
                              "D": [("mean", 9), ("median", Fr(19, 2)), ("mode", 11)]})


def no_mode_set(q):
    """Which data set has NO mode?"""
    sets = {}
    for l, t in q["choices"].items():
        sets[l] = [Fr(x) for x in re.findall(r"\d+", t)]
    nomode = [l for l, xs in sets.items() if not modes(xs)]
    if len(nomode) != 1:
        raise Mismatch(f"{q['id']}: {len(nomode)} sets without a mode")
    assert_key(q, nomode[0])
    descs = {}
    for l, xs in sets.items():
        c = counts(xs)
        reps = sorted(k for k, v in c.items() if v > 1)
        descs[l] = " and ".join(f"{dec(k)} appears {times(c[k])}" for k in reps) if reps else "no value repeats"
    steps = ["A set has no mode when no value appears more than once. Count the repeats in each choice.",
             " ".join(f"Choice {l} ({lst(sets[l])}): {descs[l]}." for l in "ABCD"),
             f"Only choice {nomode[0]} has no repeated value, so it has no mode.",
             f"So the answer is {nomode[0]}: {key_text(q)}"]
    mist = {l: f"In the set ({lst(sets[l])}), {descs[l]}, so this set does have a mode." for l in sets if l != nomode[0]}
    check = f"Check: in {lst(sets[nomode[0]])} every value appears once."
    return result(steps, check, mist)


def compare_27(q):
    xs = parse_list(q["question"])
    mean = Fr(sum(xs), len(xs))
    med = median(xs)
    run, total = running(xs)
    letter = letter_for(q, lambda t: "equal" in t.lower(), "equal") if mean == med else None
    if letter is None:
        raise Mismatch(f"{q['id']}: mean {mean} and median {med} differ")
    assert_key(q, letter)
    steps = [f"Mean: add the values, {run}. Then {dec(total)} divided by {len(xs)} = {dec(mean)}.",
             f"Median: the values {lst(xs)} are in order, so the middle one is {dec(med)}.",
             f"The mean is {dec(mean)} and the median is {dec(med)}. They are equal.",
             f"So the answer is {letter}: {key_text(q)}"]
    check = f"Check: the values are evenly spaced, so the mean and the middle value land on the same number, {dec(mean)}."
    mist = {}
    for l, t in q["choices"].items():
        if l == letter:
            continue
        if "mean is greater" in t.lower():
            mist[l] = f"The mean is {dec(mean)}, the same as the median {dec(med)}, so it is not greater."
        elif "median is greater" in t.lower():
            mist[l] = f"The median is {dec(med)}, the same as the mean {dec(mean)}, so it is not greater."
        elif "no median" in t.lower():
            mist[l] = f"Every data set has a median. Here it is {dec(med)}."
    return result(steps, check, mist)


def compare_39(q):
    xs = parse_list(q["question"])
    mean = Fr(sum(xs), len(xs))
    med = median(xs)
    md = modes(xs)[0]
    run, total = running(xs)
    vals = {"mean": mean, "median": med, "mode": md}
    top = max(vals, key=lambda k: vals[k])
    if sorted(vals.values()).count(vals[top]) > 1:
        raise Mismatch(f"{q['id']}: tie for largest")
    letter = letter_for(q, lambda t: t.strip().lower() == top, top)
    assert_key(q, letter)
    s = sorted(xs)
    n = len(xs)
    steps = [f"Mean: add the values, {run}. Then {dec(total)} divided by {n} = {dec(mean)}.",
             f"Median: the two middle values are {dec(s[n // 2 - 1])} and {dec(s[n // 2])}. Add them and divide by 2: {dec(s[n // 2 - 1] + s[n // 2])} divided by 2 = {dec(med)}.",
             f"Mode: {dec(md)} appears {times(counts(xs)[md])}, more than any other value, so the mode is {dec(md)}.",
             f"Compare: mean {dec(mean)}, median {dec(med)}, mode {dec(md)}. The largest is the mode.",
             f"So the answer is {letter}: {key_text(q)}"]
    check = f"Check: {dec(md)} is bigger than {dec(med)}, and {dec(med)} is bigger than {dec(mean)}."
    mist = {}
    for l, t in q["choices"].items():
        if l == letter:
            continue
        k = t.strip().lower()
        if k in vals:
            mist[l] = f"The {k} is {dec(vals[k])}, which is smaller than the mode {dec(md)}."
        elif "equal" in k:
            mist[l] = f"The three are not equal: {dec(mean)}, {dec(med)} and {dec(md)}."
    return result(steps, check, mist)


def handler(q):
    n = int(q["id"].split("-q")[1])
    if n in (6, 21, 36):
        return sum_from_mean(q)
    if n in (10, 28, 30):
        return missing_value(q)
    if n == 9:
        return stmt_q9(q)
    if n == 24:
        return stmt_q24(q)
    if n == 29:
        return stmt_q29(q)
    if n == 20:
        return no_mode_set(q)
    if n == 27:
        return compare_27(q)
    if n == 39:
        return compare_39(q)
    if n == 40:
        return add_to_mean(q)
    return simple(q)
