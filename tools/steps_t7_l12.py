"""Lessons 7-1 (coordinate plane) and 7-2 (distance on a grid). Written by program from the question text."""
import re
from steps_t7_common import *

PT = r"\((-?\d+),\s*(-?\d+)\)"
QSIGN = {"I": (1, 1), "II": (-1, 1), "III": (-1, -1), "IV": (1, -1)}
QNAME = {v: k for k, v in QSIGN.items()}


def sg(v):
    return 1 if v > 0 else -1


def quad(x, y):
    return QNAME[(sg(x), sg(y))]


def pw(v):
    return "positive" if v > 0 else "negative"


def sgn_txt(v):
    return "+" if v > 0 else "-"


def P(x, y):
    return f"({x}, {y})"


def pts_of(t):
    return [(int(a), int(b)) for a, b in re.findall(PT, t)]


# ---------------- lesson 7-1 ----------------
def quadrant_of(q, x, y):
    qn = quad(x, y)
    steps = [
        f"The point is {P(x, y)}. Look at the sign of each number.",
        f"The x-coordinate is {x}. It is {pw(x)}, so the point is {'right' if x > 0 else 'left'} of the y-axis.",
        f"The y-coordinate is {y}. It is {pw(y)}, so the point is {'above' if y > 0 else 'below'} the x-axis.",
        f"{'Right' if x > 0 else 'Left'} and {'above' if y > 0 else 'below'} is Quadrant {qn}.",
        f"So {P(x, y)} is in Quadrant {qn}.",
    ]
    check = (f"Check: Quadrant I is (+, +), II is (-, +), III is (-, -) and IV is (+, -). "
             f"The signs of {P(x, y)} are ({sgn_txt(x)}, {sgn_txt(y)}), which is Quadrant {qn}.")
    cand = []
    for Q, (sx, sy) in QSIGN.items():
        d = (sx != sg(x)) + (sy != sg(y))
        if d == 1:
            if sx != sg(x):
                s = f"Quadrant {Q} needs a {pw(sx)} x-coordinate, but x is {x}."
            else:
                s = f"Quadrant {Q} needs a {pw(sy)} y-coordinate, but y is {y}."
            cand.append((f"Quadrant {Q}", s))
    return build(q, "text", f"Quadrant {qn}", steps, check, cand)


def which_point_in_quadrant(q, Q):
    sx, sy = QSIGN[Q]
    pts = {L: pts_of(t)[0] for L, t in q["choices"].items()}
    steps = [f"Quadrant {Q} needs a {pw(sx)} x-coordinate and a {pw(sy)} y-coordinate."]
    ans = None
    cand = []
    for L in "ABCD":
        x, y = pts[L]
        qq = quad(x, y)
        steps.append(f"{P(x, y)}: x is {pw(x)}, y is {pw(y)}, so Quadrant {qq}.")
        if qq == Q:
            ans = P(x, y)
        else:
            cand.append((P(x, y), f"{P(x, y)} has a {pw(x)} x and a {pw(y)} y, so it is in Quadrant {qq}, not Quadrant {Q}."))
    steps.append(f"Only {ans} is in Quadrant {Q}.")
    check = f"Check: {ans} has signs ({sgn_txt(sx)}, {sgn_txt(sy)}), exactly what Quadrant {Q} needs."
    return build(q, "text", ans, steps, check, cand)


def axis_of(q, x, y):
    if x == 0:
        ans = "The y-axis"
        steps = [
            f"The point is {P(x, y)}. The x-coordinate is 0.",
            "An x-coordinate of 0 means no move left or right from the origin.",
            f"We only move {abs(y)} {'up' if y > 0 else 'down'}, along the vertical line.",
            "The vertical line is the y-axis. So the point lies on the y-axis.",
        ]
        check = "Check: every point on the y-axis has 0 as its first number, and this point does."
        wrong = "The x-axis"
        why = "A point on the x-axis has a y-coordinate of 0. This point has an x-coordinate of 0, so it is on the y-axis."
    else:
        ans = "The x-axis"
        steps = [
            f"The point is {P(x, y)}. The y-coordinate is 0.",
            "A y-coordinate of 0 means no move up or down from the origin.",
            f"We only move {abs(x)} {'right' if x > 0 else 'left'}, along the horizontal line.",
            "The horizontal line is the x-axis. So the point lies on the x-axis.",
        ]
        check = "Check: every point on the x-axis has 0 as its second number, and this point does."
        wrong = "The y-axis"
        why = "A point on the y-axis has an x-coordinate of 0. This point has a y-coordinate of 0, so it is on the x-axis."
    return build(q, "text", ans, steps, check, [(wrong, why)])


def plot_move(q, x, y):
    def d1(v):
        return "right" if v > 0 else "left"

    def d2(v):
        return "up" if v > 0 else "down"

    ans = f"Move {abs(x)} {d1(x)}, then {abs(y)} {d2(y)}"
    steps = [
        f"In {P(x, y)} the first number, {x}, is the x-coordinate. It tells you the left or right move.",
        f"{x} is {pw(x)}, so move {abs(x)} {d1(x)}.",
        f"The second number, {y}, is the y-coordinate. It tells you the up or down move.",
        f"{y} is {pw(y)}, so move {abs(y)} {d2(y)}.",
        f"So the moves are: {ans[0].lower() + ans[1:]}.",
    ]
    check = f"Check: you end {abs(x)} {d1(x)} of the origin and {abs(y)} {d2(y)}, which is the point {P(x, y)}."
    ck = {}
    for L, t in q["choices"].items():
        m = re.match(r"Move (\d+) (left|right|up|down), then (\d+) (left|right|up|down)$", t)
        ck[L] = m.groups() if m else None
    notes = {}
    for L, g in ck.items():
        if g is None or q["choices"][L] == ans:
            continue
        n1, dd1, n2, dd2 = int(g[0]), g[1], int(g[2]), g[3]
        horiz = ("left", "right")
        if dd1 in horiz and dd2 not in horiz:
            if (n1, n2) == (abs(x), abs(y)):
                bad = []
                if dd1 != d1(x):
                    bad.append(f"x is {pw(x)}, so the left or right move is {d1(x)}, not {dd1}")
                if dd2 != d2(y):
                    bad.append(f"y is {pw(y)}, so the up or down move is {d2(y)}, not {dd2}")
                if bad:
                    notes[L] = "The direction is wrong: " + "; ".join(bad) + "."
            elif (n1, n2) == (abs(y), abs(x)) and dd1 == d1(x) and dd2 == d2(y):
                notes[L] = f"The two numbers are swapped. The first number, {x}, is the left or right move, and the second, {y}, is the up or down move."
        elif dd1 not in horiz and dd2 in horiz:
            if (n1, n2) == (abs(x), abs(y)):
                notes[L] = f"The first number, {x}, is given an up or down move. The first number is the x-coordinate, so it is the left or right move."
            elif (n1, n2) == (abs(y), abs(x)) and dd1 == d2(y) and dd2 == d1(x):
                notes[L] = f"The up or down move was done first. The x-coordinate, {x}, comes first and is the left or right move."
    return ans, steps, check, notes


def reflect_one(q, x, y, axis):
    if axis == "x":
        nx, ny = x, -y
        rule = "Reflecting across the x-axis flips the point over the horizontal axis. Only the y-coordinate changes sign."
        step2 = f"The y-coordinate changes sign: {y} becomes {-y}. The x-coordinate stays {x}."
        check = f"Check: {y} and {-y} are the same distance from 0 on opposite sides, and the x-coordinate {x} did not change."
        cand = [
            (P(-x, y), f"{P(-x, y)} changes the sign of x instead of y. Across the x-axis, y changes sign and x stays {x}."),
            (P(-x, -y), f"{P(-x, -y)} changes both signs. A reflection across one axis changes only one sign."),
            (P(y, x), f"{P(y, x)} swaps the two numbers. Swapping is not a reflection across the x-axis."),
        ]
    else:
        nx, ny = -x, y
        rule = "Reflecting across the y-axis flips the point over the vertical axis. Only the x-coordinate changes sign."
        step2 = f"The x-coordinate changes sign: {x} becomes {-x}. The y-coordinate stays {y}."
        check = f"Check: {x} and {-x} are the same distance from 0 on opposite sides, and the y-coordinate {y} did not change."
        cand = [
            (P(x, -y), f"{P(x, -y)} changes the sign of y instead of x. Across the y-axis, x changes sign and y stays {y}."),
            (P(-x, -y), f"{P(-x, -y)} changes both signs. A reflection across one axis changes only one sign."),
            (P(y, x), f"{P(y, x)} swaps the two numbers. Swapping is not a reflection across the y-axis."),
        ]
    steps = [f"The point is {P(x, y)}. {rule}", step2, f"So {P(x, y)} becomes {P(nx, ny)}."]
    return build(q, "text", P(nx, ny), steps, check, cand)


def reflect_which_axis(q, p1, p2):
    (a, b), (c, d) = p1, p2
    if a == c and b == -d:
        ans = "The x-axis"
        steps = [f"Compare {P(a, b)} and {P(c, d)}. The x-coordinates are the same: {a}.",
                 f"The y-coordinates are {b} and {d}: same size, opposite signs.",
                 "Only the y-coordinate changed sign, so the mirror line is the x-axis."]
        check = f"Check: reflecting {P(a, b)} across the x-axis gives {P(a, -b)}, which is the second point."
        cand = [("The y-axis", f"The y-axis would change the sign of x. Here x stays {a}, only y changes."),
                ("Both axes", "Reflecting across both axes would change both signs. Here only one sign changed.")]
    elif b == d and a == -c:
        ans = "The y-axis"
        steps = [f"Compare {P(a, b)} and {P(c, d)}. The y-coordinates are the same: {b}.",
                 f"The x-coordinates are {a} and {c}: same size, opposite signs.",
                 "Only the x-coordinate changed sign, so the mirror line is the y-axis."]
        check = f"Check: reflecting {P(a, b)} across the y-axis gives {P(-a, b)}, which is the second point."
        cand = [("The x-axis", f"The x-axis would change the sign of y. Here y stays {b}, only x changes."),
                ("Both axes", "Reflecting across both axes would change both signs. Here only one sign changed.")]
    else:
        raise Mismatch("unexpected reflection pair")
    return build(q, "text", ans, steps, check, cand)


def h71(q):
    t = q["question"]
    pts = pts_of(t)
    if t.startswith("In which quadrant is the point"):
        return quadrant_of(q, *pts[0])
    m = re.match(r"Which point lies in Quadrant (\w+)\?", t)
    if m:
        return which_point_in_quadrant(q, m.group(1))
    if t.startswith("On which axis does the point"):
        return axis_of(q, *pts[0])
    if t.startswith("To plot the point"):
        ans, steps, check, notes = plot_move(q, *pts[0])
        res = build(q, "text", ans, steps, check, [])
        res["mistakes"] = notes
        return res
    if "is reflected across the" in t and "then across" not in t:
        axis = re.search(r"across the (x|y)-axis", t).group(1)
        return reflect_one(q, *pts[0], axis)
    if t.startswith("The points") and "reflections of each other" in t:
        return reflect_which_axis(q, pts[0], pts[1])
    if "reflected across the x-axis, then across the y-axis" in t:
        x, y = pts[0]
        s1 = (x, -y)
        s2 = (-s1[0], s1[1])
        steps = [f"Start at {P(x, y)}.",
                 f"Across the x-axis the y-coordinate changes sign: {P(x, y)} becomes {P(*s1)}.",
                 f"Then across the y-axis the x-coordinate changes sign: {P(*s1)} becomes {P(*s2)}.",
                 f"So the point ends at {P(*s2)}."]
        check = f"Check: both signs ended up flipped from the start ({x} to {s2[0]}, {y} to {s2[1]}), as two reflections should do."
        cand = [(P(*s1), f"{P(*s1)} is where the point is after only the first reflection. The question asks for both."),
                (P(-x, y), f"{P(-x, y)} comes from doing only the reflection across the y-axis."),
                (P(y, x), "The numbers were swapped. Swapping is not a reflection across an axis.")]
        return build(q, "text", P(*s2), steps, check, cand)
    if t.startswith("The point (2, 3) is reflected across the x-axis to one point"):
        return reflect_one(q, 2, 3, "x")
    if t.startswith("How far up or down is the point (5, 0)"):
        steps = ["The point is (5, 0). The up or down distance from the x-axis is the y-coordinate.",
                 "The y-coordinate is 0, so the point has not moved up or down.",
                 "So the distance is 0 units. The point is on the x-axis."]
        check = "Check: (5, 0) is 5 units right of the origin and level with it, so it sits on the x-axis."
        why = "Here 5 is the x-coordinate, the left or right move. The up or down distance is the y-coordinate, 0."
        cand = [("5 units down", why), ("5 units up", why)]
        return build(q, "text", "0 units; it is on the x-axis", steps, check, cand)
    if t.startswith("What are the coordinates of the origin"):
        steps = ["The origin is the starting point when you plot a point.",
                 "At the start you have moved 0 left or right and 0 up or down.",
                 "So the origin is (0, 0)."]
        check = "Check: plotting (0, 0) means moving 0 and 0, so you stay where you started."
        cand = [("(0, 1)", "(0, 1) is 0 across and 1 up, so it is 1 above the origin."),
                ("(1, 0)", "(1, 0) is 1 across and 0 up, so it is 1 to the right of the origin."),
                ("(1, 1)", "(1, 1) is 1 right and 1 up, so it is not at the origin.")]
        return build(q, "text", "(0, 0)", steps, check, cand)
    if t.startswith("In the ordered pair") and "LEFT or RIGHT" in t:
        a, b = pts[0]
        steps = ["In an ordered pair, the first number is the x-coordinate. It tells you the left or right move.",
                 f"In {P(a, b)} the first number is {a}.",
                 f"So {a} tells you how far to move left or right."]
        check = f"Check: to plot {P(a, b)}, move {a} right first, then {b} up."
        cand = [(str(b), f"{b} is the second number, the y-coordinate. It tells you the up or down move.")]
        return build(q, "text", str(a), steps, check, cand)
    if t.startswith("In the ordered pair") and "y-coordinate" in t:
        a, b = pts[0]
        steps = ["In an ordered pair (x, y), the second number is the y-coordinate.",
                 f"In {P(a, b)} the second number is {b}.",
                 f"So the y-coordinate is {b}."]
        check = f"Check: the y-coordinate tells you the up or down move, so {P(a, b)} goes {b} up."
        cand = [(str(a), f"{a} is the first number, the x-coordinate, not the y-coordinate.")]
        return build(q, "text", str(b), steps, check, cand)
    m = re.match(r"A point sits (\d+) units left and (\d+) units down", t)
    if m:
        l, d = int(m.group(1)), int(m.group(2))
        steps = [f"Left means a negative x-coordinate. {l} units left gives an x-coordinate of -{l}.",
                 f"Down means a negative y-coordinate. {d} units down gives a y-coordinate of -{d}.",
                 f"The point is {P(-l, -d)}."]
        check = f"Check: from {P(-l, -d)}, going {l} right and {d} up gets you back to the origin."
        cand = [(P(l, -d), f"{P(l, -d)} has a positive x. Left is negative, so x must be -{l}."),
                (P(l, d), f"{P(l, d)} has both numbers positive. Left and down are both negative."),
                (P(-l, d), f"{P(-l, d)} has a positive y. Down is negative, so y must be -{d}.")]
        return build(q, "text", P(-l, -d), steps, check, cand)
    if t.startswith("The origin (0, 0) is the point where"):
        steps = ["The x-axis is the horizontal number line. The y-axis is the vertical number line.",
                 "They cross at the point (0, 0), the origin.",
                 "So the origin is where the x-axis and y-axis cross."]
        check = "Check: at the origin both coordinates are 0, so you have not yet moved left, right, up or down."
        return build(q, "text", "The x-axis and y-axis cross", steps, check, [])
    raise Mismatch("no handler for question")


# ---------------- lesson 7-2 ----------------
def dist_steps(p1, p2):
    (x1, y1), (x2, y2) = p1, p2
    if y1 == y2:
        lo, hi = sorted([x1, x2])
        steps = [f"Both points have a y-coordinate of {y1}, so they are on the same horizontal line.",
                 f"Subtract the x-coordinates, the bigger minus the smaller: {sub_text(hi, lo)}.",
                 f"Distance is never negative, so the points are {hi - lo} units apart."]
        axis = "x"
        shared = y1
    elif x1 == x2:
        lo, hi = sorted([y1, y2])
        steps = [f"Both points have an x-coordinate of {x1}, so they are on the same vertical line.",
                 f"Subtract the y-coordinates, the bigger minus the smaller: {sub_text(hi, lo)}.",
                 f"Distance is never negative, so the points are {hi - lo} units apart."]
        axis = "y"
        shared = x1
    else:
        raise Mismatch("points not on one line")
    d = hi - lo
    check = f"Check: start at {lo} and count {d} steps along the line: {lo} + {d} = {hi}, the other coordinate."
    a, b = lo, hi
    cand = []
    if (a < 0) != (b < 0) and a != 0 and b != 0:
        cand.append((abs(abs(b) - abs(a)),
                     f"{abs(abs(b) - abs(a))} comes from {max(abs(a), abs(b))} - {min(abs(a), abs(b))}, treating {a} as if it were {abs(a)}. "
                     f"{a} is on the other side of 0, so the two sizes are added: {abs(a)} + {abs(b)} = {d}."))
    else:
        cand.append((abs(a) + abs(b),
                     f"{abs(a) + abs(b)} comes from adding the sizes: {abs(a)} + {abs(b)}. For two numbers on the same side of 0, subtract instead."))
    expr = sub_text(hi, lo).split(" = ")[0]
    cand.append((d + 1, f"{d + 1} counts both end points. The distance is the gap between them: {expr} = {d}."))
    cand.append((shared, f"{shared} is the {'y' if axis == 'x' else 'x'}-coordinate that both points share. It does not give the distance."))
    return d, steps, check, cand


def rect_parts(pts):
    xs = sorted({p[0] for p in pts})
    ys = sorted({p[1] for p in pts})
    if len(xs) != 2 or len(ys) != 2:
        raise Mismatch("not an axis-aligned rectangle")
    return xs[0], xs[1], ys[0], ys[1]


def h72(q):
    t = q["question"]
    pts = pts_of(t)
    unit = unit_of(q)
    if t.startswith("To find the distance between two points on the same horizontal line"):
        steps = ["Points on the same horizontal line have the same y-coordinate.",
                 "They differ only in their x-coordinates.",
                 "So to find the distance, subtract their x-coordinates."]
        check = "Check: for (1, 5) and (9, 5), 9 - 1 = 8, and counting along the line from 1 to 9 also gives 8."
        cand = [("add their x-coordinates", "Adding gives 1 + 9 = 10 for (1, 5) and (9, 5), but the gap is 8. Subtract to find a gap."),
                ("subtract their y-coordinates", "The y-coordinates are the same on a horizontal line, so subtracting them always gives 0.")]
        return build(q, "text", "subtract their x-coordinates", steps, check, cand)
    if t.startswith("To find the distance between two points on the same vertical line"):
        steps = ["Points on the same vertical line have the same x-coordinate.",
                 "They differ only in their y-coordinates.",
                 "So to find the distance, subtract their y-coordinates."]
        check = "Check: for (3, 2) and (3, 10), 10 - 2 = 8, and counting up the line from 2 to 10 also gives 8."
        cand = [("add their y-coordinates", "Adding gives 2 + 10 = 12 for (3, 2) and (3, 10), but the gap is 8. Subtract to find a gap."),
                ("subtract their x-coordinates", "The x-coordinates are the same on a vertical line, so subtracting them always gives 0.")]
        return build(q, "text", "subtract their y-coordinates", steps, check, cand)
    m = re.match(r"(Which two points|Which pair of points) (?:are|is) exactly (\d+) units apart", t)
    if m:
        N = int(m.group(2))
        steps = [f"Find the distance for each pair by subtracting the coordinates that change. We want {N}."]
        ans = None
        cand = []
        for L in "ABCD":
            a, b = pts_of(q["choices"][L])
            d, *_ = dist_steps(a, b)
            lab = q["choices"][L]
            if a[1] == b[1]:
                steps.append(f"{lab}: the x-coordinates give {max(a[0], b[0])} - {min(a[0], b[0])} = {d}.")
            else:
                steps.append(f"{lab}: the y-coordinates give {max(a[1], b[1])} - {min(a[1], b[1])} = {d}.")
            if d == N:
                ans = lab
            else:
                cand.append((lab, f"These points are {d} units apart, not {N}."))
        steps.append(f"Only {ans} gives {N}.")
        check = f"Check: from the first point of {ans}, count {N} steps along the line to reach the second point."
        return build(q, "text", ans, steps, check, cand)
    if "corners" in t or "corners at" in t or "has corners" in t:
        x0, x1, y0, y1 = rect_parts(pts)
        L, W = x1 - x0, y1 - y0
        s_len = f"The corners run from {x0} to {x1} across, so the length is {sub_text(x1, x0)}."
        s_wid = f"The corners run from {y0} to {y1} up and down, so the width is {sub_text(y1, y0)}."
        if "length" in t:
            steps = [s_len, f"So the length is {L} units."]
            check = f"Check: count along the bottom edge from {x0} to {x1}: {L} units."
            cand = [(W, f"{W} is the vertical side, the width. The horizontal side is the length.")]
            return build(q, "num", L, steps, check, cand)
        if "area" in t:
            A = L * W
            steps = [s_len, s_wid, "Area is length times width.", f"{L} x {W} = {A}, so the area is {A} square units."]
            check = f"Check: {A} / {W} = {L}, the length we started with."
            cand = [(2 * (L + W), f"{2 * (L + W)} is the distance around the rectangle, the perimeter: 2 x ({L} + {W}). Area is length x width."),
                    (L + W, f"{L + W} comes from adding {L} + {W}. Area needs multiplying: {L} x {W}."),
                    (L, f"{L} is only one side. Multiply the two sides: {L} x {W}.")]
            return build(q, "num", A, steps, check, cand)
        if "perimeter" in t:
            Pm = 2 * (L + W)
            steps = [s_len, s_wid, "Perimeter is the distance around: 2 x (length + width).",
                     f"{L} + {W} = {L + W}, and 2 x {L + W} = {Pm}. So the perimeter is {Pm} units."]
            check = f"Check: walk around the edges: {L} + {W} + {L} + {W} = {Pm}."
            cand = [(L * W, f"{L * W} is length x width, the area. Perimeter adds the sides around the edge."),
                    (L + W, f"{L + W} is only half of the way around. Double it: 2 x {L + W} = {Pm}.")]
            return build(q, "num", Pm, steps, check, cand)
    if len(pts) == 2:
        d, steps, check, cand = dist_steps(pts[0], pts[1])
        return build(q, "num", d, steps, check, [(k, s) for k, s in cand])
    raise Mismatch("no handler for question")
