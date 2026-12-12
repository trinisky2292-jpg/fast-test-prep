"""Lessons 7-6 (surface area of prisms), 7-7 (surface area of pyramids), 7-8 (volume of prisms)."""
import math
import re
from steps_t7_common import *


# ---------------- 7-6 ----------------
def h76(q):
    t = q["question"]
    U = unit_of(q)
    # --- concept questions ---
    if t.startswith("Surface area is the total area of what part") or t.startswith("Surface area measures the total area of which part"):
        inside = "The inside space" if "what part" in t else "The space inside it"
        ans = "All of its faces" if "what part" in t else "All of its outer faces"
        steps = ["Surface area is the amount of flat surface that covers the outside of a solid.",
                 "That means the area of every face added together.",
                 f"So surface area is the total area of {ans.lower()}."]
        check = "Check: wrapping paper that covers a box exactly is as big as all its faces together."
        cand = [(inside, "The space inside a solid is its volume, not its surface area.")]
        return build(q, "text", ans, steps, check, cand)
    if t.startswith("How many faces of a rectangular prism") or t.startswith("How many faces do you add"):
        steps = ["A rectangular prism has a top and a bottom.",
                 "It has a front and a back, and a left and a right side.",
                 "2 + 2 + 2 = 6, so you add the areas of 6 faces."]
        check = "Check: a box has 6 sides to wrap, and surface area covers all of them."
        cand = [("4", "4 counts only the side faces and leaves out the top and the bottom."),
                ("5", "5 leaves out one of the 6 faces."),
                ("8", "8 is the number of corners (vertices) of a box, not its faces.")]
        return build(q, "text", "6", steps, check, cand)
    if t.startswith("In the surface area of a rectangular prism, opposite faces"):
        steps = ["In a rectangular prism the top and bottom match, the front and back match, and the left and right match.",
                 "Matching faces have the same area.",
                 "So they are equal in area."]
        check = "Check: in a 4 by 3 by 2 box, the top and bottom are both 4 x 3 = 12."
        return build(q, "text", "They are equal in area", steps, check, [])
    if t.startswith("Surface area is always measured in which units"):
        steps = ["Surface area is an area, so it is counted in squares.",
                 "Area units are square units, such as square cm.",
                 "So surface area is measured in square units."]
        check = "Check: a face with sides 3 and 2 has area 3 x 2 = 6 square units, so squares are what we count."
        cand = [("cubic units", "Cubic units are used for volume, the space inside a solid. Surface area covers the outside.")]
        return build(q, "text", "square units", steps, check, cand)

    # --- cube, area of one face from the total ---
    m = re.match(r"A cube has a surface area of (\d+) square units", t)
    if m:
        S = int(m.group(1))
        one = F(S, 6)
        steps = ["A cube has 6 equal square faces, so divide the total by 6.",
                 f"{S} / 6 = {fmt(one)}.",
                 f"So one face is {fmt(one)} square units."]
        check = f"Check: 6 x {fmt(one)} = {fmt(6 * one)}, the surface area we were given."
        cand = [(6, "6 is the number of faces. The area of one face is the total divided by 6.")]
        return build(q, "num", one, steps, check, cand)

    # --- cube ---
    m = re.search(r"cube with (?:edges of )?(\d+)", t)
    if m:
        e = int(m.group(1))
        face = e * e
        ans = 6 * face
        steps = [f"A cube has 6 faces, and every face is a square with side {e}.",
                 f"One face: {e} x {e} = {face}.",
                 f"All 6 faces: 6 x {face} = {ans}.",
                 f"So the surface area is {ans} {U}."]
        check = f"Check: {ans} / 6 = {face}, and {face} = {e} x {e}."
        cand = [(face, f"{face} is the area of just one face. A cube has 6 faces."),
                (e ** 3, f"{e ** 3} is {e} x {e} x {e}, the volume. Surface area adds the areas of the faces."),
                (6 * e, f"{6 * e} is 6 x {e}. Each face has area {e} x {e}, not just {e}."),
                (6 * e ** 3, f"{6 * e ** 3} is 6 x the volume. Each face has area {e} x {e} = {face}.")]
        return build(q, "num", ans, steps, check, cand)

    m = re.search(r"(\d+) by (\d+) by (\d+)", t)
    fm = re.search(r"\((\d+) by (\d+)\)", t)
    # --- one face of a prism ---
    if m and fm and "face" in t:
        l, w, h = (int(m.group(i)) for i in (1, 2, 3))
        a, b = int(fm.group(1)), int(fm.group(2))
        area = a * b
        name = "top" if "top" in t else "front" if "front" in t else "bottom"
        steps = [f"The {name} face is {a} by {b}.",
                 "The area of a face is its two sides multiplied.",
                 f"{a} x {b} = {area}, so the area is {area} square units."]
        check = f"Check: {area} / {a} = {b}, the other side of the face."
        cand = [(l * w * h, f"{l * w * h} is {l} x {w} x {h}, the volume. A single face uses just two of the sides.")]
        for x, y in ((l, w), (l, h), (w, h)):
            if x * y != area:
                cand.append((x * y, f"{x * y} is {x} x {y}, a different face of the box. Use the two sides named in the question: {a} by {b}."))
        return build(q, "num", area, steps, check, cand)

    # --- top face given only as "the top face" of a box l by w by h ---
    if m and "top face" in t:
        l, w, h = (int(m.group(i)) for i in (1, 2, 3))
        area = l * w
        steps = [f"The box is {l} by {w} by {h}. The top face uses the length and the width: {l} by {w}.",
                 "The area of a face is its two sides multiplied.",
                 f"{l} x {w} = {area}, so the area is {area} square units."]
        check = f"Check: {area} / {l} = {w}, the other side of the top face."
        cand = [(l * w * h, f"{l * w * h} is {l} x {w} x {h}, the volume. A single face uses just two of the sides.")]
        for x, y in ((l, h), (w, h)):
            if x * y != area:
                cand.append((x * y, f"{x * y} is {x} x {y}, a different face of the box. The top face is {l} by {w}."))
        return build(q, "num", area, steps, check, cand)

    # --- whole rectangular prism ---
    if m:
        l, w, h = (int(m.group(i)) for i in (1, 2, 3))
        a1, a2, a3 = l * w, l * h, w * h
        ans = 2 * (a1 + a2 + a3)
        steps = [f"The box is {l} long, {w} wide and {h} high. Opposite faces are equal, so find 3 face areas and double each.",
                 f"Top and bottom: {l} x {w} = {a1} each, so 2 x {a1} = {2 * a1}.",
                 f"Front and back: {l} x {h} = {a2} each, so 2 x {a2} = {2 * a2}.",
                 f"Two sides: {w} x {h} = {a3} each, so 2 x {a3} = {2 * a3}.",
                 f"Add all six faces: {2 * a1} + {2 * a2} + {2 * a3} = {ans}.",
                 f"So the surface area is {ans} {U}."]
        check = f"Check: add the three different faces once: {a1} + {a2} + {a3} = {a1 + a2 + a3}. Doubling gives {2 * (a1 + a2 + a3)}."
        v = l * w * h
        cand = [(v, f"{v} is {l} x {w} x {h}, the volume. Surface area adds the areas of the six faces."),
                (a1 + a2 + a3, f"{a1 + a2 + a3} adds only three faces. Opposite faces match, so double it."),
                (2 * v, f"{2 * v} is double the volume. Surface area adds up the face areas instead.")]
        return build(q, "num", ans, steps, check, cand)
    raise Mismatch("no handler for question")


# ---------------- 7-7 ----------------
def h77(q):
    t = q["question"]
    U = "square units"
    if t.startswith("To find the surface area of a pyramid") or t.startswith("To find a pyramid's surface area"):
        steps = ["A pyramid has one base and several triangle faces.",
                 "Surface area is the area of every face together.",
                 "So add the base area to the areas of all the triangular faces."]
        check = "Check: a square pyramid with base area 16 and four triangles of 10 has 16 + 40 = 56."
        cand = [("The base area again", "The base only counts once. The triangle faces have to be added."),
                ("The base area a second time", "The base only counts once. The triangle faces have to be added.")]
        return build(q, "text", "The areas of all the triangular faces", steps, check, cand)
    if t.startswith("How many triangular faces does a square pyramid have"):
        steps = ["A square pyramid has a square base with 4 sides.",
                 "Each side of the square has one triangle rising from it.",
                 "So it has 4 triangular faces."]
        check = "Check: 4 triangles + 1 square base = 5 faces in all."
        cand = [("3", "3 is the number of side faces of a triangular pyramid, not a square pyramid."),
                ("5", "5 is the total number of faces, including the square base.")]
        return build(q, "text", "4", steps, check, cand)
    if t.startswith("How many triangular side faces does a triangular pyramid have"):
        steps = ["A triangular pyramid has a triangle for its base.",
                 "A triangle has 3 sides, and each side has one triangle face rising from it.",
                 "So it has 3 triangular side faces."]
        check = "Check: 3 side faces + 1 base = 4 faces in all."
        cand = [("4", "4 is the total number of faces, including the base.")]
        return build(q, "text", "3", steps, check, cand)
    if t.startswith("How many faces does a square pyramid have in all"):
        steps = ["A square pyramid has 1 square base.",
                 "It has 4 triangle faces.",
                 "1 + 4 = 5, so it has 5 faces in all."]
        check = "Check: count a pyramid on a table: 4 triangles you can see, plus 1 square underneath."
        cand = [("4", "4 counts only the triangles and leaves out the square base.")]
        return build(q, "text", "5", steps, check, cand)

    # --- tent: sloped sides only ---
    if "only the 4 sloped sides" in t or "only the sloped sides" in t:
        f = int(re.search(r"(?:has|of|with) area (\d+)", t).group(1))
        s = int(re.search(r"(\d+) by (\d+)", t).group(1))
        base = s * s
        ans = 4 * f
        steps = ["The question asks only for the sloped sides, so the floor is not included.",
                 f"There are 4 triangle faces, each with area {f}: 4 x {f} = {ans}.",
                 f"So the fabric for the sloped sides is {ans} {U}."]
        check = f"Check: {ans} / 4 = {f}, the area of one triangle face."
        cand = [(base, f"{base} is the floor, {s} x {s}. The question asks for the sloped sides only."),
                (ans + base, f"{ans + base} includes the floor. The question asks for the sloped sides only."),
                (f, f"{f} is only one triangle face. There are 4 sloped sides."),
                (5 * f, f"{5 * f} counts 5 triangles. A square pyramid has only 4.")]
        return build(q, "num", ans, steps, check, cand)

    # --- base area and total of the faces given ---
    m = re.search(r"base area of (\d+) and (?:its|the) 4 (?:triangular |triangle )?faces total (\d+)", t)
    if m:
        B, T = int(m.group(1)), int(m.group(2))
        ans = B + T
        steps = [f"The base area is {B}. The 4 triangle faces together are {T}.",
                 "Surface area is the base plus all the triangle faces.",
                 f"{B} + {T} = {ans}.",
                 f"So the surface area is {ans} {U}."]
        check = f"Check: {ans} - {T} = {B}, the base area."
        cand = [(T, f"{T} is only the triangle faces. The base must be added."),
                (B, f"{B} is only the base. The triangle faces must be added."),
                (abs(T - B), f"{abs(T - B)} comes from subtracting. The faces of a solid are added.")]
        return build(q, "num", ans, steps, check, cand)

    # --- triangular pyramid ---
    if "triangular pyramid" in t:
        mm = re.search(r"base area of (\d+)", t) or re.search(r"base with area (\d+)", t)
        B = int(mm.group(1))
        f = int(re.search(r"each (?:have |has )?(?:of )?area (\d+)", t).group(1))
        ans = B + 3 * f
        steps = [f"The base area is {B}.",
                 f"There are 3 triangle side faces, each with area {f}: 3 x {f} = {3 * f}.",
                 f"Add the base and the sides: {B} + {3 * f} = {ans}.",
                 f"So the surface area is {ans} {U}."]
        check = f"Check: {ans} - {3 * f} = {B}, the base area."
        cand = [(3 * f, f"{3 * f} is only the 3 side faces. The base must be added."),
                (B, f"{B} is only the base. The side faces must be added."),
                (B + f, f"{B + f} adds only one side face. There are 3."),
                (B + 4 * f, f"{B + 4 * f} uses 4 side faces. A triangular pyramid has 3.")]
        return build(q, "num", ans, steps, check, cand)

    # --- square pyramid, square base, equal triangle faces ---
    m = re.search(r"base that is (\d+) by (\d+)", t)
    if m:
        s = int(m.group(1))
        f = int(re.search(r"(?:has|of|with) area (\d+)", t).group(1))
        base = s * s
        ans = base + 4 * f
        steps = [f"The base is a square {s} by {s}, so its area is {s} x {s} = {base}.",
                 f"There are 4 triangle faces, each with area {f}: 4 x {f} = {4 * f}.",
                 f"Surface area = base area + all the triangle faces: {base} + {4 * f} = {ans}.",
                 f"So the surface area is {ans} {U}."]
        check = f"Check: {ans} - {4 * f} = {base}, the base area."
        cand = [(4 * f, f"{4 * f} is only the 4 triangle faces. The base must be added."),
                (base, f"{base} is only the base. The triangle faces must be added."),
                (base + f, f"{base + f} adds only one triangle face. There are 4."),
                (2 * base + 4 * f, f"{2 * base + 4 * f} counts the base twice. The base is added once."),
                (4 * base, f"{4 * base} multiplies the base by 4. The base is added once, to the 4 triangle faces.")]
        return build(q, "num", ans, steps, check, cand)
    raise Mismatch("no handler for question")


# ---------------- 7-8 ----------------
NUM = r"(\d+(?:\.\d+)?(?:/\d+)?)"


def parse_dims(t):
    m = re.search(NUM + r"(?: \w+)? by " + NUM + r"(?: \w+)? by " + NUM, t)
    if m:
        raws = [m.group(i) for i in (1, 2, 3)]
        return [F(r) for r in raws], raws
    m = re.search(r"(\d+) in long, (\d+) in wide, and (\d+) in tall", t)
    if m:
        raws = [m.group(i) for i in (1, 2, 3)]
        return [F(r) for r in raws], raws
    m = re.search(r"cube with edges of (\d+) cm", t)
    if m:
        e = m.group(1)
        return [F(e)] * 3, [e] * 3
    return None, None


def h78(q):
    t = q["question"].replace("½", "1/2")
    U = unit_of(q)
    if t.startswith("What is the formula for the volume") or t.startswith("Which formula gives the volume"):
        ans = [v for v in q["choices"].values() if "width" in v and "+" not in v and "base" not in v][0]
        steps = ["Volume tells how many unit cubes fill the box.",
                 "A layer of length x width cubes is stacked as high as the box is tall.",
                 "So volume = length x width x height."]
        check = "Check: a box 4 by 3 by 2 has 12 cubes in a layer and 2 layers, so 24, which is 4 x 3 x 2."
        cand = []
        for v in q["choices"].values():
            if v == ans:
                continue
            if "(" in v:
                cand.append((v, "2 x (length + width) is the distance around a rectangle, the perimeter of the base."))
            elif "+" in v:
                cand.append((v, "Adding the three edges gives a total of edge lengths. Volume counts the cubes that fill the box, so the edges are multiplied."))
            elif "base" in v:
                cand.append((v, "1/2 x base x height is the area of a triangle, not the volume of a box."))
        return build(q, "text", ans, steps, check, cand)
    if t.startswith("Volume is measured in what kind of units"):
        steps = ["Volume counts unit cubes that fill a space.",
                 "So it is measured in cubic units, such as cubic cm.",
                 "The answer is cubic units."]
        check = "Check: a box 2 by 2 by 2 holds 8 small cubes, so the count is in cubes: cubic units."
        cand = [("square units", "Square units measure a flat surface (area). Volume fills space, so it uses cubes.")]
        return build(q, "text", "cubic units", steps, check, cand)
    if t.startswith("Does the volume formula"):
        steps = ["The formula volume = length x width x height multiplies the three edges.",
                 "Multiplying works the same way for fractions and decimals, such as 4 x 2 x 1/2 = 4.",
                 "So yes, it works for fractions and decimals too."]
        check = "Check: a box 4 by 2 by 1/2 holds 4 x 2 = 8 in a height of 1, and half of that is 4, which matches the formula."
        return build(q, "text", "Yes, it works for fractions and decimals too", steps, check, [])

    dims, raws = parse_dims(t)
    if dims is None:
        raise Mismatch("no dims")
    a, b, c = dims
    vol = a * b * c
    frac_q = any("/" in r for r in raws)

    def sh(x):
        return fmt_frac(x) if frac_q else fmt(x)

    def times(x, y):
        """Return the equation text and, for a fraction edge, one short helper sentence."""
        z = x * y
        eq = f"{sh(x)} x {sh(y)} = {sh(z)}"
        clause = ""
        if frac_q:
            for u, w in ((x, y), (y, x)):
                if u.denominator != 1 and w.denominator == 1:
                    if u == F(1, 2):
                        clause = f" That is half of {sh(w)}."
                    elif u.numerator == 1:
                        clause = f" That is {sh(w)} divided by {u.denominator}."
                    else:
                        clause = f" That is {sh(w)} x {u.numerator} = {fmt(w * u.numerator)}, then divide by {u.denominator}."
                    break
        return eq, clause, z

    e1, c1, p1 = times(a, b)
    e2, c2, p2 = times(p1, c)
    dec = fmt(vol)
    last = f"So the volume is {sh(vol)}, which is {dec} {U}." if (frac_q and vol.denominator != 1) else f"So the volume is {dec} {U}."
    steps = ["Volume = length x width x height.",
             f"Multiply the first two edges: {e1}.{c1}",
             f"Multiply by the third edge: {e2}.{c2}",
             last]
    check = f"Check: multiply in a different order: {sh(c)} x {sh(b)} = {sh(c * b)}, then {sh(c * b)} x {sh(a)} = {sh(vol)}."
    S = a + b + c
    cand = [(S, f"{fmt(S)} comes from adding the three edges. Volume needs multiplying.")]
    for x, y, z in ((a, b, c), (a, c, b), (b, c, a)):
        if x * y != vol:
            cand.append((x * y, f"{fmt(x * y)} is {sh(x)} x {sh(y)} only. It leaves out the third edge, {sh(z)}."))
    non_whole = [d for d in dims if d.denominator != 1]
    if len(non_whole) == 1:
        nw = non_whole[0]
        up = F(math.ceil(nw))
        dn = F(math.floor(nw))
        rest = vol / nw
        cand.append((rest * up, f"{fmt(rest * up)} uses {fmt(up)} instead of {sh(nw)}. Use the exact edge."))
        if dn != 0:
            cand.append((rest * dn, f"{fmt(rest * dn)} uses {fmt(dn)} instead of {sh(nw)}. Use the exact edge."))
    halves = [d for d in dims if d == F(1, 2)]
    if halves:
        flip = F(1)
        for d in dims:
            flip *= 2 if d == F(1, 2) else d
        cand.append((flip, f"{fmt(flip)} multiplies by 2 where the edge is 1/2. A half is smaller than 1, so the volume gets smaller."))
    if len(non_whole) >= 2:
        w = F(1)
        for d in dims:
            if d.denominator == 1:
                w *= d
        cand.append((w, f"{fmt(w)} multiplies only the whole-number edges and leaves out the fractions."))
    if all(d.denominator == 1 for d in dims):
        sa = 2 * (a * b + a * c + b * c)
        cand.append((sa, f"{fmt(sa)} adds up the areas of the faces, which is surface area. Volume is {sh(a)} x {sh(b)} x {sh(c)}."))
    return build(q, "num", vol, steps, check, cand)
