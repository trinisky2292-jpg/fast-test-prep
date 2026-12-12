"""Lesson 8-5 (five-number summary, box plots, IQR). Program-written for values/lists; concept questions by hand."""
import re
from fractions import Fraction as Fr

from steps_t8_common import (Mismatch, assert_key, assign, cval, dec, halves, letter_for, letter_num, lst, median,
                             plural, quartiles, result, key_text)

LIST_RE = re.compile(r"\d+(?:, \d+){3,}")
FIVE_RE = re.compile(r"\b(MIN|Q1|MEDIAN|Q3|MAX) = (\d+)")


def fin(q):
    return f"So the answer is {q['correctAnswer']}: {key_text(q)}"


def ordinal(n):
    if 10 <= n % 100 <= 20:
        suf = "th"
    else:
        suf = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"


def ds(xs):
    return lst(xs)


# ---------------------------------------------------------------- from a data list
def quartile_steps(xs, want):
    """Steps for want in 'q1', 'q3', 'iqr'."""
    s = sorted(xs)
    n = len(s)
    lo, hi = halves(s)
    med = median(s)
    steps = []
    if s == list(xs):
        steps.append(f"The values are already in order: {ds(s)}. There are {n}.")
    else:
        steps.append(f"Put the values in order: {ds(s)}. There are {n}.")
    if n % 2:
        steps.append(f"With {n} values, the median is the middle one, the {ordinal(n // 2 + 1)}: {dec(med)}. Leave it out and split the rest into two halves of {len(lo)}.")
    else:
        steps.append(f"With {n} values, split them into two halves of {len(lo)}.")
    steps.append(f"Lower half: {ds(lo)}. Upper half: {ds(hi)}.")
    q1, _, q3 = quartiles(s)

    def half_text(h, name, v):
        k = len(h)
        if k % 2:
            return f"{name} is the middle of the {'lower' if name == 'Q1' else 'upper'} half ({ds(h)}): {dec(v)}."
        a, b = h[k // 2 - 1], h[k // 2]
        return (f"{name} is the middle of the {'lower' if name == 'Q1' else 'upper'} half ({ds(h)}). The two middle values are {dec(a)} and {dec(b)}: "
                f"{dec(a)} + {dec(b)} = {dec(a + b)}, and {dec(a + b)} divided by 2 = {dec(v)}.")
    if want == "q1":
        steps.append(half_text(lo, "Q1", q1))
        steps.append(f"So Q1 is {dec(q1)}.")
        check = f"Check: Q1 should sit between the least value and the median: {dec(s[0])} is less than {dec(q1)}, which is less than {dec(med)}."
    elif want == "q3":
        steps.append(half_text(hi, "Q3", q3))
        steps.append(f"So Q3 is {dec(q3)}.")
        check = f"Check: Q3 should sit between the median and the greatest value: {dec(med)} is less than {dec(q3)}, which is less than {dec(s[-1])}."
    else:
        steps.append(half_text(lo, "Q1", q1))
        steps.append(half_text(hi, "Q3", q3))
        steps.append(f"IQR = Q3 minus Q1: {dec(q3)} - {dec(q1)} = {dec(q3 - q1)}. So the IQR is {dec(q3 - q1)}.")
        check = f"Check: Q1 + IQR = Q3: {dec(q1)} + {dec(q3 - q1)} = {dec(q3)}."
    return (q1, q3), steps, check


def cands_quart(xs):
    s = sorted(xs)
    n = len(s)
    q1, med, q3 = quartiles(s)
    out = []
    out.append((med, "med", f"{dec(med)} is the median of the whole set. Q1 and Q3 are the medians of the two halves."))
    out.append((s[0], "min", f"{dec(s[0])} is the least value, not a quartile."))
    out.append((s[-1], "max", f"{dec(s[-1])} is the greatest value, not a quartile."))
    if n % 2:
        lo_inc = median(s[: n // 2 + 1])
        hi_inc = median(s[n // 2:])
        out.append((lo_inc, "q1inc", f"{dec(lo_inc)} is what you get if the median is kept in the lower half. For an odd count, leave the median out of both halves."))
        out.append((hi_inc, "q3inc", f"{dec(hi_inc)} is what you get if the median is kept in the upper half. For an odd count, leave the median out of both halves."))
    return out, (q1, med, q3)


def data_question(q):
    text = q["question"]
    xs = [Fr(x) for x in LIST_RE.search(text).group(0).split(", ")]
    s = sorted(xs)
    if "IQR" in text:
        want = "iqr"
    elif "upper quartile" in text or re.search(r"\bQ3\b", text):
        want = "q3"
    elif "lower quartile" in text or re.search(r"\bQ1\b", text):
        want = "q1"
    elif "median" in text:
        want = "median"
    elif "range" in text:
        want = "range"
    else:
        raise Mismatch(f"{q['id']}: cannot tell what is asked")
    if want == "median":
        from steps_t8_l2 import median_steps, cands_median
        v, steps, check = median_steps(xs, q)
        letter = letter_num(q, v)
        assert_key(q, letter)
        return result(steps, check, assign(q, cands_median(xs)))
    if want == "range":
        from steps_t8_l2 import range_steps, cands_range
        v, steps, check = range_steps(xs, q)
        letter = letter_num(q, v)
        assert_key(q, letter)
        return result(steps, check, assign(q, cands_range(xs)))
    (q1, q3), steps, check = quartile_steps(xs, want)
    cands, (_, med, _) = cands_quart(xs)
    n = len(s)
    if want == "q1":
        ans = q1
        cands += [(q3, "q3", f"{dec(q3)} is Q3, the upper quartile, not Q1.")]
    elif want == "q3":
        ans = q3
        cands += [(q1, "q1", f"{dec(q1)} is Q1, the lower quartile, not Q3.")]
    else:
        ans = q3 - q1
        rng = s[-1] - s[0]
        cands = [(q1, "q1", f"{dec(q1)} is Q1 on its own. The IQR is Q3 minus Q1."),
                 (q3, "q3", f"{dec(q3)} is Q3 on its own. The IQR is Q3 minus Q1."),
                 (med, "med", f"{dec(med)} is the median, not the IQR."),
                 (rng, "rng", f"{dec(rng)} is the range (greatest minus least). The IQR uses Q3 and Q1 instead."),
                 (q1 + q3, "add", f"{dec(q1)} + {dec(q3)} = {dec(q1 + q3)}. You added, but the IQR is Q3 minus Q1.")]
        if n % 2:
            lo_inc = median(s[: n // 2 + 1])
            hi_inc = median(s[n // 2:])
            cands.append((hi_inc - lo_inc, "inc", f"{dec(hi_inc - lo_inc)} comes from keeping the median in both halves. For an odd count, leave the median out of both halves."))
    letter = letter_num(q, ans)
    assert_key(q, letter)
    return result(steps, check, assign(q, cands))


# ---------------------------------------------------------------- from given box-plot values
def given(q):
    text = q["question"]
    vals = {k: Fr(int(v)) for k, v in FIVE_RE.findall(text)}
    iqr = (vals["Q3"] - vals["Q1"]) if "Q1" in vals and "Q3" in vals else None
    rng = (vals["MAX"] - vals["MIN"]) if "MIN" in vals and "MAX" in vals else None
    want = "IQR" if "IQR" in text or "interquartile" in text else "range"
    if want == "range":
        ans = rng
        steps = [f"The range is the maximum minus the minimum.",
                 f"MAX is {dec(vals['MAX'])} and MIN is {dec(vals['MIN'])}.",
                 f"Subtract: {dec(vals['MAX'])} - {dec(vals['MIN'])} = {dec(ans)}.",
                 f"So the range is {dec(ans)}."]
        check = f"Check: {dec(vals['MIN'])} + {dec(ans)} = {dec(vals['MAX'])}."
        cands = [(vals[k], k, f"{dec(vals[k])} is the {k if k != 'MEDIAN' else 'median'} value, not the range.") for k in vals]
        cands += [(vals["MAX"] + vals["MIN"], "add", f"{dec(vals['MAX'])} + {dec(vals['MIN'])} = {dec(vals['MAX'] + vals['MIN'])}. You added, but the range is maximum minus minimum.")]
        if iqr is not None:
            cands.append((iqr, "iqr", f"{dec(iqr)} is the IQR (Q3 minus Q1), not the range."))
    else:
        ans = iqr
        steps = ["The IQR is the upper quartile minus the lower quartile: Q3 - Q1.",
                 f"Q3 is {dec(vals['Q3'])} and Q1 is {dec(vals['Q1'])}.",
                 f"Subtract: {dec(vals['Q3'])} - {dec(vals['Q1'])} = {dec(ans)}.",
                 f"So the IQR is {dec(ans)}."]
        check = f"Check: {dec(vals['Q1'])} + {dec(ans)} = {dec(vals['Q3'])}."
        cands = [(vals["Q1"], "q1", f"{dec(vals['Q1'])} is Q1 on its own. The IQR is Q3 minus Q1."),
                 (vals["Q3"], "q3", f"{dec(vals['Q3'])} is Q3 on its own. The IQR is Q3 minus Q1."),
                 (vals["Q1"] + vals["Q3"], "add", f"{dec(vals['Q1'])} + {dec(vals['Q3'])} = {dec(vals['Q1'] + vals['Q3'])}. You added, but the IQR is Q3 minus Q1.")]
        if "MEDIAN" in vals:
            cands.append((vals["MEDIAN"], "med", f"{dec(vals['MEDIAN'])} is the median, not the IQR."))
            cands.append((vals["MEDIAN"] - vals["Q1"], "mq", f"{dec(vals['MEDIAN'])} - {dec(vals['Q1'])} = {dec(vals['MEDIAN'] - vals['Q1'])} is only the left part of the box. The IQR is Q3 minus Q1."))
            cands.append((vals["Q3"] - vals["MEDIAN"], "qm", f"{dec(vals['Q3'])} - {dec(vals['MEDIAN'])} = {dec(vals['Q3'] - vals['MEDIAN'])} is only the right part of the box. The IQR is Q3 minus Q1."))
        if "MIN" in vals and "MAX" in vals:
            cands.append((rng, "rng", f"{dec(rng)} is the range (maximum minus minimum). The IQR uses Q3 and Q1."))
            cands.append((vals["Q1"] - vals["MIN"], "w", f"{dec(vals['Q1'])} - {dec(vals['MIN'])} = {dec(vals['Q1'] - vals['MIN'])} is the length of the lower whisker, not the box."))
            cands.append((vals["MAX"] - vals["Q3"], "w2", f"{dec(vals['MAX'])} - {dec(vals['Q3'])} = {dec(vals['MAX'] - vals['Q3'])} is the length of the upper whisker, not the box."))
    letter = letter_num(q, ans)
    assert_key(q, letter)
    mist = assign(q, [c for c in cands if c[0] != ans])
    return result(steps, check, mist)


# ---------------------------------------------------------------- statement / compare questions
def q10(q):
    v = {k: Fr(int(x)) for k, x in FIVE_RE.findall(q["question"])}
    iqr, rng = v["Q3"] - v["Q1"], v["MAX"] - v["MIN"]
    steps = [f"IQR = Q3 - Q1: {dec(v['Q3'])} - {dec(v['Q1'])} = {dec(iqr)}.",
             f"Range = MAX - MIN: {dec(v['MAX'])} - {dec(v['MIN'])} = {dec(rng)}.",
             f"The median shown is {dec(v['MEDIAN'])}.",
             f"Choice B says the IQR is {dec(iqr)} and the range is {dec(rng)}. Both are right.",
             f"So the answer is B: {q['choices']['B']}"]
    assert iqr == 14 and rng == 38 and v["MEDIAN"] == 28
    # per-choice truth computed here
    truth = {"A": rng == 14, "B": iqr == 14 and rng == 38, "C": iqr == 38, "D": v["MEDIAN"] == 24}
    assert [l for l, t in truth.items() if t] == ["B"]
    assert_key(q, "B")
    mist = {"A": f"The range is {dec(rng)}, not 14. The 14 is the IQR.",
            "C": f"The IQR is {dec(iqr)}. The {dec(rng)} is the range.",
            "D": f"The median shown on the plot is {dec(v['MEDIAN'])}, not 24."}
    return result(steps, f"Check: Q1 + IQR = Q3 gives {dec(v['Q1'])} + {dec(iqr)} = {dec(v['Q3'])}, and MIN + range = MAX gives {dec(v['MIN'])} + {dec(rng)} = {dec(v['MAX'])}.", mist)


def q26(q):
    v = {k: Fr(int(x)) for k, x in FIVE_RE.findall(q["question"])}
    iqr, rng = v["Q3"] - v["Q1"], v["MAX"] - v["MIN"]
    letter = letter_for(q, lambda t: "range is greater" in t.lower(), "range greater") if rng > iqr else None
    if letter is None:
        raise Mismatch(f"{q['id']}: IQR is not smaller than the range")
    assert_key(q, letter)
    steps = [f"Range = MAX - MIN: {dec(v['MAX'])} - {dec(v['MIN'])} = {dec(rng)}.",
             f"IQR = Q3 - Q1: {dec(v['Q3'])} - {dec(v['Q1'])} = {dec(iqr)}.",
             f"Compare: {dec(rng)} is greater than {dec(iqr)}.",
             f"So the answer is {letter}: {key_text(q)}"]
    check = f"Check: the range covers the whole plot, and the IQR covers only the box, so the range cannot be smaller."
    mist = {}
    for l, t in q["choices"].items():
        if l == letter:
            continue
        tl = t.lower()
        if "iqr is greater" in tl:
            mist[l] = f"The IQR is {dec(iqr)}, which is less than the range {dec(rng)}."
        elif "equal" in tl:
            mist[l] = f"The range is {dec(rng)} and the IQR is {dec(iqr)}, so they are not equal."
        elif "cannot tell" in tl:
            mist[l] = f"The plot gives all five numbers, so you can find both: {dec(rng)} and {dec(iqr)}."
    return result(steps, check, mist)


# ---------------------------------------------------------------- concept questions by hand
def concept(q, n):
    f = fin(q)
    C = {
        1: (["The five-number summary lists five values that describe the data.", "They are the minimum, Q1, the median, Q3 and the maximum.",
             "That is 5 numbers."],
            "Check: min, Q1, median, Q3, max. Count them on your fingers: 5.",
            {"A": "3 is too few. The summary has the minimum, Q1, the median, Q3 and the maximum.",
             "B": "4 leaves one out. The five numbers are minimum, Q1, median, Q3 and maximum.",
             "D": "6 is one too many. The summary has exactly five numbers."}),
        2: (["A box plot is drawn from the five-number summary.", "The box runs from Q1 to Q3.",
             "The line inside the box marks the median."],
            "Check: the median is the middle value, so it sits in the middle of the data, inside the box.",
            {"A": "The mean is not shown on a box plot. The line inside the box is the median.",
             "C": "The maximum is at the end of the right whisker, not inside the box.",
             "D": "The range is a distance (maximum minus minimum), so it is not a line inside the box."}),
        8: (["The box runs from Q1 to Q3.", "Q1 has about 25% of the data below it and Q3 has about 75% below it.",
             "So the box holds the data between them: 75% - 25% = 50%, which is one half."],
            "Check: four quarters make the whole. The box holds the two middle quarters, 25% + 25% = 50%.",
            {"A": "One quarter is only the part between Q1 and the median, or between the median and Q3.",
             "C": "Three quarters would be too much. The box holds the middle 50%.",
             "D": "All of the data runs from the minimum to the maximum, which is the whole plot, not just the box."}),
        11: (["The box runs from Q1 to Q3.", "Q1 has 25% of the data below it and Q3 has 25% of the data above it.",
              "So the box covers the middle half of the data."],
             "Check: 25% below Q1, 50% in the box and 25% above Q3 make 100%: 25 + 50 + 25 = 100.",
             {"B": "The lowest quarter is the left whisker. The box starts at Q1, above it.",
              "C": "The highest quarter is the right whisker. The box ends at Q3.",
              "D": "All of the data is the whole plot, including both whiskers."}),
        14: (["The whiskers are the lines that stick out of each side of the box.", "The left whisker goes down to the least value.",
              "The right whisker goes up to the greatest value, so the ends are the minimum and the maximum."],
             "Check: the whiskers show the whole spread of the data, from least to greatest.",
             {"A": "The mean is not drawn on a box plot, and the median is the line inside the box.",
              "B": "Q1 and Q3 are the ends of the box, not the ends of the whiskers.",
              "D": "The mode is not drawn on a box plot."}),
        18: (["The median is the middle value, so it splits the data in half.", "Half of the data is below it and half is above it.",
              "So about 50% of the data is below 40."],
             "Check: 50% below and 50% above add to 100%.",
             {"B": "25% of the data is below Q1, not below the median.",
              "C": "75% of the data is below Q3, not below the median.",
              "D": "100% would mean all the data is below 40, but the median has half the data above it."}),
        21: (["The whiskers show how far the data stretches past the box.", "A long right whisker means the values above Q3 are spread over a wide range.",
              "So the highest values are very spread out."],
             "Check: a long whisker stretches over many values, so the data there is more spread out.",
             {"B": "The long whisker is on the right, so it is the highest values that are spread out, not the lowest.",
              "C": "The whiskers show there is a range. A box plot always has a range.",
              "D": "The median is the line in the box. The maximum is the end of the right whisker."}),
        29: (["The width of the box is Q3 minus Q1, which is the IQR.", "Class A has a wider box than Class B, so Class A has a larger IQR.",
              "A larger IQR means the middle half of Class A's scores is more spread out."],
             "Check: wider box, bigger IQR, more spread in the middle half.",
             {"B": "A wider box means a larger IQR, not a smaller one.",
              "C": "The median is the line inside the box. The width of the box does not tell you which median is higher.",
              "D": "A box plot does not show how many students there are."}),
        30: (["The right whisker runs from Q3 = 25 to MAX = 60, which is 35 long.", "The box runs from 10 to 25, and the whisker on the left is only 10 long.",
              "A whisker that long means the top values are spread out and may include a high outlier."],
             "Check: 60 - 25 = 35 is much longer than 10 - 0 = 10 on the left.",
             {"A": "The mode is not shown on a box plot.",
              "C": "A range is never negative. Here it is 60 - 0 = 60.",
              "D": "The median is the line in the box, 20. The maximum is 60."}),
        33: (["Q3 has about 75% of the data below it.", "The rest of the data is above it.",
              "100% - 75% = 25%, so about 25% of the data is above Q3."],
             "Check: 75% below Q3 plus 25% above Q3 makes 100%.",
             {"B": "50% is the amount above the median, not above Q3.",
              "C": "75% is the amount below Q3.",
              "D": "100% would mean all the data is above Q3, which cannot be."}),
        37: (["The five-number summary describes data with five values.", "They are the minimum, Q1, the median, Q3 and the maximum.",
              "That list matches the choice with minimum, Q1, median, Q3 and maximum."],
             "Check: a box plot is drawn from exactly these five numbers.",
             {"A": "Mean, mode and range are not part of the five-number summary.",
              "C": "The mean and the mode are not part of the summary, and Q1 and Q3 are missing.",
              "D": "The summary has Q1, the median and Q3. It has no Q4 or Q5, and it also needs the minimum and the maximum."}),
        40: (["The width of the box is the IQR, so a narrower box has a smaller IQR.",
              "A smaller IQR means the middle half of the data is packed closer together.",
              "Data packed closer together is more consistent, so choose the narrower box."],
             "Check: if every value were the same, the box would have no width at all and the data would be perfectly consistent.",
             {"A": "A wider box means the middle half is more spread out, so it is less consistent.",
              "B": "A higher median only means the middle value is bigger. It does not say how spread out the data is.",
              "D": "Longer whiskers mean more spread at the ends, so they point to less consistent data."}),
    }
    steps, check, mist = C[n]
    return result(steps + [f], check, mist)


CONCEPT = {1, 2, 8, 11, 14, 18, 21, 29, 30, 33, 37, 40}


def handler(q):
    n = int(q["id"].split("-q")[1])
    if n in CONCEPT:
        return concept(q, n)
    if n == 10:
        return q10(q)
    if n == 26:
        return q26(q)
    if n == 38:
        # two or three choices hold half the data: report instead of writing steps
        raise Mismatch("8-5-q38: 'Half of the data lies between which two values?' has several defensible answers: "
                       "the box 4 to 9 (key C) but also 1 and 6 (minimum to median) and 6 and 12 (median to maximum) each hold half of the data. "
                       f"Key is {q['correctAnswer']} = '{key_text(q)}'")
    if FIVE_RE.search(q["question"]):
        return given(q)
    return data_question(q)
