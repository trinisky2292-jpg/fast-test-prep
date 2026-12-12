"""Lessons 7-3 (triangle area) and 7-4 (composite figures)."""
import re
from steps_t7_common import *


def half(n):
    return F(n) / 2


# ---------------- 7-3 ----------------
def h73(q):
    t = q["question"]
    # concept questions
    if t.startswith("Why does the triangle area formula have a 1/2"):
        steps = ["Draw a rectangle with the same base and height as the triangle.",
                 "A diagonal cuts that rectangle into 2 equal triangles.",
                 "So the formula has 1/2 in it because a triangle is half of a rectangle with the same base and height."]
        check = "Check: base 6 and height 4 give a rectangle of 6 x 4 = 24. The triangle is half of 24, which is 12."
        return build(q, "text", "Because a triangle is half of a rectangle with the same base and height", steps, check, [])
    if t.startswith("The area of a triangle equals one half times which two measurements"):
        steps = ["The formula is area = 1/2 x base x height.",
                 "So the area is one half times the base and height."]
        check = "Check: for base 8 and height 5, 1/2 x 8 x 5 = 20 uses only the base and the height."
        return build(q, "text", "Base and height", steps, check, [])
    if t.startswith("A rectangle and a triangle share the same base and height"):
        steps = ["Pick base 6 and height 4 as an example.",
                 "The rectangle has area 6 x 4 = 24.",
                 "The triangle has area 1/2 x 6 x 4 = 12.",
                 "12 is half of 24, so it is half the rectangle's area."]
        check = "Check: 12 + 12 = 24, so two of these triangles fill the rectangle."
        return build(q, "text", "It is half the rectangle's area", steps, check, [])
    if t.startswith("To use the triangle area formula, what does the height have to be"):
        steps = ["The height is measured at a right angle to the base.",
                 "It goes straight up from the base to the top point, not along a slanted side.",
                 "So the height is the straight-up distance from the base to the top point."]
        check = "Check: in the formula, the height pairs with the base at a right angle, just like the width of a rectangle pairs with its length."
        return build(q, "text", "The straight-up distance from the base to the top point", steps, check, [])

    lin = re.search(r"(?:base|height) (?:of )?\d+(?:\.\d+)? (\w+)", t)
    area_given = re.search(r"an area of (\d+)", t)
    if area_given:
        A = int(area_given.group(1))
        if "What is its height" in t:
            k = int(re.search(r"base of (\d+)", t).group(1))
            known, missing = "base", "height"
            b, h = k, None
        else:
            k = int(re.search(r"height of (\d+)", t).group(1))
            known, missing = "height", "base"
            b, h = None, k
        lu = re.search(r"(?:base|height) of \d+ (\w+)", t).group(1)
        dbl = 2 * A
        ans = F(dbl, k)
        bb, hh = (k, ans) if missing == "height" else (ans, k)
        steps = [f"The formula is area = 1/2 x base x height, so base x height is double the area.",
                 f"Double the area: 2 x {A} = {dbl}.",
                 f"Divide by the {known}: {dbl} / {k} = {fmt(ans)}.",
                 f"So the {missing} is {fmt(ans)} {lu}."]
        check = f"Check: 1/2 x {fmt(bb)} x {fmt(hh)} = {fmt(F(bb) * F(hh) / 2)}, which is the area we were given."
        cand = [
            (F(A, k), f"{fmt(F(A, k))} comes from dividing the area by the {known} without doubling it first."),
            (F(A, 2), f"{fmt(F(A, 2))} is half of the area. The area must be doubled, then divided by the {known}."),
            (dbl, f"{dbl} is the doubled area. It still has to be divided by the {known}."),
            (A - k, f"{A - k} comes from subtracting: {A} - {k}. The {missing} is found by dividing, not subtracting."),
        ]
        return build(q, "num", ans, steps, check, cand)

    b = F(re.search(r"base (?:of )?(\d+(?:\.\d+)?)", t).group(1))
    h = F(re.search(r"height (?:of )?(\d+(?:\.\d+)?)", t).group(1))
    lu = lin.group(1)
    au = unit_of(q)
    bh = b * h
    a = bh / 2
    steps = ["The area of a triangle is 1/2 x base x height.",
             f"The base is {fmt(b)} {lu} and the height is {fmt(h)} {lu}.",
             f"Multiply the base and the height: {fmt(b)} x {fmt(h)} = {fmt(bh)}.",
             f"Take half: {fmt(bh)} / 2 = {fmt(a)}.",
             f"So the area is {fmt(a)} {au}."]
    check = f"Check: double the answer. {fmt(a)} x 2 = {fmt(bh)}, which is {fmt(b)} x {fmt(h)}."
    cand = [
        (bh, f"{fmt(bh)} is base x height. That is the area of a rectangle; the triangle is half of it."),
        (b + h, f"{fmt(b + h)} comes from adding {fmt(b)} + {fmt(h)}. Area needs multiplying, then half."),
        (2 * bh, f"{fmt(2 * bh)} comes from doubling {fmt(bh)} instead of halving it."),
    ]
    return build(q, "num", a, steps, check, cand)


# ---------------- 7-4 ----------------
def tri(b, h):
    return F(b * h, 2)


def h74(q):
    t = q["question"]
    by = [(int(a), int(b)) for a, b in re.findall(r"(\d+) by (\d+)", t)]
    U = "square units"
    if t.startswith("What is the BEST first step") or t.startswith("What is the BEST way to find the area of an irregular polygon"):
        ans = "Break it into rectangles and triangles" if t.startswith("What is the BEST first step") else "Break it into rectangles and triangles, then add their areas"
        steps = ["A composite shape has no single formula of its own.",
                 "But rectangles and triangles each have a formula: length x width, and 1/2 x base x height.",
                 f"So the best {'first step' if t.startswith('What is the BEST first step') else 'way'} is to {ans[0].lower() + ans[1:]}."]
        check = "Check: after breaking the shape up, every piece should be a rectangle or a triangle you can measure."
        cand = [("Add up all the side lengths", "Adding the side lengths gives the distance around the shape, the perimeter, not the area.")]
        return build(q, "text", ans, steps, check, cand)
    if t.startswith("After you break a polygon into rectangles and triangles"):
        steps = ["Each piece now has its own area.",
                 "The whole shape is all of the pieces together.",
                 "So the last step is to add the areas of all the pieces together."]
        check = "Check: two pieces of area 15 and 8 together cover 15 + 8 = 23 square units."
        return build(q, "text", "Add the areas of all the pieces together", steps, check, [])

    # cut out
    if "cut out" in t:
        (a, b), (c, d) = by
        W, C = a * b, c * d
        ans = W - C
        steps = [f"Find the whole rectangle first: {a} x {b} = {W}.",
                 f"Find the piece that is cut out: {c} x {d} = {C}.",
                 f"Subtract the cut-out piece: {W} - {C} = {ans}.",
                 f"So the remaining area is {ans} {U}."]
        check = f"Check: {ans} + {C} = {W}. Putting the cut-out piece back gives the whole rectangle."
        cand = [(W, f"{W} is the whole rectangle. The cut-out area has to be subtracted."),
                (W + C, f"{W + C} comes from adding the cut-out area. It must be subtracted."),
                (C, f"{C} is just the area of the cut-out piece, not what remains."),
                (W - c, f"{W - c} subtracts only {c}, one side of the cut-out. Subtract its whole area, {c} x {d} = {C}.")]
        return build(q, "num", ans, steps, check, cand)

    # two triangles only
    m = re.search(r"two triangles, each with base (\d+) and height (\d+)", t)
    if m and not by:
        b, h = int(m.group(1)), int(m.group(2))
        one = tri(b, h)
        ans = 2 * one
        steps = [f"One triangle: 1/2 x base x height = 1/2 x {b} x {h}. {b} x {h} = {b * h}, and half of {b * h} is {fmt(one)}.",
                 f"There are two triangles: 2 x {fmt(one)} = {fmt(ans)}.",
                 f"So the total area is {fmt(ans)} {U}."]
        check = f"Check: two equal triangles make a rectangle {b} by {h}, and {b} x {h} = {b * h}."
        cand = [(one, f"{fmt(one)} is the area of only one triangle. There are two."),
                (2 * b * h, f"{2 * b * h} forgets to take half. Each triangle is 1/2 x {b} x {h} = {fmt(one)}."),
                (2 * (b + h), f"{2 * (b + h)} comes from adding {b} + {h} for each triangle. Area needs multiplying, then half.")]
        return build(q, "num", ans, steps, check, cand)

    # trapezoid: rectangle plus two triangles
    m = re.search(r"two triangles,? each with base (\d+) and height (\d+)", t)
    if m and len(by) == 1:
        (r1, r2) = by[0]
        b, h = int(m.group(1)), int(m.group(2))
        R = r1 * r2
        one = tri(b, h)
        ans = R + 2 * one
        steps = [f"Rectangle: {r1} x {r2} = {R}.",
                 f"One triangle: 1/2 x {b} x {h}. {b} x {h} = {b * h}, and half of {b * h} is {fmt(one)}.",
                 f"Two triangles: 2 x {fmt(one)} = {fmt(2 * one)}.",
                 f"Add: {R} + {fmt(2 * one)} = {fmt(ans)}.",
                 f"So the total area is {fmt(ans)} {U}."]
        check = f"Check: {fmt(ans)} - {fmt(2 * one)} = {R}, the rectangle's area."
        cand = [(R, f"{R} is only the rectangle. The two triangles must be added."),
                (R + one, f"{fmt(R + one)} adds only one triangle. There are two."),
                (R + 2 * b * h, f"{R + 2 * b * h} forgets to take half of each triangle. Each one is 1/2 x {b} x {h} = {fmt(one)}.")]
        return build(q, "num", ans, steps, check, cand)

    # rectangle area + triangle area given
    m = re.search(r"rectangle of area (\d+) and a triangle of area (\d+)", t)
    if m:
        a1, a2 = int(m.group(1)), int(m.group(2))
        ans = a1 + a2
        steps = [f"The shape is a rectangle (area {a1}) and a triangle (area {a2}). The total is the two areas added.",
                 f"{a1} + {a2} = {ans}.",
                 f"So the total area is {ans} {U}."]
        check = f"Check: {ans} - {a2} = {a1}, the rectangle's area."
        cand = [(a1 * a2, f"{a1 * a2} comes from multiplying the two areas. Areas of pieces are added."),
                (a1 - a2, f"{a1 - a2} comes from subtracting. The pieces are joined, so add.")]
        return build(q, "num", ans, steps, check, cand)

    # house / flag / arrow: rectangle plus one triangle
    m = re.search(r"base (\d+),? (?:and )?height (\d+)", t)
    if m and len(by) == 1:
        (r1, r2) = by[0]
        b, h = int(m.group(1)), int(m.group(2))
        R = r1 * r2
        T = tri(b, h)
        ans = R + T
        steps = [f"Rectangle: {r1} x {r2} = {R}.",
                 f"Triangle: 1/2 x base x height = 1/2 x {b} x {h}. {b} x {h} = {b * h}, and half of {b * h} is {fmt(T)}.",
                 f"Add the two parts: {R} + {fmt(T)} = {fmt(ans)}.",
                 f"So the total area is {fmt(ans)} {U}."]
        check = f"Check: {fmt(ans)} - {fmt(T)} = {R}, which is {r1} x {r2}, the rectangle."
        cand = [(R, f"{R} is only the rectangle. The triangle must be added."),
                (T, f"{fmt(T)} is only the triangle. The rectangle must be added."),
                (R + b * h, f"{R + b * h} forgets to take half of the triangle. It is 1/2 x {b} x {h} = {fmt(T)}."),
                (b * h, f"{b * h} is only the triangle without taking half. The rectangle is missing too.")]
        return build(q, "num", ans, steps, check, cand)

    # two rectangles
    if len(by) == 2:
        (a, b), (c, d) = by
        A1, A2 = a * b, c * d
        ans = A1 + A2
        steps = [f"First rectangle: {a} x {b} = {A1}.",
                 f"Second rectangle: {c} x {d} = {A2}.",
                 f"Add the two areas: {A1} + {A2} = {ans}.",
                 f"So the total area is {ans} {U}."]
        check = f"Check: {ans} - {A2} = {A1}, and {A1} / {a} = {b}, the other side of the first rectangle."
        cand = [(a + b + c + d, f"{a + b + c + d} comes from adding the side lengths {a} + {b} + {c} + {d}. Add the areas instead."),
                (A1 * A2, f"{A1 * A2} comes from multiplying the two areas. Areas of pieces are added."),
                (A1, f"{A1} is only the first rectangle. The second must be added."),
                (A2, f"{A2} is only the second rectangle. The first must be added.")]
        return build(q, "num", ans, steps, check, cand)
    raise Mismatch("no handler for question")
