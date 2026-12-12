"""Lesson 5-4: ratios as points on a graph."""
import re
from fractions import Fraction
from math import gcd

from steps_t5_common import terminating, F, fmt, cap, strip_end, c_num, c_ratio, c_point, c_text, build_mistakes
from steps_t5_ratios import R, classify_equiv, simplest


def P(x, y):
    return f"({x}, {y})"


def l54(n, q):
    t = q["question"]
    ch = q["choices"]

    # ---------- ratio / table row -> point ----------
    if n in (1, 11, 12, 13, 14, 33, 34):
        m = re.search(r"ratio (\d+):(\d+)", t)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            steps = [f"In a ratio {a}:{b}, the first number, {a}, is the x-value and the second number, {b}, is the y-value.",
                     f"Write them as an ordered pair with x first: {P(a, b)}.",
                     f"So the point is {P(a, b)}."]
        else:
            a, b = map(int, re.search(r"x = (\d+), y = (\d+)", t).groups())
            steps = [f"The row gives x = {a} and y = {b}.",
                     f"An ordered pair is written with x first and y second: {P(a, b)}.",
                     f"So the point to plot is {P(a, b)}."]
        check = f"Check: the first number in {P(a, b)} is {a}, the first number of the ratio, so x comes first."
        cands = [((b, a), f"{P(b, a)} has the numbers swapped. The first number, {a}, is the x-value and goes first."),
                 ((a, a), f"{P(a, a)} uses {a} for both x and y. The y-value is the second number, {b}."),
                 ((b, b), f"{P(b, b)} uses {b} for both x and y. The x-value is the first number, {a}.")]
        return steps, check, build_mistakes(q, c_point, (a, b), cands)

    # ---------- simplest ratio from a point ----------
    if n in (3, 15, 16, 17, 18):
        a, b = map(int, re.search(r"\((\d+), (\d+)\)", t).groups())
        steps, check, mist = simplest(q, a, b)
        steps.insert(0, f"The point {P(a, b)} has x = {a} and y = {b}, so the ratio of x to y is {R(a, b)}.")
        return steps, check, mist

    # ---------- find y from a unit point ----------
    if n in (5, 7, 10, 19, 20, 21, 22, 30, 31, 37, 38, 39, 40):
        pts = [tuple(map(int, p)) for p in re.findall(r"\((\d+), (\d+)\)", t)]
        x1, y1 = pts[0]
        m = re.search(r"x = (\d+)", t) or re.search(r"(?:in|at) (\d+) (?:hours|gallons)", t)
        x = int(m.group(1))
        k = Fraction(y1, x1)
        y = k * x
        steps = [f"A line through the origin keeps y / x the same at every point. At {P(x1, y1)}, y / x = {y1} / {x1} = {fmt(k)}."]
        if terminating(k):
            steps.append(f"So y is {fmt(k)} times x.")
            steps.append(f"When x = {x}: y = {x} x {fmt(k)} = {fmt(y)}.")
            steps.append(f"So y = {fmt(y)} when x = {x}.")
            check = f"Check: y / x = {fmt(y)} / {x} = {fmt(k)}, the same as at {P(x1, y1)}."
        else:
            steps.append(f"So y is {y1}/{x1} of x.")
            steps.append(f"When x = {x}: y = {x} x {y1} / {x1} = {fmt(y)}.")
            steps.append(f"So y = {fmt(y)} when x = {x}. That is about {float(y):.2f}, and choice {q['correctAnswer']} shows the same number as a long decimal.")
            check = f"Check: {y1}/{x1} of {x1} is {y1}, which matches the point {P(x1, y1)}, so {y1}/{x1} is the right multiplier."
        cands = [(Fraction(x), f"{x} is just the x-value. The y-value comes from multiplying x by {fmt(k)}."),
                 (Fraction(y1 + x), f"{fmt(y1 + x)} is {y1} + {x}. A line through the origin multiplies, it does not add.")]
        if x != x1:
            cands.append((Fraction(y1 + x - x1), f"{fmt(y1 + x - x1)} adds the same amount to both numbers: {x1} + {x - x1} = {x}, so {y1} + {x - x1} = {fmt(y1 + x - x1)}. A line through the origin multiplies, it does not add."))
        if n == 40:
            # keyed choice is a float string, so it cannot be matched exactly: check it numerically
            assert abs(float(ch[q["correctAnswer"]]) - float(y)) < 1e-9
            mist = {L: cands[0][1] for L, tx in ch.items() if tx == str(x)}
            return steps, check, mist
        return steps, check, build_mistakes(q, c_num, y, cands)

    # ---------- which point is on the line for ratio a:b ----------
    if n in (4, 23, 24, 25):
        m = re.search(r"ratio (\d+):(\d+)", t)
        a, b = int(m.group(1)), int(m.group(2))
        right = [(L, c_point(tx)) for L, tx in ch.items() if c_point(tx)[0] * b == c_point(tx)[1] * a]
        assert [L for L, _ in right] == [q["correctAnswer"]], (q["id"], right)
        c, d = right[0][1]
        k = c // a
        assert d == b * k
        steps = [f"A point (x, y) on the line has x : y equal to {R(a, b)}.",
                 f"Multiply both numbers of {R(a, b)} by the same number, here {k}: {a} x {k} = {c} and {b} x {k} = {d}.",
                 f"That gives the point {P(c, d)}.",
                 f"So {P(c, d)} is on the line."]
        check = f"Check: divide x and y by {k}. {c} / {k} = {a} and {d} / {k} = {b}, which is {R(a, b)} again."
        cands = []
        for L, tx in ch.items():
            pt = c_point(tx)
            s = classify_equiv(a, b, pt[0], pt[1])
            if s:
                s = s.replace(R(pt[0], pt[1]), P(*pt), 1).replace('Keep the first number first.', 'The first number of the ratio is the x-value, so it goes first.')
                cands.append((pt, s))
        return steps, check, build_mistakes(q, c_point, (c, d), cands)

    # ---------- which point is NOT on the line ----------
    if n in (9, 26, 27):
        m = re.search(r"ratio (\d+):(\d+)", t)
        a, b = int(m.group(1)), int(m.group(2))
        steps = [f"A point on the line has x : y equal to {R(a, b)}, so both numbers are {R(a, b)} times the same number."]
        mist = {}
        odd = None
        for L, tx in ch.items():
            c, d = c_point(tx)
            k = c // a if c % a == 0 else None
            if c * b == d * a:
                assert k
                steps.append(f"{P(c, d)}: {a} x {k} = {c} and {b} x {k} = {d}. It is on the line.")
                mist[L] = f"{P(c, d)} is on the line: both numbers of {R(a, b)} are multiplied by {k}. It is not the odd one out."
            else:
                odd = (L, (c, d), k)
                assert k, q["id"]
                steps.append(f"{P(c, d)}: {a} x {k} = {c} but {b} x {k} = {b * k}, not {d}. It is NOT on the line.")
        assert odd and odd[0] == q["correctAnswer"], q["id"]
        c, d = odd[1]
        steps.append(f"So the point that does NOT belong is {P(c, d)}.")
        check = f"Check: cross-multiply {R(a, b)} and {R(c, d)}. {a} x {d} = {a * d} and {b} x {c} = {b * c}, which are not equal."
        return steps, check, mist

    # ---------- which set of points is a line through the origin ----------
    if n in (6, 28):
        sets = {}
        for L, tx in ch.items():
            pts = [tuple(map(int, p)) for p in re.findall(r"\((\d+), (\d+)\)", tx)]
            sets[L] = pts
        good = [L for L, pts in sets.items() if len({Fraction(y, x) for x, y in pts}) == 1]
        assert good == [q["correctAnswer"]], (q["id"], good)
        pts = sets[good[0]]
        def ratios(pts):
            return ", ".join(f"{y} / {x} = {fmt(Fraction(y, x))}" for x, y in pts)
        steps = ["Points on one line through the origin all have the same y / x.",
                 f"Test {ch[good[0]]}: {ratios(pts)}. All the same, so these points are on one line through the origin."]
        check = f"Check: y is always {fmt(Fraction(pts[0][1], pts[0][0]))} times x in {ch[good[0]]}."
        mist = {}
        first = True
        for L, p2 in sets.items():
            if L == good[0]:
                continue
            vals = [Fraction(y, x) for x, y in p2]
            lst = ", ".join(fmt(v) for v in vals)
            mist[L] = f"{ch[L]} does not stay on one line through the origin: y / x is {lst}, which changes."
            if first:
                steps.append(f"Test {ch[L]}: {ratios(p2)}. These are not all the same, so this set is not one.")
                first = False
        steps.append(f"So the answer is {ch[good[0]]}.")
        return steps, check, mist

    # ---------- the origin ----------
    if n in (2, 29):
        key = q["correctAnswer"]
        assert ch[key] == "(0, 0)"
        steps = ["Zero of one amount always goes with zero of the other amount in a ratio.",
                 "That is x = 0 and y = 0, the point (0, 0), which is the origin.",
                 "So every line of equivalent ratios passes through (0, 0)."]
        check = "Check: take the ratio 2:3. Multiply both numbers by 0 and you get 0:0, the point (0, 0), on the line."
        mist = {}
        for L, tx in ch.items():
            if L != key:
                c, d = c_point(tx)
                mist[L] = f"{tx} has x = y = {c}. It is on the line only for the ratio 1:1, not for every ratio."
        return steps, check, mist

    if n in (8, 32):
        key = q["correctAnswer"]
        steps = ["The point (0, 0) means x = 0 and y = 0.",
                 "That is zero of one amount together with zero of the other amount.",
                 f"So the answer is: {strip_end(ch[key])}."]
        check = "Check: a ratio table can start at 0 and 0, such as 0 cups of mix with 0 cups of water."
        mist = {}
        for L, tx in ch.items():
            low = tx.lower()
            if L == key:
                continue
            if "largest" in low:
                mist[L] = "0 is the smallest amount on the graph, not the largest ratio."
            elif "1:1" in low:
                mist[L] = "A 1:1 ratio is the point (1, 1), one of each. The point (0, 0) is none of each."
        return steps, check, mist

    # ---------- steeper ----------
    if n == 35:
        steps = ["The steeper line goes up more for each 1 step to the right.",
                 "Line P passes through (1, 2), so y rises 2 for each 1 of x.",
                 "Line Q passes through (1, 5), so y rises 5 for each 1 of x.",
                 "5 is more than 2, so Line Q is steeper."]
        check = "Check: at x = 1 line Q is at y = 5 and line P is at y = 2, so Q is higher."
        assert q["correctAnswer"] == "C"
        return steps, check, {}

    if n == 36:
        x1, y1 = map(int, re.search(r"\((\d+), (\d+)\)", t).groups())
        k = Fraction(y1, x1)
        steps = [f"The line passes through ({x1}, {y1}), so y is {y1} when x is {x1}.",
                 f"For each 1 unit of x, y rises {y1} / {x1} = {fmt(k)}.",
                 f"So y rises {fmt(k)} for each 1 unit of x."]
        check = f"Check: {fmt(k)} x {x1} = {y1}, which is the y-value at x = {x1}."
        cands = [(Fraction(x1), f"{x1} is the x-value of the point, not the rise for 1 unit of x."),
                 (Fraction(y1 - x1), f"{y1 - x1} is {y1} - {x1}. The rise per 1 unit is found by dividing, not subtracting."),
                 (Fraction(y1), f"{y1} is the y-value of the point. That is the rise for {x1} units of x, not for 1.")]
        return steps, check, build_mistakes(q, c_num, k, cands)

    raise KeyError(n)
