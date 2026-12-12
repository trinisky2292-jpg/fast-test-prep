"""Lessons 5-8 and 5-9: converting customary and metric units."""
import re
from fractions import Fraction

from steps_t5_common import F, fmt, strip_end, c_num, build_mistakes

IRREG = {"feet": "foot", "inches": "inch"}
ABBR = {"mL": "milliliters", "L": "liter", "km": "kilometer", "m": "meter", "cm": "centimeter", "mm": "millimeter",
        "g": "gram", "kg": "kilogram"}


def base(w):
    w = w.lower()
    return IRREG.get(w, w[:-1] if w.endswith("s") and w not in ("gas",) else w)


def split_fact(t):
    """Question text before the bracketed conversion fact, and the fact itself."""
    i = t.rfind("(")
    return t[:i].strip(), t[i:]


def parse_single(t):
    qtext, fact = split_fact(t)
    m = re.match(r"\((\d[\d,.]*) (\w+) = (\d[\d,.]*) (\w+)\)", fact)
    ln, lu, rn, ru = m.groups()
    lu, ru = ABBR.get(lu, lu), ABBR.get(ru, ru)
    if F(ln) == 1:
        big, small, k = lu, ru, F(rn)
    else:
        small, big, k = lu, ru, F(ln)
        assert F(rn) == 1
    mt = re.search(r"How many (\w+)", qtext)
    if mt:
        target = mt.group(1)
    else:
        mt = re.search(r"to (\w+)\.", qtext)
        target = mt.group(1)
    N = F(re.search(r"\d[\d,]*(?:\.\d+)?", qtext).group(0))
    sm = re.search(re.escape(re.search(r"\d[\d,]*(?:\.\d+)?", qtext).group(0)) + r" (\w+)", qtext)
    return qtext, N, sm.group(1), target, big, small, k


def convert_generic(q, commas, metric):
    t = q["question"]
    ch = q["choices"]
    key = q["correctAnswer"]
    qtext, N, S, T, big, small, k = parse_single(t)
    tb = base(T)
    if tb == base(small):
        mult = True
    else:
        assert tb == base(big), (q["id"], T, big, small)
        mult = False
    ans = N * k if mult else N / k
    FM = lambda v: fmt(v, commas=commas)
    steps = [f"1 {base(big)} = {FM(k)} {small if k != 1 else base(small)}, so every {base(big)} holds {FM(k)} {small}."]
    if mult:
        steps.append(f"Going from {S} to {T}, the number gets bigger, so multiply by {FM(k)}.")
        steps.append(f"{FM(N)} x {FM(k)} = {FM(ans)}.")
        check = f"Check: {FM(ans)} / {FM(k)} = {FM(N)}, the number we started with."
    else:
        steps.append(f"Going from {S} to {T}, the number gets smaller, so divide by {FM(k)}.")
        steps.append(f"{FM(N)} / {FM(k)} = {FM(ans)}.")
        check = f"Check: {FM(ans)} x {FM(k)} = {FM(N)}, the number we started with."
    steps.append(f"So the answer is {strip_end(ch[key])}.")
    cands = []
    if metric:
        p = len(str(int(k))) - 1  # k = 10^p
        for e in range(-5, 6):
            if e == 0:
                continue
            v = N * (Fraction(10) ** e)
            right_e = p if mult else -p
            if e == right_e:
                continue
            f10 = FM(Fraction(10) ** abs(e))
            how = "multiplying" if e > 0 else "dividing"
            if (e > 0) == (right_e > 0):
                cands.append((v, f"{FM(v)} comes from {how} by {f10}, but 1 {base(big)} = {FM(k)} {small}, so the factor is {FM(k)}."))
            else:
                need = "multiply" if mult else "divide"
                if abs(e) == p:
                    cands.append((v, f"{FM(v)} comes from {how} by {FM(k)}, but going from {S} to {T} needs you to {need} by {FM(k)}."))
                else:
                    cands.append((v, f"{FM(v)} comes from {how} by {f10}, but going from {S} to {T} needs you to {need} by {FM(k)}."))
        cands.append((N, f"{FM(N)} is the number we started with. It still has to be converted to {T}."))
    else:
        wrong = N / k if mult else N * k
        need = "multiply" if mult else "divide"
        had = "dividing" if mult else "multiplying"
        why = "Going to a smaller unit makes the number bigger" if mult else "Going to a bigger unit makes the number smaller"
        cands.append((wrong, f"{FM(wrong)} comes from {had} by {FM(k)}. {why}, so {need} instead."))
        cands.append((N + k, f"{FM(N + k)} is {FM(N)} + {FM(k)}. Converting units needs multiplying or dividing, not adding."))
        if N > k:
            cands.append((N - k, f"{FM(N - k)} is {FM(N)} - {FM(k)}. Converting units needs multiplying or dividing, not subtracting."))
        cands.append((N, f"{FM(N)} is the number we started with. It still has to be converted to {T}."))
        cands.append((k, f"{FM(k)} is the number of {small} in 1 {base(big)}. It is the conversion fact, not the answer."))
    return steps, check, build_mistakes(q, c_num, ans, cands)


# =====================================================================
def l58(n, q):
    ch = q["choices"]
    key = q["correctAnswer"]
    t = q["question"]
    if n == 8 or n == 28:
        N = int(re.search(r"is (\d+) yards", t).group(1))
        ft = N * 3
        inch = ft * 12
        steps = [f"1 yard = 3 feet, so {N} yards is {N} x 3 = {ft} feet.",
                 f"1 foot = 12 inches, so {ft} feet is {ft} x 12 = {inch} inches.",
                 f"So the answer is {strip_end(ch[key])}."]
        check = f"Check: {inch} / 12 = {ft} feet and {ft} / 3 = {N} yards."
        cands = []
        if n == 8:
            cands.append((Fraction(36), "36 is 3 x 12, the inches in only 1 yard. The board is 2 yards long."))
        else:
            cands.append((Fraction(N * 12), f"{N * 12} is {N} x 12. That treats the {N} yards as {N} feet. Change yards to feet first."))
        return steps, check, build_mistakes(q, c_num, Fraction(inch), cands)
    if n == 29:
        steps = ["1 gallon = 4 quarts, so 2 gallons is 2 x 4 = 8 quarts.",
                 "1 quart = 2 pints, so 8 quarts is 8 x 2 = 16 pints.",
                 "1 pint = 2 cups, so 16 pints is 16 x 2 = 32 cups.",
                 f"So the answer is {strip_end(ch[key])}."]
        check = "Check: go back with division. 32 / 2 = 16 pints, 16 / 2 = 8 quarts, and 8 / 4 = 2 gallons."
        cands = [(Fraction(8), "8 is the number of quarts. There are two more steps, quarts to pints and pints to cups."),
                 (Fraction(16), "16 is the number of pints. There is one more step, pints to cups.")]
        return steps, check, build_mistakes(q, c_num, Fraction(32), cands)
    if n == 30:
        steps = ["Feet are a bigger unit than inches, so the same length is a bigger number in inches.",
                 "A bigger number comes from multiplying.",
                 "For example 2 feet is 2 x 12 = 24 inches.",
                 "So you multiply."]
        check = "Check: 1 foot is 12 inches, and 1 x 12 = 12 is bigger than 1."
        mist = {"A": "Dividing makes the number smaller. Feet to inches makes the number bigger, so multiply.",
                "C": "Adding does not change the unit. Use the conversion fact to multiply by the number of inches in 1 foot.",
                "D": "Subtracting does not change the unit. Use the conversion fact to multiply by the number of inches in 1 foot."}
        assert ch[key] == "Multiply"
        return steps, check, mist
    if n == 31:
        steps = ["Pounds are a bigger unit than ounces, so the same weight is a smaller number in pounds.",
                 "A smaller number comes from dividing.",
                 "For example 32 ounces is 32 / 16 = 2 pounds.",
                 "So you divide."]
        check = "Check: 16 ounces is 1 pound, and 16 / 16 = 1 is smaller than 16."
        mist = {"A": "Multiplying makes the number bigger. Ounces to pounds makes the number smaller, so divide.",
                "B": "Adding does not change the unit. Use the conversion fact to divide by the number of ounces in 1 pound.",
                "C": "Subtracting does not change the unit. Use the conversion fact to divide by the number of ounces in 1 pound."}
        assert ch[key] == "Divide"
        return steps, check, mist
    return convert_generic(q, commas=False, metric=False)


# =====================================================================
def l59(n, q):
    ch = q["choices"]
    key = q["correctAnswer"]
    t = q["question"]
    if n in (10, 28, 29):
        N = F(re.search(r"\d[\d,]*", t.split("(")[0]).group(0))
        fm1, fm2 = (1000, 100) if n in (10, 28) else (100, 10)
        mid = N * fm1
        ans = mid * fm2
        if n in (10, 28):
            steps = [f"1 km = 1,000 m, so {fmt(N)} km is {fmt(N)} x 1,000 = {fmt(mid, True)} m.",
                     f"1 m = 100 cm, so {fmt(mid, True)} m is {fmt(mid, True)} x 100 = {fmt(ans, True)} cm.",
                     f"So the answer is {strip_end(ch[key])}."]
            first, second = "kilometers to meters", "meters to centimeters"
            cands = [(mid, f"{fmt(mid, True)} is the number of meters. There is one more step, meters to centimeters."),
                     (mid * 1000, f"{fmt(mid * 1000, True)} multiplies by 1,000 twice. The second step is meters to centimeters, which is 100.")]
        else:
            steps = [f"1 m = 100 cm, so {fmt(N)} m is {fmt(N)} x 100 = {fmt(mid, True)} cm.",
                     f"1 cm = 10 mm, so {fmt(mid, True)} cm is {fmt(mid, True)} x 10 = {fmt(ans, True)} mm.",
                     f"So the answer is {strip_end(ch[key])}."]
            cands = [(mid, f"{fmt(mid, True)} is the number of centimeters. There is one more step, centimeters to millimeters."),
                     (mid * 100, f"{fmt(mid * 100, True)} multiplies by 100 twice. The second step is centimeters to millimeters, which is 10."),
                     (N * 10, f"{fmt(N * 10, True)} is {fmt(N)} x 10. That skips the first step, meters to centimeters.")]
        check = f"Check: divide back. {fmt(ans, True)} / {fmt(fm2, True)} = {fmt(mid, True)} and {fmt(mid, True)} / {fmt(fm1, True)} = {fmt(N)}."
        return steps, check, build_mistakes(q, c_num, ans, cands)
    if n == 30:
        steps = ["Metric units are built on tens.",
                 "1 centimeter = 10 millimeters, 1 meter = 100 centimeters and 1 kilometer = 1,000 meters.",
                 "10, 100 and 1,000 are all powers of 10.",
                 "So the number is 10."]
        check = "Check: 10 x 10 = 100 and 100 x 10 = 1,000, so each step up is another 10."
        mist = {"D": "12 is the number of inches in a foot. That is a customary unit, not a metric one."}
        assert ch[key] == "10"
        return steps, check, mist
    if n == 31:
        steps = ["Meters are smaller than kilometers, so the same length is a bigger number in meters.",
                 "A bigger number comes from multiplying.",
                 "1 kilometer = 1,000 meters, so multiply by 1,000: 5 x 1,000 = 5,000.",
                 "So you multiply by 1,000."]
        check = "Check: 5,000 / 1,000 = 5, the kilometers we started with."
        mist = {"A": "Dividing by 1,000 gives 5 / 1,000 = 0.005. Meters are smaller than kilometers, so the number should get bigger.",
                "B": "Adding 1,000 gives 5 + 1,000 = 1,005. Converting units multiplies or divides, it does not add.",
                "C": "5 x 100 = 500 uses 100, the number of centimeters in a meter. There are 1,000 meters in a kilometer."}
        assert ch[key] == "Multiply by 1,000"
        return steps, check, mist
    return convert_generic(q, commas=True, metric=True)
