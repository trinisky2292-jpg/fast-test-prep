"""Lesson 8-4 (histograms and frequency tables). Counting questions are program-written; concept questions by hand."""
import re
from fractions import Fraction as Fr

from steps_t8_common import (Mismatch, assert_key, cval, dec, letter_for, lst, plural, result, running, key_text)

FREQ_RE = re.compile(r"\$?(\d+)-(\d+)(?: inches?)? has (\d+)")


def freqs_of(text):
    return [(int(a), int(b), int(c)) for a, b, c in FREQ_RE.findall(text)]


def lab(lo, hi):
    return f"{lo}-{hi}"


def label_pat(label):
    return re.compile(r"(?<![\d-])" + re.escape(label) + r"(?![\d-])")


def letter_label(q, label):
    return letter_for(q, lambda t: bool(label_pat(label).search(t)), label)


def fin(q):
    return f"So the answer is {q['correctAnswer']}: {key_text(q)}"


def join_and(items):
    items = list(items)
    if len(items) <= 2:
        return " and ".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def add_text(nums):
    return " + ".join(str(n) for n in nums)


# ---------------------------------------------------------------- total of a frequency table
def total_q(q):
    fr = freqs_of(q["question"])
    fs = [f for _, _, f in fr]
    t = sum(fs)
    steps = ["Each number is a frequency: how many data values fall in that interval.",
             f"Add all the frequencies: {add_text(fs)} = {t}.",
             f"So there are {t} values in all."]
    check = f"Check: add them in the other order, {add_text(reversed(fs))} = {t}."
    letter = letter_for(q, lambda x: cval(x) == t, str(t))
    assert_key(q, letter)
    cands = {}
    mist = {}
    k = len(fs)
    for l, tx in q["choices"].items():
        if l == letter:
            continue
        v = int(cval(tx))
        msgs = []
        if v == max(fs):
            msgs.append(f"{v} is the biggest single frequency. The total adds all {k} frequencies.")
        om = [f for f in fs if t - f == v]
        if om:
            msgs.append(f"{v} leaves out one interval (a frequency of {om[0]}) when adding. Add all {k} frequencies.")
        if v == k:
            msgs.append(f"{v} is how many intervals there are, not how many values.")
        if len(msgs) == 1:
            mist[l] = msgs[0]
    return result(steps, check, mist)


# ---------------------------------------------------------------- count data values per interval
def parse_data_and_intervals(text):
    m = re.search(r"Data: ((?:\d+, )+\d+)\.", text)
    data = [int(x) for x in m.group(1).split(", ")]
    ints = re.search(r"\(((?:\d+-\d+(?:, )?)+)\)", text).group(1)
    ivs = [tuple(int(x) for x in p.split("-")) for p in ints.split(", ")]
    return data, ivs


def interval_counts(data, ivs):
    return [(lo, hi, [x for x in data if lo <= x <= hi]) for lo, hi in ivs]


def count_in(q):
    text = q["question"]
    data, ivs = parse_data_and_intervals(text)
    target = re.search(r"in (\d+)-(\d+)\?", text)
    tlo, thi = int(target.group(1)), int(target.group(2))
    ic = interval_counts(data, ivs)
    inside = [x for x in data if tlo <= x <= thi]
    k = len(inside)
    verdict = ", ".join(f"{x} {'yes' if tlo <= x <= thi else 'no'}" for x in data)
    steps = [f"The interval {tlo}-{thi} includes every value from {tlo} up to {thi}.",
             f"Check each value in the data: {verdict}.",
             f"The values in {tlo}-{thi} are {lst(inside)}. Count them: {k}.",
             f"So there {'is' if k == 1 else 'are'} {plural(k, 'value')} in {tlo}-{thi}."]
    check = f"Check: the counts for all the intervals add up to the {len(data)} values in the data: " + " + ".join(str(len(v)) for _, _, v in ic) + f" = {len(data)}."
    letter = letter_for(q, lambda t: cval(t) == k, str(k))
    assert_key(q, letter)
    mist = {}
    for l, t in q["choices"].items():
        if l == letter:
            continue
        v = int(cval(t))
        labs = [lab(lo, hi) for lo, hi, vs in ic if len(vs) == v and (lo, hi) != (tlo, thi)]
        msgs = []
        if labs:
            msgs.append(f"{v} is how many values are in {' and in '.join(labs)}, not in {tlo}-{thi}.")
        if v == len(data):
            msgs.append(f"{v} is every value in the data, not just those in {tlo}-{thi}.")
        if len(msgs) == 1:
            mist[l] = msgs[0]
    return result(steps, check, mist)


def most_fewest_data(q, n):
    text = q["question"]
    data, ivs = parse_data_and_intervals(text)
    ic = interval_counts(data, ivs)
    counts_ = [len(v) for _, _, v in ic]
    want_most = "MOST" in text
    best = max(counts_) if want_most else min(counts_)
    winners = [i for i, c in enumerate(counts_) if c == best]
    if len(winners) != 1:
        raise Mismatch(f"{q['id']}: {len(winners)} intervals tie for {'most' if want_most else 'fewest'}: "
                       + ", ".join(lab(ic[i][0], ic[i][1]) for i in winners)
                       + f" ({best} values each); key is {q['correctAnswer']} = '{key_text(q)}'")
    w = ic[winners[0]]
    wl = lab(w[0], w[1])
    desc = " ".join(f"{lab(lo, hi)}: {lst(vs) if vs else 'none'} ({plural(len(vs), 'value')})." for lo, hi, vs in ic)
    steps = ["Sort each value into its interval.", desc,
             f"{wl} has {best}, which is the {'most' if want_most else 'fewest'}.",
             f"So the answer is {wl}."]
    check = f"Check: the counts add up to the {len(data)} values in the data: " + " + ".join(str(c) for c in counts_) + f" = {len(data)}."
    letter = letter_label(q, wl)
    assert_key(q, letter)
    mist = {}
    for l, t in q["choices"].items():
        if l == letter:
            continue
        if "tied" in t.lower():
            mist[l] = f"The counts are not all the same: {', '.join(str(c) for c in counts_)}."
            continue
        mm = re.search(r"(\d+)-(\d+)", t)
        if mm:
            lo, hi = int(mm.group(1)), int(mm.group(2))
            c = [len(v) for a, b, v in ic if (a, b) == (lo, hi)][0]
            if want_most:
                mist[l] = f"{lo}-{hi} has only {c}. {wl} has {best}, which is more."
            else:
                mist[l] = f"{lo}-{hi} has {c}. {wl} has only {best}, which is fewer."
    return result(steps, check, mist)


# ---------------------------------------------------------------- most / least / tie from a frequency list
def freq_pick(q, n):
    text = q["question"]
    if n == 39:
        labs = re.search(r"intervals (\S+), (\S+), (\S+) have", text).groups()
        fs = [int(x) for x in re.search(r"have (\d+), (\d+), (\d+) students", text).groups()]
        fr = [(l, f) for l, f in zip(labs, fs)]
    else:
        fr = [(lab(a, b), f) for a, b, f in freqs_of(text)]
        fs = [f for _, f in fr]
    want_least = "LEAST" in text
    best = min(fs) if want_least else max(fs)
    winners = [l for l, f in fr if f == best]
    if len(winners) > 1:
        # tie case
        if len(winners) != len(fr):
            raise Mismatch(f"{q['id']}: partial tie")
        letter = letter_for(q, lambda t: "tied" in t.lower(), "tied")
        assert_key(q, letter)
        steps = [f"Read each frequency: " + ", ".join(f"{l} has {f}" for l, f in fr) + ".",
                 f"Every interval has the same frequency, {best}.",
                 "No interval is more common than the others, so they are tied.",
                 f"So the answer is {letter}: {key_text(q)}"]
        check = "Check: the bars would all be the same height."
        mist = {}
        for l, t in q["choices"].items():
            if l == letter:
                continue
            for lb, f in fr:
                if label_pat(lb).search(t):
                    mist[l] = f"{lb} has {best}, but so does every other interval, so it is not more common than them."
        return result(steps, check, mist)
    w = winners[0]
    steps = ["The frequency is how many values fall in each interval. Read them: " + ", ".join(f"{l} has {f}" for l, f in fr) + ".",
             f"The {'smallest' if want_least else 'largest'} frequency is {best}, for {w}.",
             f"So the answer is {w}."]
    check = f"Check: no other interval has a frequency {'below' if want_least else 'above'} {best}."
    letter = letter_label(q, w)
    assert_key(q, letter)
    mist = {}
    d = dict(fr)
    for l, t in q["choices"].items():
        if l == letter:
            continue
        for lb, f in fr:
            if label_pat(lb).search(t):
                if want_least:
                    mist[l] = f"{lb} has {f}. {w} has only {best}, which is fewer."
                else:
                    mist[l] = f"{lb} has only {f}. {w} has {best}, which is more."
        if "evenly" in t.lower():
            mist[l] = f"The frequencies are not equal: {', '.join(str(f) for _, f in fr)}. {w} has far more than the others."
    return result(steps, check, mist)


# ---------------------------------------------------------------- sums over a chosen set of intervals
def selection(q, n):
    text = q["question"]
    fr = freqs_of(text)
    items = [(lab(a, b), a, b, f) for a, b, f in fr]
    total = sum(f for *_, f in items)
    stated = re.search(r"of the (\d+) (?:students|people|values)", text)
    if stated and int(stated.group(1)) != total:
        raise Mismatch(f"{q['id']}: question says {stated.group(1)} but frequencies add to {total}")
    note = None
    m = None
    if re.search(r"LESS than (\d+)|UNDER \$?(\d+)", text):
        N = int(re.search(r"LESS than (\d+)|UNDER \$?(\d+)", text).group(1) or re.search(r"UNDER \$?(\d+)", text).group(1))
        sel = [it for it in items if it[2] < N]
        note = f"'less than {N}' means the intervals that end below {N}."
    elif re.search(r"AT LEAST (\d+)", text) or re.search(r"(\d+) (?:minutes )?or (?:higher|more)", text):
        mm = re.search(r"AT LEAST (\d+)", text) or re.search(r"(\d+) (?:minutes )?or (?:higher|more)", text)
        N = int(mm.group(1))
        sel = [it for it in items if it[1] >= N]
        note = f"'{mm.group(0).lower()}' means the intervals that start at {N} or higher."
    elif re.search(r"MORE than (\d+)", text):
        N = int(re.search(r"MORE than (\d+)", text).group(1))
        sel = [it for it in items if it[1] > N]
        note = f"'more than {N}' means the intervals that start above {N}."
    elif re.search(r"OUTSIDE the (\d+-\d+)", text):
        L = re.search(r"OUTSIDE the (\d+-\d+)", text).group(1)
        sel = [it for it in items if it[0] != L]
        note = f"'outside {L}' means every interval except {L}."
    elif re.search(r"fall in (\d+-\d+)", text):
        L = re.search(r"fall in (\d+-\d+)", text).group(1)
        sel = [it for it in items if it[0] == L]
        note = f"We want only the interval {L}."
    else:
        raise Mismatch(f"{q['id']}: no selection phrase")
    rest = [it for it in items if it not in sel]
    t = sum(it[3] for it in sel)
    fraction = "fraction" in text
    sl = join_and(it[0] for it in sel)
    steps = [note]
    if len(sel) > 1:
        steps.append(f"The intervals that fit: {sl}.")
        steps.append(f"Add their frequencies: {add_text([it[3] for it in sel])} = {t}.")
    else:
        steps.append(f"The frequency of {sl} is {t}.")
    if fraction:
        steps.append(f"Add all the frequencies to get the total: {add_text([it[3] for it in items])} = {total}.")
        steps.append(f"So the fraction is {t} out of {total}.")
        letter = letter_for(q, lambda x: x.strip() == f"{t} out of {total}", f"{t} out of {total}")
    else:
        steps.append(f"So the answer is {t}.")
        letter = letter_for(q, lambda x: cval(x) == t, str(t))
    assert_key(q, letter)
    comp = total - t
    check = (f"Check: {t} + {comp} = {total}. The values that fit plus the values that do not fit make all {total} values.")
    # wrong-choice notes
    cand = []   # (value, message)
    by_val = {}
    for it in sel:
        by_val.setdefault(it[3], []).append(it[0])
    for v, labs in by_val.items():
        cand.append((v, f"{v} is only the frequency of {' or '.join(labs)}. Add every interval that fits."))
    by_val = {}
    for it in rest:
        by_val.setdefault(it[3], []).append(it[0])
    outside = "OUTSIDE" in text
    for v, labs in by_val.items():
        if outside:
            cand.append((v, f"{v} is the count inside {' or '.join(labs)}. The question asks for the values outside it."))
        else:
            cand.append((v, f"{v} is only the frequency of {' or '.join(labs)}, which is not one of the intervals asked for."))
    if not (outside and len(rest) == 1):
        cand.append((comp, f"{comp} counts the intervals on the other side. Re-read the words in the question."))
    cand.append((total, f"{total} is every value in the table, not just the ones that fit."))
    mist = {}
    for l, tx in q["choices"].items():
        if l == letter:
            continue
        mm = re.match(r"(\d+) out of (\d+)$", tx.strip())
        if fraction and mm:
            num, den = int(mm.group(1)), int(mm.group(2))
            if den != total:
                om = [it[3] for it in items if total - it[3] == den]
                if om and num == t:
                    mist[l] = f"The total should be {total}, not {den}. The {den} leaves out one frequency ({om[0]}) when adding."
                continue
            v = num
        elif fraction:
            continue
        else:
            v = int(cval(tx))
        msgs = []
        for cv, msg in cand:
            if cv == v and msg not in msgs:
                msgs.append(msg)
        if len(msgs) == 1:
            mist[l] = msgs[0]
    return result(steps, check, mist)


def median_interval(q):
    text = q["question"]
    fr = [(lab(a, b), f) for a, b, f in freqs_of(text)]
    fs = [f for _, f in fr]
    n = sum(fs)
    stated = re.search(r"there are (\d+) values", text)
    if stated and int(stated.group(1)) != n:
        raise Mismatch(f"{q['id']}: stated count differs")
    a, b = n // 2, n // 2 + 1
    run = 0
    spans = []
    for l, f in fr:
        spans.append((l, run + 1, run + f))
        run += f
    win = [l for l, s, e in spans if s <= a and b <= e]
    if len(win) != 1:
        raise Mismatch(f"{q['id']}: median pair not in one interval")
    letter = letter_label(q, win[0])
    assert_key(q, letter)
    steps = [f"Add the frequencies: {add_text(fs)} = {n} values.",
             f"With {n} values, the median is halfway between the {a}th and {b}th values.",
             "Keep a running total of the values: " + ", ".join(f"{l} ends at {e}" for l, s, e in spans) + ".",
             f"Values {a} and {b} both fall inside {win[0]}, which holds values {[s for l, s, e in spans if l == win[0]][0]} to {[e for l, s, e in spans if l == win[0]][0]}.",
             f"So the median is in {win[0]}."]
    check = f"Check: {a} values come before the {b}th value and {n - b} come after it, and {win[0]} holds both middle values."
    mist = {}
    for l, t in q["choices"].items():
        if l == letter:
            continue
        for lb, s, e in spans:
            if label_pat(lb).search(t):
                if e < a:
                    mist[l] = f"{lb} ends at value {e}, before value {a}. The middle values come later."
                elif s > b:
                    mist[l] = f"{lb} does not start until value {s}, after the middle values {a} and {b}."
    return result(steps, check, mist)


# ---------------------------------------------------------------- concept questions by hand
def concept(q, n):
    f = fin(q)
    C = {
        1: (["A histogram has bars over intervals of numbers, like 0-9 and 10-19.", "The height of a bar is the frequency.",
             "Frequency means how many data values fall in that interval, so that is what the bar height shows."],
            "Check: a bar that reaches 6 on the side scale means 6 data values are in that interval.",
            {"A": "The largest value is not shown by a bar height. It is somewhere inside the last interval.",
             "C": "The mean is not shown by a bar height.",
             "D": "The width of an interval is the distance along the bottom, not the height."}),
        2: (["Each bar covers one interval of numbers.", "If one interval were wider than another, its bar could hold more values just because it is wider.",
             "To compare the bars fairly, every interval must be the same width, like 0-9, 10-19 and 20-29."],
            "Check: 0-9, 10-19 and 20-29 each cover 10 numbers, so they can be compared fairly.",
            {"A": "Different widths would make the bars unfair to compare.",
             "C": "The width does not have to be 5. It can be 2, 5, 10 or more, as long as every interval is the same.",
             "D": "Random sizes would make the bars unfair to compare."}),
        4: (["Histogram intervals are connected number ranges, like 0-9 then 10-19.", "There is no gap between one interval and the next.",
             "So the bars touch."],
            "Check: a bar graph of separate categories like pets has gaps, but a histogram of number intervals does not.",
            {"A": "Touching bars are not about saving space. It is because the intervals are connected.",
             "C": "Categories are separate, like favorite fruits, and their bars have gaps. Histogram intervals are numbers in a row.",
             "D": "Touching bars are correct for a histogram, not a mistake."}),
        8: (["A histogram groups the data into intervals.", "It shows how many values are in each interval, such as 0-9, 10-19 and 20-29.",
             "It does not show which exact numbers were in each interval, so you cannot tell each individual value."],
            "Check: a bar of height 4 over 10-19 says 4 values are in 10-19, but not whether they were 11, 15 or 19.",
            {"A": "The bar over 10-19 tells you exactly how many values fell in 10-19.",
             "C": "The tallest bar shows which interval was most common.",
             "D": "Add the bars for 0-9 and 10-19 to get how many values were below 20."}),
        12: (["Bar height shows frequency.", "A taller bar means a larger frequency.",
              "So more data values fall in that interval."],
             "Check: a bar of height 8 holds more values than a bar of height 3.",
             {"A": "Width is the same for every interval in a histogram. Height shows frequency.",
              "B": "A bar's height does not show the largest value. It shows how many values are in the interval.",
              "D": "A taller bar means more values, not fewer."}),
        13: (["A bar graph shows separate categories, so its bars have gaps between them.",
              "A histogram shows number intervals that run one after another, so its bars touch.",
              "The difference is that the histogram's bars touch because they show number intervals."],
             "Check: favorite pets are separate categories (gaps), but ages 0-9, 10-19, 20-29 are connected (touching).",
             {"A": "A histogram uses bars, not circles.",
              "B": "Bar height in a histogram is the frequency, so it does show frequency.",
              "D": "A histogram still has axis labels."}),
        14: (["Frequency is a count of data values.", "The interval 40-49 has a frequency of 7.",
              "So 7 data values fall between 40 and 49."],
             "Check: if you counted the data values from 40 to 49, you would get 7.",
             {"A": "The interval 40-49 is 10 wide (40 up to 49), not 7. The 7 counts values.",
              "B": "The largest value would be a number between 40 and 49, not the frequency 7.",
              "C": "The 7 is a count of values, not the number of intervals."}),
        19: (["The frequencies are 4, 4 and 4, so the bars are the same height.", "A histogram with all bars the same height is flat.",
              "A flat histogram is roughly uniform."],
             "Check: no bar is taller than the others, so there is no peak.",
             {"A": "The middle bar is the same height as the others, so it is not tallest.",
              "C": "Skewed would mean the bars slope off to one side. These are all equal.",
              "D": "0-9 has the same frequency as the other intervals, so it is not a peak."}),
        21: (["Gaps between bars show separate categories.", "A bar graph of categories, like favorite fruits, has gaps.",
              "A histogram's bars touch, because its intervals are connected."],
             "Check: separate categories are not connected, so their bars are spaced apart.",
             {"A": "A histogram's bars touch each other.",
              "C": "A frequency table has no bars at all.",
              "D": "Intervals that are connected number ranges make touching bars, so they do not have gaps."}),
        28: (["A long list of data is hard to read.", "A histogram groups the data into intervals and draws a bar for each.",
              "You can see the shape, center and spread at a glance."],
             "Check: a quick look at the bars shows where most values are, which a long list would not.",
             {"A": "A histogram hides the exact values because it groups them into intervals.",
              "C": "A histogram is built from numbers. It does not avoid them.",
              "D": "A histogram shows outliers. It does not remove them."}),
        31: (["Frequency means how many values fall in an interval.", "The interval 10-19 has a frequency of 0.",
              "So no data values fell between 10 and 19, and its bar would have zero height."],
             "Check: a frequency of 0 means the bar for 10-19 would have no height at all.",
             {"A": "A frequency of 0 is allowed. It does not mean the data is wrong.",
              "C": "The interval 10-19 is in the table. Its frequency is just 0.",
              "D": "If every value were in 10-19, its frequency would be the largest, not 0."}),
        34: (["The frequencies are 1, 3, 8, 3, 1.", "The bars rise to a peak at 40-59 in the middle.",
              "Both sides fall off the same way, 3 then 1. That is symmetric with a single peak in the middle."],
             "Check: the left side (1, 3) matches the right side (3, 1).",
             {"A": "The bars are not all the same height. 40-59 is much taller.",
              "C": "There is a clear peak at 40-59.",
              "D": "Skewed far to the left would have the peak near the low end. This peak is in the middle."}),
        36: (["Suppose the intervals were 0-10 and 10-20.", "A data value of 10 fits both intervals.",
              "It would be counted twice. Using 0-9 and 10-19 puts each value in exactly one interval."],
             "Check: with 0-9 and 10-19, the value 10 belongs only to 10-19.",
             {"B": "Counting a value twice makes a bar taller for the wrong reason. The data would be wrong.",
              "C": "Overlapping is not faster. It gives wrong counts.",
              "D": "Histogram bars touch. Gaps are not the reason."}),
        40: (["Read the bars: 0-1 inch has 12 days, 2-3 inches has 5, 4-5 inches has 2, 6-7 inches has 1.",
              "The tallest bar is 0-1 inch, and the bars get shorter as the rainfall goes up.",
              "So light rain was most common and heavy rain was rare."],
             "Check: 12 of the 20 days had 0-1 inch of rain, which is more than half.",
             {"A": "Heavy rain has the shortest bars, so it was the rarest.",
              "C": "The bars have different heights, so the rainfall was not the same every day.",
              "D": "The tallest bar is 0-1 inch, so many days had little or no rain. The graph does not say there were no dry days."}),
    }
    steps, check, mist = C[n]
    return result(steps + [f], check, mist)


CONCEPT = {1, 2, 4, 8, 12, 13, 14, 19, 21, 28, 31, 34, 36, 40}


def handler(q):
    n = int(q["id"].split("-q")[1])
    if n in CONCEPT:
        return concept(q, n)
    if n in (3, 11, 22, 33):
        return total_q(q)
    if n in (5, 15, 18, 27, 32):
        return count_in(q)
    if n in (9, 23, 37):
        return most_fewest_data(q, n)
    if n in (6, 16, 26, 30, 39):
        return freq_pick(q, n)
    if n == 24:
        return median_interval(q)
    if n in (7, 10, 17, 20, 25, 29, 35, 38):
        return selection(q, n)
    raise Mismatch(f"{q['id']}: no handler")
