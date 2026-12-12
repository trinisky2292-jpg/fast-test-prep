"""Lesson 8-6 (how changes to the data change mean, median, mode and range).
Program-written where the question gives a data set (computed, answer asserted against the key);
the pure concept questions are written by hand."""
import re
from fractions import Fraction as Fr

from steps_t8_common import (Mismatch, assert_key, assign, cval, counts, dec, letter_for, letter_num, lst, median,
                             modes, plural, result, running, times, key_text)
from steps_t8_l2 import median_steps

LIST_RE = re.compile(r"\d+(?:, \d+){2,}")


def data_of(text):
    return [Fr(x) for x in LIST_RE.search(text).group(0).split(", ")]


def fin(q):
    return f"So the answer is {q['correctAnswer']}: {key_text(q)}"


def mean_of(xs):
    return Fr(sum(xs), len(xs))


def last_num(t):
    nums = re.findall(r"\d+(?:\.\d+)?", t)
    return Fr(nums[-1]) if nums else None


def direction(old, new):
    return "increases" if new > old else "decreases" if new < old else "stays"


def dir_pick(q, old, new, what):
    """Choice that has the right direction word and (if it names numbers) ends in the new value."""
    d = direction(old, new)

    def pred(t):
        tl = t.lower()
        if d == "increases" and not ("increase" in tl or "rises" in tl):
            return False
        if d == "decreases" and not ("decrease" in tl or "drops" in tl):
            return False
        if d == "stays" and "stays" not in tl:
            return False
        ln = last_num(t)
        return ln is None or ln == new
    return letter_for(q, pred, f"{what} {d}")


def dir_notes(q, letter, old, new, name, why):
    """Notes for wrong choices that state a direction or a number: only true statements, no guessing."""
    out = {}
    d = direction(old, new)
    for l, t in q["choices"].items():
        if l == letter:
            continue
        tl = t.lower()
        wrong_dir = ((("increase" in tl or "rises" in tl) and d != "increases")
                     or (("decrease" in tl or "drops" in tl) and d != "decreases")
                     or ("stays" in tl and d != "stays"))
        if wrong_dir:
            out[l] = f"The {name} {d if d != 'stays' else 'does not change'}: {why}"
        elif d != "stays" and "stays" not in tl and ("increase" in tl or "decrease" in tl or "rises" in tl or "drops" in tl):
            out[l] = f"The direction is right but the number is not: the new {name} is {dec(new)}."
    return out


# ---------------------------------------------------------------- add a value
def add_value(q, n):
    text = q["question"]
    xs = data_of(text)
    if n == 20:
        v = Fr(int(re.search(r"add another (\d+)", text).group(1)))
    elif n == 36:
        v = Fr(int(re.search(r"add a (\d+)", text).group(1)))
    elif n == 28:
        xs = [Fr(x) for x in re.search(r"sales are ((?:\d+, )+\d+)", text).group(1).split(", ")]
        v = Fr(int(re.search(r"sales = (\d+) is added", text).group(1)))
    else:
        v = Fr(int(re.search(r"add the value (\d+)", text).group(1)))
    new = xs + [v]
    if n in (7, 18, 34):
        old_med = median(xs)
        newmed, msteps, mcheck = median_steps(new, q)
        steps = [f"The new data set has {len(new)} values: {lst(xs)} and the new value {dec(v)}."] + msteps
        letter = letter_num(q, newmed)
        assert_key(q, letter)
        s = sorted(new)
        c = [(old_med, "old", f"{dec(old_med)} is the old median. Adding a value changes how many values there are, so the middle moves."),
             (v, "new", f"{dec(v)} is the new value itself, not the middle of the data."),
             (Fr(sum(new), len(new)), "mean", f"{dec(Fr(sum(new), len(new)))} is the mean of the new data, not the median.")]
        a, b = s[len(s) // 2 - 1], s[len(s) // 2]
        c += [(a, "lo", f"{dec(a)} is only one of the two middle values. Find the number halfway between them."),
              (b, "hi", f"{dec(b)} is only one of the two middle values. Find the number halfway between them.")]
        return result(steps, mcheck, assign(q, c))
    # mean questions
    run, tot = running(xs)
    old_mean = Fr(tot, len(xs))
    nt = tot + v
    nm = nt / len(new)
    steps = [f"Old total: {run}." if len(xs) > 1 else f"Old total: {dec(tot)}.",
             f"Add the new value: {dec(tot)} + {dec(v)} = {dec(nt)}.",
             f"Now there are {len(new)} values. Divide: {dec(nt)} divided by {len(new)} = {dec(nm)}.",
             ]
    check = f"Check: {dec(nm)} x {len(new)} = {dec(nt)}, the new total."
    if n == 28:
        steps.append(f"The old mean was {dec(old_mean)} ({dec(tot)} divided by {len(xs)}), so the mean went from {dec(old_mean)} down to {dec(nm)}.")
        letter = dir_pick(q, old_mean, nm, "mean")
        assert_key(q, letter)
        steps.append(fin(q))
        mist = {}
        for l, t in q["choices"].items():
            if l == letter:
                continue
            tl = t.lower()
            if "increases" in tl:
                mist[l] = f"The new mean {dec(nm)} is less than the old mean {dec(old_mean)}, so it did not increase. A very small value pulls the mean down."
            elif "same" in tl:
                mist[l] = f"The mean changed from {dec(old_mean)} to {dec(nm)}, so it did not stay the same."
            elif "becomes 0" in tl:
                mist[l] = f"The 0 is the new value. The new mean is {dec(nm)}, not 0."
        return result(steps, check, mist)
    steps.append(f"So the new mean is {dec(nm)}." if n not in (20, 36) else
                 f"The old mean was {dec(old_mean)} and the new mean is {dec(nm)}, so the mean stays {dec(nm)}.")
    letter = letter_num(q, nm)
    assert_key(q, letter)
    c = [(old_mean, "old", f"{dec(old_mean)} is the old mean. Adding {dec(v)} changes the total and the count, so check the new mean."),
         (nt, "tot", f"{dec(nt)} is the new total. You still need to divide by {len(new)}."),
         (Fr(old_mean + v, 2), "avg", f"You averaged the old mean and the new value: ({dec(old_mean)} + {dec(v)}) divided by 2 = {dec(Fr(old_mean + v, 2))}. The old mean stands for {len(xs)} values, not 1.")]
    if old_mean == nm:
        c = [(nt, "tot", f"{dec(nt)} is the new total. You still need to divide by {len(new)}.")]
    return result(steps, check, assign(q, c))


# ---------------------------------------------------------------- remove a value
def remove_value(q, n):
    text = q["question"]
    xs = data_of(text)
    rv = Fr(int(re.search(r"remove the (\d+)", text).group(1))) if n in (6, 17) else Fr(int(re.search(r"value (\d+) is removed", text).group(1)))
    rest = list(xs)
    rest.remove(rv)
    if n == 29:
        newmed, msteps, mcheck = median_steps(rest, q)
        steps = [f"Take out {dec(rv)}. The new data set is {lst(rest)}, with {len(rest)} values."] + msteps
        letter = letter_num(q, newmed)
        assert_key(q, letter)
        s = sorted(rest)
        a, b = s[len(s) // 2 - 1], s[len(s) // 2]
        c = [(median(xs), "old", f"{dec(median(xs))} is the old median. Taking out a value changes how many values there are, so the middle moves."),
             (a, "lo", f"{dec(a)} is only one of the two middle values. Find the number halfway between them."),
             (b, "hi", f"{dec(b)} is only one of the two middle values. Find the number halfway between them.")]
        return result(steps, mcheck, assign(q, c))
    run, tot = running(xs)
    old = Fr(tot, len(xs))
    nt = tot - rv
    nm = nt / len(rest)
    steps = [f"Old total: {run}. Old mean: {dec(tot)} divided by {len(xs)} = {dec(old)}.",
             f"Take out {dec(rv)}: {dec(tot)} - {dec(rv)} = {dec(nt)}. Now there are {len(rest)} values.",
             f"New mean: {dec(nt)} divided by {len(rest)} = {dec(nm)}.",
             f"The mean {'went up' if nm > old else 'went down'} from {dec(old)} to {dec(nm)}.",
             fin(q)]
    check = f"Check: {dec(nm)} x {len(rest)} = {dec(nt)}, the new total."
    letter = dir_pick(q, old, nm, "mean")
    assert_key(q, letter)
    why = (f"taking out {dec(rv)}, which is {'above' if rv > old else 'below'} the old mean {dec(old)}, pulls the mean "
           f"{'down' if rv > old else 'up'}.")
    mist = dir_notes(q, letter, old, nm, "mean", why)
    return result(steps, check, mist)


# ---------------------------------------------------------------- change one value
def change_value(q, n):
    text = q["question"]
    xs = data_of(text)
    if n == 27:
        a, b = xs[0], Fr(int(re.search(r"changed to (\d+)", text).group(1)))
        m = None
    elif n == 30:
        m = re.search(r"one (\d+) should have been (\d+)", text)
    elif n == 9:
        m = re.search(r"One value of (\d+) is changed to (\d+)", text)
    else:
        m = re.search(r"[Tt]he (\d+) is changed to (\d+)", text)
    if m is not None:
        a, b = Fr(int(m.group(1))), Fr(int(m.group(2)))
    new = list(xs)
    new[new.index(a)] = b
    if n in (9, 30):
        run, tot = running(xs)
        nt = tot - a + b
        nm = nt / len(xs)
        steps = [f"Old total: {run}.",
                 f"Change {dec(a)} to {dec(b)}: {dec(tot)} - {dec(a)} + {dec(b)} = {dec(nt)}. There are still {len(xs)} values.",
                 f"Divide: {dec(nt)} divided by {len(xs)} = {dec(nm)}.",
                 f"So the new mean is {dec(nm)}."]
        check = f"Check: {dec(nm)} x {len(xs)} = {dec(nt)}, the new total."
        letter = letter_num(q, nm)
        assert_key(q, letter)
        old = Fr(tot, len(xs))
        c = [(old, "old", f"{dec(old)} is the old mean. Changing a value to {dec(b)} changes the total, so the mean changes too."),
             (b, "b", f"{dec(b)} is the new value itself, not the new mean."),
             (nt, "tot", f"{dec(nt)} is the new total. You still need to divide by {len(xs)}.")]
        return result(steps, check, assign(q, c))
    if n == 27:
        hi, lo = max(new), min(new)
        steps = [f"The new data is {lst(new)}.",
                 f"The greatest value is {dec(hi)} and the least is {dec(lo)}.",
                 f"Subtract: {dec(hi)} - {dec(lo)} = {dec(hi - lo)}.",
                 f"So the new range is {dec(hi - lo)}."]
        check = f"Check: {dec(lo)} + {dec(hi - lo)} = {dec(hi)}, the greatest value."
        letter = letter_num(q, hi - lo)
        assert_key(q, letter)
        c = [(max(xs) - min(xs), "old", f"{dec(max(xs) - min(xs))} is the old range. Changing one value to {dec(b)} spreads the data out."),
             (lo, "lo", f"{dec(lo)} is the least value, not the range."),
             (hi, "hi", f"{dec(hi)} is the greatest value. The range is greatest minus least.")]
        return result(steps, check, assign(q, c))
    if n == 37:
        old_r = max(xs) - min(xs)
        nr = max(new) - min(new)
        steps = [f"Old range: {dec(max(xs))} - {dec(min(xs))} = {dec(old_r)}.",
                 f"Change {dec(a)} to {dec(b)}. The new data is {lst(new)}.",
                 f"New range: {dec(max(new))} - {dec(min(new))} = {dec(nr)}.",
                 f"The range went up from {dec(old_r)} to {dec(nr)}.",
                 fin(q)]
        check = f"Check: {dec(min(new))} + {dec(nr)} = {dec(max(new))}, the new greatest value."
        letter = dir_pick(q, old_r, nr, "range")
        assert_key(q, letter)
        mist = {}
        for l, t in q["choices"].items():
            if l == letter:
                continue
            tl = t.lower()
            if "stays" in tl:
                mist[l] = f"The greatest value changed from {dec(a)} to {dec(b)}, so the range changed: it is now {dec(nr)}."
            elif "decreases" in tl:
                mist[l] = f"A bigger greatest value makes the range bigger, not smaller."
            elif "becomes" in tl and cval(t) == b:
                mist[l] = f"{dec(b)} is the new greatest value, not the range. The range is greatest minus least."
        return result(steps, check, mist)
    # n in (23, 40): mean and median statements
    om, nm_ = mean_of(xs), mean_of(new)
    omd, nmd = median(xs), median(new)
    run, tot = running(xs)
    nt = tot - a + b
    steps = [f"Old total: {run}. Change {dec(a)} to {dec(b)}: {dec(tot)} - {dec(a)} + {dec(b)} = {dec(nt)}.",
             f"New mean: {dec(nt)} divided by {len(xs)} = {dec(nm_)}. The old mean was {dec(om)}.",
             f"New data in order: {lst(sorted(new))}. The middle value is {dec(nmd)}. The old median was {dec(omd)}.",
             f"The mean went from {dec(om)} to {dec(nm_)}, but the median stayed at {dec(nmd)}, because the middle value did not move."]
    assert nm_ != om and nmd == omd
    # the true statement is the one saying: mean rises to nm_ and median stays
    pat = rf"mean rises to {dec(nm_)} (?:but|and) the median stays {dec(nmd)}"
    letter = letter_for(q, lambda t: bool(re.search(pat, t)), "mean up, median same")
    assert_key(q, letter)
    steps.append(fin(q))
    check = f"Check: only the {dec(a)} changed, and it was the biggest value, so the middle value stays and the total goes up."
    mist = {}
    for l, t in q["choices"].items():
        if l == letter:
            continue
        tl = t.lower()
        if "mean stays" in tl or "neither changes" in tl:
            mist[l] = f"The mean did change: the total went from {dec(tot)} to {dec(nt)}, so the mean is now {dec(nm_)}."
        elif "median jumps" in tl or "median rise" in tl or "median rises" in tl or "median become" in tl or "both the mean and median" in tl:
            mist[l] = f"The median did not change. The middle value of {lst(sorted(new))} is still {dec(nmd)}."
    return result(steps, check, mist)


# ---------------------------------------------------------------- modes
def mode_change(q, n):
    text = q["question"]
    xs = data_of(text)
    c0 = counts(xs)
    if n in (4, 14):
        v = Fr(int(re.search(r"add another (\d+)", text).group(1)))
        new = xs + [v]
    else:  # 21: remove one 6
        v = Fr(int(re.search(r"remove one (\d+)", text).group(1)))
        new = list(xs)
        new.remove(v)
    cn = counts(new)
    md = modes(new)
    counted = ", ".join(f"{dec(k)} appears {times(cn[k])}" for k in sorted(cn))
    if len(md) == 2:
        steps = [f"The new data is {lst(new)}.", f"Count each value: {counted}.",
                 f"{dec(md[0])} and {dec(md[1])} both appear {times(cn[md[0]])}, more than any other value.",
                 f"So there are two modes: {dec(md[0])} and {dec(md[1])}."]
        check = f"Check: the other values appear only {times(min(cn.values()))} each, so only {dec(md[0])} and {dec(md[1])} tie for most."
        letter = letter_for(q, lambda t: "two modes" in t.lower(), "two modes")
        assert_key(q, letter)
        mist = {}
        for l, t in q["choices"].items():
            if l == letter:
                continue
            vv = cval(t)
            if vv in cn:
                if vv in md:
                    other = [m for m in md if m != vv][0]
                    mist[l] = f"{dec(vv)} is a mode, but {dec(other)} now appears {times(cn[other])} too. When two values tie, both are modes."
                else:
                    mist[l] = f"{dec(vv)} appears only {times(cn[vv])}, fewer than {dec(md[0])} and {dec(md[1])}."
        return result(steps, check, mist)
    if not md:
        steps = [f"The new data is {lst(new)}.", f"Count each value: {counted}.",
                 "Every value appears only 1 time. No value repeats.", "So there is no mode."]
        check = "Check: look down the new list. No number shows up twice."
        letter = letter_for(q, lambda t: "no mode" in t.lower(), "no mode")
        assert_key(q, letter)
        mist = {}
        for l, t in q["choices"].items():
            if l == letter:
                continue
            vv = cval(t)
            if vv in cn:
                mist[l] = f"{dec(vv)} appears only 1 time now, just like every other value, so it is not the mode."
        return result(steps, check, mist)
    raise Mismatch(f"{q['id']}: unexpected mode outcome")


def q31(q):
    text = q["question"]
    xs = data_of(text)
    base = modes(xs)
    results = {}
    for l, t in q["choices"].items():
        new = list(xs)
        if t.startswith("Adding another"):
            new.append(Fr(int(re.search(r"another (\d+)", t).group(1))))
        elif t.startswith("Adding a "):
            new.append(Fr(int(re.search(r"Adding a (\d+)", t).group(1))))
        elif t.startswith("Removing one"):
            new.remove(Fr(int(re.search(r"one (\d+)", t).group(1))))
        results[l] = modes(new) == base
    same = [l for l, ok in results.items() if ok]
    if len(same) != 1:
        raise Mismatch(f"{q['id']}: {len(same)} choices leave the mode unchanged ({', '.join(same)}); "
                       f"key is {q['correctAnswer']} = '{key_text(q)}'")
    return None


def q38(q):
    xs = data_of(q["question"])
    ok = []
    for l, t in q["choices"].items():
        v = Fr(int(re.search(r"Adding an? (\d+)", t).group(1)))
        if len(modes(xs + [v])) == 1:
            ok.append((l, v))
    if len(ok) != 1:
        raise Mismatch(f"{q['id']}: {len(ok)} choices give a single mode")
    letter, v = ok[0]
    assert_key(q, letter)
    c = counts(xs)
    steps = [f"Count the data now: " + ", ".join(f"{dec(k)} appears {times(c[k])}" for k in sorted(c)) + ". Three values tie, so there is no single mode.",
             "A new value that is not already in the data appears only 1 time, so the three values still tie with 2 each.",
             f"Adding a {dec(v)} makes {dec(v)} appear {times(c[v] + 1)}, more than any other value.",
             f"So adding a {dec(v)} creates a single mode, {dec(v)}."]
    check = f"Check: after adding a {dec(v)}, {dec(v)} appears {c[v] + 1} times and every other value appears 2 or fewer."
    mist = {}
    for l, t in q["choices"].items():
        if l == letter:
            continue
        w = Fr(int(re.search(r"Adding an? (\d+)", t).group(1)))
        mist[l] = f"Adding a {dec(w)} gives {dec(w)} only 1 appearance. {', '.join(dec(k) for k in sorted(c))} still tie with 2 each, so there is still no single mode."
    return result(steps, check, mist)


# ---------------------------------------------------------------- shifts and scaling (worked with a small example)
def shift_scale(q, n):
    f = fin(q)
    if n == 8:
        ex = [60, 70, 90]
        r0 = max(ex) - min(ex)
        ex2 = [x + 5 for x in ex]
        r1 = max(ex2) - min(ex2)
        assert r0 == r1
        steps = [f"Try it with example scores {lst(ex)}. The range is {max(ex)} - {min(ex)} = {r0}.",
                 f"Add 5 to every score: {lst(ex2)}. The range is {max(ex2)} - {min(ex2)} = {r1}.",
                 "Both the greatest and the least went up by 5, so the gap between them did not change."]
        check = "Check: sliding every score up by the same amount moves the whole set along the number line without stretching it."
        mist = {"A": "The greatest value goes up by 5, but so does the least, so the gap does not grow.",
                "B": "Adding does not stretch the data. Only multiplying could double the range.",
                "D": "Both ends move up by 5. The gap between them is the same, not smaller."}
        return result(steps + [f], check, mist)
    if n == 15:
        ex = [4, 6, 8]
        m0 = mean_of(ex)
        ex2 = [x - 2 for x in ex]
        m1 = mean_of(ex2)
        steps = [f"Try it with example scores {lst(ex)}. Total: {running(ex)[0]}. Mean: {dec(running(ex)[1])} divided by {len(ex)} = {dec(m0)}.",
                 f"Subtract 2 from every score: {lst(ex2)}. Total: {running(ex2)[0]}. Mean: {dec(running(ex2)[1])} divided by {len(ex2)} = {dec(m1)}.",
                 f"The mean went from {dec(m0)} to {dec(m1)}, which is 2 less."]
        check = "Check: if every score drops by 2, the average score drops by 2 as well."
        mist = {"A": "Every score went down by 2, so the total went down and the mean cannot stay the same.",
                "C": "Subtracting makes the scores smaller, so the mean goes down, not up.",
                "D": "Cutting the mean in half would need every score divided by 2. Here every score only goes down by 2."}
        return result(steps + [f], check, mist)
    if n == 19:
        ex = [2, 6, 10]
        r0 = max(ex) - min(ex)
        ex2 = [x * 2 for x in ex]
        r1 = max(ex2) - min(ex2)
        steps = [f"Try it with example values {lst(ex)}. The range is {max(ex)} - {min(ex)} = {r0}.",
                 f"Multiply every value by 2: {lst(ex2)}. The range is {max(ex2)} - {min(ex2)} = {r1}.",
                 f"{r0} x 2 = {r1}, so the range doubled."]
        assert r1 == 2 * r0
        check = "Check: doubling both ends doubles the gap between them."
        mist = {"A": "The greatest and least both double, so the gap between them gets bigger.",
                "C": "Multiplying changes the gap by a factor of 2. Adding 2 would be a different change.",
                "D": "The values get bigger, not smaller, so the range does not shrink."}
        return result(steps + [f], check, mist)
    if n == 26:
        ex = [3, 5, 9]
        m0 = median(ex)
        ex2 = [x + 10 for x in ex]
        m1 = median(ex2)
        steps = [f"Try it with example values {lst(ex)}. The middle value is {dec(m0)}.",
                 f"Add 10 to every value: {lst(ex2)}. The middle value is {dec(m1)}.",
                 f"{dec(m0)} + 10 = {dec(m1)}, so the median went up by 10."]
        assert m1 == m0 + 10
        check = "Check: the order of the values does not change when every value goes up by 10, so the middle one is still the middle one, 10 higher."
        mist = {"A": "Every value went up by 10, including the middle one, so the median changed.",
                "C": "Adding 10 does not double anything. The median goes up by exactly 10.",
                "D": "The values go up, so the median goes up, not down."}
        return result(steps + [f], check, mist)
    # n == 32
    xs = data_of(q["question"])
    run, tot = running(xs)
    old = Fr(tot, len(xs))
    new = [x / 2 for x in xs]
    run2, tot2 = running(new)
    nm = tot2 / len(new)
    assert nm == old / 2
    steps = [f"Old mean: {run}, then {dec(tot)} divided by {len(xs)} = {dec(old)}.",
             f"Divide every value by 2: {lst(new)}.",
             f"New total: {run2}. New mean: {dec(tot2)} divided by {len(new)} = {dec(nm)}.",
             f"The mean was {dec(old)} and now it is {dec(old)} divided by 2 = {dec(nm)}.",
             f"So the new mean is {dec(nm)}."]
    check = f"Check: {dec(nm)} x 2 = {dec(old)}, the old mean."
    letter = letter_num(q, nm)
    assert_key(q, letter)
    mist = assign(q, [(old, "old", f"{dec(old)} is the old mean. Dividing every value by 2 divides the mean by 2 as well."),
                      (old * 2, "x2", f"{dec(old * 2)} is the old mean doubled. Dividing every value by 2 halves the mean."),
                      (tot, "tot", f"{dec(tot)} is the old total, not the new mean.")])
    return result(steps, check, mist)


# ---------------------------------------------------------------- numeric concept questions
def concept_data(q, n):
    f = fin(q)
    if n == 10:
        xs = data_of(q["question"])
        run, tot = running(xs)
        mean = Fr(tot, len(xs))
        med = median(xs)
        steps = [f"Mean: {run}. Then {dec(tot)} divided by {len(xs)} = {dec(mean)}.",
                 f"Median: the values {lst(xs)} are in order, so the middle one is {dec(med)}.",
                 f"Most of the values are 4 or less, so a typical value is about {dec(med)}. The mean, {dec(mean)}, is pulled far up by the outlier {dec(max(xs))}.",
                 "The median is not distorted by the outlier, so it describes the typical value best."]
        check = f"Check: {dec(mean)} is bigger than four of the five values, so it is not typical. {dec(med)} sits in the middle of them."
        mist = {"A": f"The mean is {dec(mean)}, which is bigger than four of the five values. The outlier {dec(max(xs))} pulls it up.",
                "C": f"The range is {dec(max(xs) - min(xs))}, which shows how spread out the data is, not a typical value.",
                "D": f"The maximum, {dec(max(xs))}, is the outlier itself, not a typical value."}
        return result(steps + [f], check, mist)
    if n == 24:
        xs = data_of(q["question"])
        run, tot = running(xs)
        mean = Fr(tot, len(xs))
        steps = [f"Mean: {run}. Then {dec(tot)} divided by {len(xs)} = {dec(mean)}.",
                 f"Median: in order the values are {lst(xs)}, so the middle value is {dec(median(xs))}. The mode is {dec(modes(xs)[0])}, which appears {times(counts(xs)[modes(xs)[0]])}.",
                 f"Four of the five values are {dec(median(xs))}. The mean {dec(mean)} is pulled up by the outlier {dec(max(xs))}.",
                 f"So the median or mode, {dec(median(xs))}, best shows the typical value."]
        assert median(xs) == modes(xs)[0] == 8 and dec(mean) == "14.4"
        check = f"Check: {dec(median(xs))} matches four of the five values, but {dec(mean)} matches none of them."
        mist = {"A": f"The mean {dec(mean)} is higher than four of the five values because the outlier {dec(max(xs))} pulls it up.",
                "C": f"The range {dec(max(xs) - min(xs))} shows the spread, not a typical value.",
                "D": f"The maximum {dec(max(xs))} is the outlier, not a typical value."}
        return result(steps + [f], check, mist)
    if n == 25:
        xs = data_of(q["question"])
        run, tot = running(xs)
        mean = Fr(tot, len(xs))
        need = mean * (len(xs) + 1)
        v = need - tot
        steps = [f"Old total: {run}. Old mean: {dec(tot)} divided by {len(xs)} = {dec(mean)}.",
                 f"After adding a value there are {len(xs) + 1} values. To keep the mean at {dec(mean)}, the total must be {dec(mean)} x {len(xs) + 1} = {dec(need)}.",
                 f"The new value is {dec(need)} - {dec(tot)} = {dec(v)}.",
                 f"So the value added was {dec(v)}, the same as the mean."]
        letter = letter_num(q, v)
        assert_key(q, letter)
        check = f"Check: {dec(tot)} + {dec(v)} = {dec(need)}, and {dec(need)} divided by {len(xs) + 1} = {dec(mean)}."
        mist = {}
        for l, t in q["choices"].items():
            if l == letter:
                continue
            w = cval(t)
            if w == tot:
                mist[l] = f"{dec(tot)} is the old total, not the value that was added."
            elif w < mean:
                mist[l] = f"{dec(w)} is below the mean {dec(mean)}, so adding it would pull the mean down."
            elif w > mean:
                mist[l] = f"{dec(w)} is above the mean {dec(mean)}, so adding it would pull the mean up."
        return result(steps + [f], check, mist)
    raise Mismatch(f"{q['id']}: no numeric concept handler")


def sum_check(q):
    # q39: mean of 4 scores is 85, a 5th score of 85 is added.
    text = q["question"]
    cnt = {"4": 4}
    n = int(re.search(r"A class has (\d+) quiz scores", text).group(1))
    mean = int(re.search(r"mean of (\d+)", text).group(1))
    add = int(re.search(r"score of (\d+) is added", text).group(1))
    old = mean * n
    nt = old + add
    nm = Fr(nt, n + 1)
    steps = [f"Old total: {mean} x {n} = {old}.",
             f"Add the new score: {old} + {add} = {nt}. Now there are {n + 1} scores.",
             f"New mean: {nt} divided by {n + 1} = {dec(nm)}.",
             f"The mean was {mean} and still is {dec(nm)}, so it stays the same."]
    letter = letter_for(q, lambda t: "stays" in t.lower(), "stays")
    assert nm == mean
    assert_key(q, letter)
    check = f"Check: a score equal to the mean adds exactly one more 'average' score, so the average does not move."
    mist = {"A": f"The new score {add} is not above the mean {mean}, so it cannot pull the mean up.",
            "C": f"The new score {add} is not below the mean {mean}, so it cannot pull the mean down.",
            "D": "The old total and the count are both known, so the new mean can be found."}
    return result(steps + [fin(q)], check, mist)


# ---------------------------------------------------------------- pure concept questions, by hand
def concept(q, n):
    f = fin(q)
    C = {
        1: (["An outlier is a value far from the others.", "The mean is found from the total of every value, so a far-off value changes the total a lot.",
             "The median depends only on the middle position, and the mode depends only on counting. So the mean is the most affected."],
            "Check: with 2, 3, 4 the mean is 3. Add 100 and the mean is (2 + 3 + 4 + 100) divided by 4 = 27.25, but the middle values are still small.",
            {"B": "The median is based on position in the ordered list, so one far-off value moves it very little.",
             "C": "The mode is the most common value. One far-off value does not change which value appears most.",
             "D": "The number of values is a count. It does not change with an outlier, it only goes up by 1 when a value is added."}),
        2: (["The mean is the total divided by the count.", "A value much larger than the rest adds a lot to the total.",
             "A bigger total shared by more values pulls the mean up, so the mean increases."],
            "Check: with 2, 4, 6 the mean is 4. Add 30 and the mean is 42 divided by 4 = 10.5, which is higher.",
            {"A": "A large value adds to the total, so the mean goes up, not down.",
             "C": "The total changes, so the mean changes.",
             "D": "The mean only becomes 0 if every value is 0."}),
        3: (["The range is the greatest value minus the least value.", "If the largest value becomes even bigger, the greatest value goes up.",
             "The least value stays the same, so the gap between them gets bigger and the range changes for sure."],
            "Check: with 3, 5, 9 the range is 9 - 3 = 6. Change 9 to 12 and the range is 12 - 3 = 9.",
            {"A": "The mode is the most common value. Changing the largest value may not change which value is most common.",
             "B": "The median is the middle value. Changing the largest value does not change which value is in the middle.",
             "D": "Changing a value does not change how many values there are."}),
        11: (["The mean is the total divided by the count.", "A value much smaller than the rest lowers the total.",
              "The lower total pulls the mean down, so the mean decreases."],
             "Check: with 4, 6, 8 the mean is 6. Add 0 and the mean is 18 divided by 4 = 4.5, which is lower.",
             {"B": "A small value lowers the total, so the mean goes down, not up.",
              "C": "The total and the count both change, so the mean changes.",
              "D": "The mean does not double when a small value is added."}),
        12: (["The median depends only on the value in the middle position.", "One extreme value is at the end of the ordered list, so it hardly moves the middle.",
              "The mean, the range and the sum all use the extreme value, so the median is the least affected."],
             "Check: for 1, 2, 3, 4, 5 the median is 3. Change the 5 to 500 and the median is still 3.",
             {"A": "The mean uses every value, so an extreme value pulls it a lot.",
              "B": "The range is greatest minus least, so an extreme value changes it directly.",
              "D": "The sum adds up every value, so an extreme value changes it a lot."}),
        13: (["The range is the greatest value minus the least value.", "If the smallest value gets even smaller, the least value goes down.",
              "The greatest value stays the same, so the gap gets bigger and the range changes for sure."],
             "Check: with 3, 5, 9 the range is 9 - 3 = 6. Change 3 to 1 and the range is 9 - 1 = 8.",
             {"A": "The mode is the most common value. Changing the smallest value may not change it.",
              "C": "The median is the middle value. Changing the smallest value does not change which value is in the middle.",
              "D": "Changing a value does not change how many values there are."}),
        22: (["The range is the greatest value minus the least value.", "If the largest value is removed, the greatest value that is left is smaller or the same.",
              "So the maximum may be smaller now, and the range usually decreases."],
             "Check: for 2, 4, 9 the range is 9 - 2 = 7. Remove the 9 and the range is 4 - 2 = 2.",
             {"B": "The mode may or may not change. Removing the largest value only changes it if the largest value was part of the mode.",
              "C": "Removing a value changes the count: there is one fewer value.",
              "D": "Removing the largest value changes the maximum, so the range, mean and sum can change."}),
        33: (["The mean is computed from the sum of all the values.", "A far-off outlier adds or subtracts a lot from that sum.",
              "The median only depends on position, so the outlier does not change it much."],
             "Check: for 1, 2, 3, 4, 100 the mean is 22 but the median is 3.",
             {"A": "The mean does not ignore small values. It uses every value.",
              "B": "It is the mean that uses every value. The median uses only the middle position.",
              "D": "The median is not always larger. It depends on the data."}),
        35: (["An outlier is a value far from the others.", "It pulls the mean toward it, so the mean may not describe a typical value.",
              "The median is not pulled by the outlier, so it is usually the better measure of a typical value."],
             "Check: for 1, 2, 3, 4, 100 the mean is 22, which is higher than four of the five values. The median, 3, is in the middle of them.",
             {"B": "The outlier distorts the mean, so it usually gives a poorer picture of a typical value.",
              "C": "The range measures spread, not a typical value.",
              "D": "The maximum is the outlier itself, not a typical value."}),
    }
    steps, check, mist = C[n]
    return result(steps + [f], check, mist)


CONCEPT = {1, 2, 3, 11, 12, 13, 22, 33, 35}


def handler(q):
    n = int(q["id"].split("-q")[1])
    if n in CONCEPT:
        return concept(q, n)
    if n in (10, 24, 25):
        return concept_data(q, n)
    if n == 39:
        return sum_check(q)
    if n in (5, 16, 20, 36, 28, 7, 18, 34):
        return add_value(q, n)
    if n in (6, 17, 29):
        return remove_value(q, n)
    if n in (9, 30, 27, 37, 23, 40):
        return change_value(q, n)
    if n in (4, 14, 21):
        return mode_change(q, n)
    if n == 31:
        q31(q)
        raise Mismatch(f"{q['id']}: unreachable")
    if n == 38:
        return q38(q)
    if n in (8, 15, 19, 26, 32):
        return shift_scale(q, n)
    raise Mismatch(f"{q['id']}: no handler")
