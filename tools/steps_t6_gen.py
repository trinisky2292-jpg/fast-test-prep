"""Generators for Topic 6 worked answers. Each g6X(q) returns (steps, check, cands, anskey).
cands = list of (choice-key, sentence). anskey is recomputed here and compared with the keyed letter."""
import re
from fractions import Fraction as F
from math import gcd

from steps_t6_common import (D, F as _F, N, P, Fr, T, decs, fs, parse, pct, raw_item,
                             split_items, val_item)


def mon(x):
    x = F(x)
    return "$" + (fs(x) if x.denominator == 1 else f"{float(x):,.2f}")


def nums_of(t):
    return [int(x) for x in re.findall(r"\d+", t.replace(",", ""))]


# ---------------------------------------------------------------- lesson 6-1
def g61(q):
    t = q["question"]
    ch = q["choices"]
    C = []
    m = re.match(r"What does (\d+)% mean\?", t)
    if t.startswith("What does the word 'percent' mean"):
        steps = ["The word percent comes from 'per cent', which means for each 100.",
                 "So a percent tells how many parts there are out of 100 equal parts.",
                 "So percent means per 100."]
        check = "Check with 50%: it means 50 out of 100, which is half. That fits per 100."
        C = [(T("per 10"), "Per 10 is tenths. Percent is based on 100, not 10."),
             (T("per 1000"), "Per 1,000 is thousandths. Percent is based on 100, not 1,000.")]
        return steps, check, C, T("per 100")
    if m:
        n = int(m.group(1))
        steps = ["Percent means out of 100.", f"So {n}% means {n} out of 100.",
                 f"The answer is {n} out of 100."]
        check = f"Check: {n}% written as a fraction is {n}/100, and that reads {n} out of 100."
        C = [(T(f"{n} out of 10"), f"{n} out of 10 uses 10 as the whole. Percent always uses 100 as the whole."),
             (T(f"{n} out of 1000"), f"{n} out of 1,000 uses 1,000 as the whole. Percent always uses 100 as the whole."),
             (T(f"{n*10} out of 100"), f"{n*10} out of 100 is {n*10}%, not {n}%.")]
        if n % 10 == 0:
            C.append((T(f"{n//10} out of 100"), f"{n//10} out of 100 is {n//10}%. The zero in {n} was dropped."))
        return steps, check, C, T(f"{n} out of 100")
    m = re.match(r"Which fraction (?:is the same as|equals) (\d+)%", t)
    if m:
        n = int(m.group(1))
        steps = ["Percent means out of 100.", f"So {n}% means {n} out of 100.",
                 f"As a fraction that is {n} over 100: {n}% = {n}/100.",
                 f"So the fraction is {n}/100."]
        check = f"Check: {n}/100 means {n} out of 100, which is {n}%."
        C = [(Fr(n, 10), f"{n}/10 puts {n} over 10. Percent is out of 100, so the bottom number is 100."),
             (Fr(n, 1000), f"{n}/1000 puts {n} over 1,000. Percent is out of 100, so the bottom number is 100."),
             (Fr(100, n), f"100/{n} is upside down. The percent number goes on top and 100 goes on the bottom.")]
        if n % 10 == 0:
            C.append((Fr(n // 10, 100), f"{n//10}/100 drops the zero from the top. That is {n//10}%, not {n}%."))
        C.append((Fr(n * 10, 100), f"{n*10}/100 is {n*10}%, not {n}%."))
        return steps, check, C, Fr(n, 100)
    m = re.match(r"Write (\d+)/100 as a percent", t)
    if m:
        n = int(m.group(1))
        steps = ["Percent means out of 100.", f"{n}/100 already has 100 on the bottom, so it is {n} out of 100.",
                 f"{n} out of 100 is {n}%.", f"So {n}/100 = {n}%."]
        check = f"Check: {n}% means {n} out of 100, which is {n}/100."
        C = [(P(F(n, 10)), f"{fs(F(n,10))}% comes from dividing {n} by 10. The number on top already is the percent."),
             (P(n * 10), f"{n*10}% comes from multiplying {n} by 10. The number on top already is the percent."),
             (P(F(n, 100)), f"{fs(F(n,100))}% turns {n}/100 into the decimal {fs(F(n,100))} and adds a percent sign. The decimal {fs(F(n,100))} is really {n}%.")]
        return steps, check, C, P(n)
    if re.match(r"Which of these represents (the whole, )?100%", t):
        steps = ["100% means 100 out of 100.", "That is every part, the whole thing.",
                 "Look for the choice with the same number on top and on the bottom.",
                 "So the answer is 100 out of 100."]
        check = "Check: 100 out of 100 means nothing is left over, so it is the whole."
        for L, c in ch.items():
            mm = re.fullmatch(r"(\d+) out of 100", c)
            if mm and mm.group(1) != "100":
                k = int(mm.group(1))
                C.append((T(c), f"{k} out of 100 is {k}%. That is only part of the whole, not all of it."))
        return steps, check, C, T("100 out of 100")
    if t.startswith("Which statement is TRUE about 25%"):
        steps = ["Percent means out of 100.", "So 25% means 25 out of 100.", "The true statement is: it means 25 out of 100."]
        check = "Check: 25 out of 100 is 25/100, which is a quarter of the whole. That is less than the whole."
        C = [(T("It means 25 out of 10"), "25 out of 10 uses 10 as the whole. Percent always uses 100."),
             (T("It is more than the whole"), "The whole is 100%. 25% is less than 100%, so it is only part of the whole."),
             (T("It means 100 out of 25"), "100 out of 25 turns the numbers around. 25% means 25 out of 100.")]
        return steps, check, C, T("It means 25 out of 100")
    # part of a total (including 100-square grids)
    ns = nums_of(t)
    if "fully shaded" in t:
        T_, X = ns[0], ns[0]
    else:
        T_, X = ns[0], ns[1]
    comp = bool(re.search(r"NOT|empty|girls|blank|miss|earn", t))
    part = (T_ - X) if comp else X
    ans = F(part * 100, T_)
    ak = P(ans)
    if "fully shaded" in t:
        steps = ["The grid has 100 squares, so each square is 1%.", "All 100 squares are shaded: 100 out of 100.",
                 "100 out of 100 is 100%.", "So 100% is shaded."]
        check = "Check: 100% means the whole grid, and the whole grid is shaded."
        for k in (10, 1, 99):
            C.append((P(k), f"{k}% would mean only {k} out of 100 squares are shaded. Here all 100 are shaded."))
        return steps, check, C, ak
    if part == T_:
        steps = [f"All {T_} are counted, so the part is the same as the whole.", f"{T_} out of {T_} is 1 whole.",
                 "1 whole is 100%.", "So the answer is 100%."]
        check = f"Check: {T_} out of {T_} leaves nothing out, so it must be 100%."
        C = [(P(X), f"{X}% uses the number {X} as the percent. Here {X} out of {T_} is the whole, which is 100%.")]
        return steps, check, C, ak
    if T_ == 100:
        if not comp:
            steps = ["Percent means out of 100, and the whole here is 100.",
                     f"{X} out of 100 is {X}%.", f"So the answer is {X}%."]
            check = f"Check: {X}% means {X} out of 100, which matches the {X} we started with."
            C = [(P(F(X, 10)), f"{fs(F(X,10))}% comes from dividing {X} by 10. Out of 100, the number stays the same."),
                 (P(X * 10), f"{X*10}% comes from multiplying {X} by 10. Out of 100, the number stays the same."),
                 (P(100 - X), f"{100-X}% is the part that is left over (100 - {X}), not the part the question asks about.")]
        else:
            Y = 100 - X
            steps = ["Percent means out of 100, and the whole here is 100.",
                     f"The question asks about the other part, so subtract from the whole: 100 - {X} = {Y}.",
                     f"{Y} out of 100 is {Y}%.", f"So the answer is {Y}%."]
            check = f"Check: {X}% + {Y}% = 100%, so the two parts make the whole."
            C = [(P(X), f"{X}% is the part that was given in the problem. The question asks about the other part.")]
        return steps, check, C, ak
    # total is not 100
    cap = ""
    if comp:
        steps = [f"Percent means out of 100, but the whole here is {T_}, not 100.",
                 f"The question asks about the other part: {T_} - {X} = {part}."]
    else:
        steps = [f"Percent means out of 100, but the whole here is {T_}, not 100.",
                 f"The part is {X} out of {T_}."]
    k = F(100, T_)
    if k.denominator == 1:
        steps.append(f"{T_} x {k.numerator} = 100, so multiply the top and bottom by {k.numerator}: {part} x {k.numerator} = {part*k.numerator}.")
        steps.append(f"{part}/{T_} = {part*k.numerator}/100.")
    else:
        mdiv = k.denominator
        steps.append(f"{T_} / {mdiv} = 100, so divide the top and bottom by {mdiv}: {part} / {mdiv} = {fs(F(part, mdiv))}.")
        steps.append(f"{part}/{T_} = {fs(F(part, mdiv))}/100.")
    steps.append(f"So the answer is {pct(ans)}.")
    check = f"Check: {fs(ans)} x {T_} = {fs(ans*T_)}, and {fs(ans*T_)} / 100 = {part}, so {pct(ans)} of {T_} is {part}."
    other = T_ - X
    if comp:
        C = [(P(F(X * 100, T_)), f"{fs(F(X*100,T_))}% is the percent for the {X} that was given. The question asks about the other part.")]
    else:
        C = [(P(F(other * 100, T_)), f"{fs(F(other*100,T_))}% is the percent for the {other} left over, not for the {X} the question asks about.")]
    C.append((P(X), f"{X}% uses the number {X} as the percent. The whole is {T_}, so it has to be changed to out of 100 first."))
    C.append((P(T_), f"{T_}% uses the whole amount {T_} as the percent. A percent compares the part to the whole."))
    return steps, check, C, ak


# ---------------------------------------------------------------- lesson 6-2
def dec_places(raw):
    return len(raw.split(".")[1]) if "." in raw else 0


def g62(q):
    t = q["question"]
    ch = q["choices"]
    C = []
    # ordering / comparison
    m = re.search(r"shows (.+?) (?:in order )?from (LEAST|GREATEST) to (?:GREATEST|LEAST)", t)
    if m:
        items = split_items(m.group(1))
        rev = m.group(2) == "GREATEST"
        return order_q(items, rev)
    m = re.match(r"Which is (GREATEST|LEAST): (.+)\?", t)
    if m:
        items = split_items(m.group(2))
        big = m.group(1) == "GREATEST"
        return extreme_q(items, big, ch)
    if t.startswith("Which two are EQUAL"):
        steps = ["Write each one as a decimal: 1/2 = 0.5, 0.5 = 0.5, 5% = 0.05.",
                 "1/2 and 0.5 are both 0.5. The 5% is 0.05, which is different.", "So 1/2 and 0.5 are equal."]
        steps[0] = "Write each one as a decimal: 1 / 2 = 0.5, 0.5 stays 0.5, and 5 / 100 = 0.05."
        check = "Check: 0.5 x 100 = 50, so 1/2 = 0.5 = 50%. That is not 5%."
        C = [(T("1/2 and 5%"), "5% is 0.05, but 1/2 is 0.5. They are not equal. 1/2 is 50%."),
             (T("0.5 and 5%"), "5% is 0.05, but 0.5 is 50%. The % sign makes the number 100 times smaller."),
             (T("none are equal"), "1/2 and 0.5 are both 0.5, so two of them are equal.")]
        return steps, check, C, T("1/2 and 0.5")
    if t.startswith("Which is equal to 1/10"):
        steps = ["Change 1/10 to a decimal: 1 / 10 = 0.1.", "Change 0.1 to a percent: 0.1 x 100 = 10, so 0.1 = 10%.",
                 "So 1/10 equals 10% and 0.1."]
        check = "Check: 10% means 10 out of 100, and 10/100 = 1/10."
        C = [(T("1% and 0.1"), "1% is 1/100 = 0.01, not 0.1. 0.1 is 10%."),
             (T("10% and 0.01"), "0.01 is 1/100, which is 1%. 10% is 0.1."),
             (T("100% and 1.0"), "100% and 1.0 both mean the whole, 1. That is much more than 1/10.")]
        return steps, check, C, T("10% and 0.1")
    m = re.match(r"Write (\d+)% as a fraction in simplest form", t)
    if m:
        n = int(m.group(1))
        g = gcd(n, 100)
        a, b = n // g, 100 // g
        steps = [f"Percent means out of 100, so {n}% = {n}/100.",
                 f"The biggest number that divides {n} and 100 is {g}.",
                 f"{n} / {g} = {a} and 100 / {g} = {b}.", f"So {n}% = {a}/{b}."]
        check = f"Check: {a} x {g} = {n} and {b} x {g} = 100, so {a}/{b} = {n}/100."
        C = [(Fr(n, 10), f"{n}/10 puts {n} over 10. Percent is out of 100, so it starts as {n}/100."),
             (Fr(n, 1000), f"{n}/1000 puts {n} over 1,000. Percent is out of 100, so it starts as {n}/100."),
             (Fr(1, n), f"1/{n} turns it around. The percent number goes on top: {n}/100.")]
        if n % 10 == 0:
            C.append((Fr(n // 10, 100), f"{n//10}/100 divides only the top by 10. The top and the bottom must be divided by the same number."))
        add_equal_value(ch, q, F(a, b), Fr(a, b), C)
        return steps, check, C, Fr(a, b)
    m = re.match(r"Write ([\d.]+) as a fraction in simplest form", t)
    if m:
        raw = m.group(1)
        pl = dec_places(raw)
        den = 10 ** pl
        dig = int(raw.replace(".", ""))
        g = gcd(dig, den)
        a, b = dig // g, den // g
        word = "place" if pl == 1 else "places"
        steps = [f"{raw} has {pl} decimal {word}, so write the digits over {den}: {raw} = {dig}/{den}.",
                 f"The biggest number that divides {dig} and {den} is {g}.",
                 f"{dig} / {g} = {a} and {den} / {g} = {b}.", f"So {raw} = {a}/{b}."]
        check = f"Check: {a} / {b} = {raw}, because {a} x {g} = {dig} and {b} x {g} = {den}."
        check = f"Check: {a} x {g} = {dig} and {b} x {g} = {den}, so {a}/{b} = {dig}/{den} = {raw}."
        C = [(Fr(dig, den * 10), f"{dig}/{den*10} uses {den*10} on the bottom, but {raw} has only {pl} decimal {word}, so the bottom is {den}."),
             (Fr(1, dig), f"1/{dig} turns it around. The digits {dig} go on top, not the bottom.")]
        if den // 10 >= 1:
            C.append((Fr(dig, den // 10), f"{dig}/{den//10} uses {den//10} on the bottom, but {raw} has {pl} decimal {word}, so the bottom is {den}."))
        add_equal_value(ch, q, F(a, b), Fr(a, b), C)
        return steps, check, C, Fr(a, b)
    m = re.match(r"Write 1/2 as a decimal", t)
    if m:
        steps = ["A fraction bar means divide, so 1/2 means 1 / 2.", "1 / 2 = 0.5.", "So 1/2 = 0.5."]
        check = "Check: 0.5 x 2 = 1, so 0.5 is half of 1."
        C = [(N(F(12, 100)), "0.12 puts the digits 1 and 2 side by side. The fraction means 1 divided by 2."),
             (N(F(2, 10)), "0.2 uses only the bottom number 2. Divide 1 by 2 instead."),
             (N(F(25, 100)), "0.25 is the decimal for 1/4, not 1/2.")]
        return steps, check, C, N(F(1, 2))
    m = re.match(r"Write (\d+)% as a decimal", t)
    if m:
        n = int(m.group(1))
        ans = F(n, 100)
        steps = ["Percent means out of 100, so divide by 100.",
                 "Dividing by 100 moves the decimal point two places to the left.",
                 f"{n} / 100 = {fs(ans)}.", f"So {n}% = {fs(ans)}."]
        check = f"Check: {fs(ans)} x 100 = {n}, so {fs(ans)} is {n}%."
        C = [(N(F(n, 10)), f"{decs(F(n,10))} divides by 10 and moves the point only one place. It must move two places."),
             (N(F(n, 1000)), f"{fs(F(n,1000))} moves the point three places. It must move only two places."),
             (N(n), f"{n}.0 leaves the number as it is. The percent sign means divide by 100.")]
        return steps, check, C, N(ans)
    m = re.search(r"Write ([\d.]+) as a percent|got ([\d.]+) of the questions right", t)
    if m and not re.search(r"\d/\d", t):
        raw = m.group(1) or m.group(2)
        v = F(D(raw))
        steps = ["Percent means out of 100, so multiply by 100.",
                 "Multiplying by 100 moves the decimal point two places to the right.",
                 f"{raw} x 100 = {fs(v*100)}.", f"So {raw} = {fs(v*100)}%."]
        check = f"Check: {fs(v*100)} / 100 = {fs(v)}, which is the decimal we started with."
        C = shift_cands(v, 100, "right")
        return steps, check, C, P(v * 100)
    m = re.search(r"(\d+)/(\d+)", t)
    if m:
        a, d = int(m.group(1)), int(m.group(2))
        k = F(100, d)
        assert k.denominator == 1
        k = k.numerator
        v = F(a, d)
        steps = ["Percent means out of 100, so make the bottom number 100.",
                 f"{d} x {k} = 100, so multiply the top and the bottom by {k}.",
                 f"{a} x {k} = {a*k}, so {a}/{d} = {a*k}/100.", f"{a*k} out of 100 is {a*k}%. So {a}/{d} = {a*k}%."]
        steps[3] = f"{a*k} out of 100 is {a*k}%, so the answer is {a*k}%."
        check = f"Check: {a} / {d} = {fs(v)}, and {fs(v)} x 100 = {fs(v*100)}, so it is {a*k}%."
        C = [(P(int(f"{a}{d}")), f"{a}{d}% just writes the top and bottom numbers side by side. The bottom number {d} has to become 100."),
             (P(int(f"{d}{a}")), f"{d}{a}% writes the bottom number first and then the top. Neither number is the percent by itself."),
             (P(d), f"{d}% uses the bottom number {d} as the percent. The fraction is {a} out of {d}, not {d} out of 100."),
             (P(a), f"{a}% uses only the top number {a}. The bottom number {d} matters too."),
             (P(k), f"{k}% is 100 / {d} = {k}. That finds how many times {d} fits in 100 but forgets to multiply by the top number {a}."),
             (P(v), f"{fs(v)}% turns the fraction into the decimal {fs(v)} and just adds a percent sign. The decimal {fs(v)} is {a*k}%."),
             (P(v * 10), f"{fs(v*10)}% moves the decimal point only one place. It must move two places.")]
        return steps, check, C, P(a * k)
    raise ValueError("62 unhandled: " + t)


def add_equal_value(ch, q, val, anskey, C):
    for L, c in ch.items():
        k = parse(c)
        if k[0] == "f" and k != anskey and F(k[1], k[2]) == val:
            a, b = anskey[1], anskey[2]
            C.append((k, f"{k[1]}/{k[2]} has the right value, but it can be divided again. In simplest form it is {a}/{b}."))


def shift_cands(v, mult, direction):
    """v is the starting decimal/percent number. direction 'right' multiplies by 100 (decimal -> percent)."""
    C = []
    if direction == "right":
        k_true = 2
        mk = lambda k: P(v * F(10) ** k)
        sent = lambda k, val: shift_sentence(k, "right", pct(val))
        for k in (0, 1, 3, 4, -1):
            val = v * F(10) ** k
            C.append((P(val), shift_sentence(k, "right", pct(val))))
    return C


def shift_sentence(k, direction, shown):
    if direction == "right":
        if k == 0:
            return f"{shown} does not move the decimal point at all. It only adds a percent sign."
        if k == 1:
            return f"{shown} moves the decimal point one place. It must move two places to the right."
        if k == 3:
            return f"{shown} moves the decimal point three places. That is one place too many."
        if k == 4:
            return f"{shown} moves the decimal point four places. That is two places too many."
        if k == -1:
            return f"{shown} moves the decimal point to the left. For a percent it must move two places to the right."
    else:
        if k == 0:
            return f"{shown} does not move the decimal point at all. Dividing by 100 moves it two places left."
        if k == 1:
            return f"{shown} moves the decimal point only one place to the left. It must move two places."
        if k == 3:
            return f"{shown} moves the decimal point three places. That is one place too many."
        if k == 4:
            return f"{shown} moves the decimal point four places. That is two places too many."
        if k == -1:
            return f"{shown} moves the decimal point to the right. Dividing by 100 moves it to the left."
    raise ValueError(k)


def conv_line(vals):
    """List only the items that really change; plain decimals are named separately."""
    conv = [f"{it} = {fs(v)}" for it, v in vals if parse(it)[0] != "n"]
    plain = [it for it, v in vals if parse(it)[0] == "n"]
    line = "; ".join(conv)
    if plain:
        line += ("; " if line else "") + (f"{plain[0]} is already a decimal" if len(plain) == 1
                                           else f"{' and '.join(plain)} are already decimals")
    return line + "."


def dshow(it, v):
    return it if parse(it)[0] == "n" else fs(v)


def order_q(items, rev):
    vals = [(it, val_item(it)) for it in items]
    srt = sorted(vals, key=lambda x: x[1], reverse=rev)
    steps = ["Write each number as a decimal so they can be compared.",
             conv_line(vals),
             f"Put them in order from {'greatest to least' if rev else 'least to greatest'}: {', '.join(dshow(it, v) for it, v in srt)}.",
             f"So the order is {', '.join(it for it, _ in srt)}."]
    check = ("Check: each decimal in your list should be bigger than the one before it."
             if not rev else "Check: each decimal in your list should be smaller than the one before it.")
    return steps, check, ("ORDER", items, rev), parse(", ".join(it for it, _ in srt))


def order_cands(q, items, rev):
    C = []
    srt = sorted(items, key=lambda it: val_item(it), reverse=rev)
    ans = ", ".join(srt)
    given = ", ".join(items)
    if parse(given) != parse(ans):
        C.append((parse(given), "This lists them in the order they were written in the question without comparing them."))
    opp = sorted(items, key=lambda it: val_item(it), reverse=not rev)
    ot = ", ".join(opp)
    word = "least to greatest" if rev else "greatest to least"
    C.append((parse(ot), f"This list is in order from {word}. The question asks for the opposite order."))
    rawsort = sorted(items, key=lambda it: raw_item(it), reverse=rev)
    rt = ", ".join(rawsort)
    if parse(rt) != parse(ans):
        C.append((parse(rt), "This treats each percent as a plain number (for example 5% as 5), so the percents look too big. Change every percent to a decimal first."))
    return C


def extreme_q(items, big, ch):
    vals = [(it, val_item(it)) for it in items]
    best = max(vals, key=lambda x: x[1]) if big else min(vals, key=lambda x: x[1])
    steps = ["Write each number as a decimal so they can be compared.", conv_line(vals),
             f"The {'greatest' if big else 'least'} decimal is {dshow(*best)}.", f"So the answer is {best[0]}."]
    others = ", ".join(fs(v) for it, v in vals if it != best[0])
    check = f"Check: the other decimals ({others}) are {'smaller' if big else 'bigger'} than {fs(best[1])}."
    C = []
    for it, v in vals:
        if it != best[0]:
            C.append((parse(it), f"{it} is {fs(v)}. That is {'less' if big else 'more'} than {fs(best[1])}, so it is not the {'greatest' if big else 'least'}."))
    C.append((T("they are equal"), f"The decimals are {', '.join(fs(v) for _, v in vals)}. They are not equal."))
    return steps, check, C, parse(best[0])


# ---------------------------------------------------------------- lesson 6-3
def g63(q):
    t = q["question"]
    ch = q["choices"]
    C = []
    if t.startswith("Which percent means MORE than one whole"):
        ans = [c for c in ch.values() if parse(c)[1] > 100][0]
        steps = ["One whole is 100%.", "More than one whole means a percent bigger than 100%.",
                 f"{ans} is bigger than 100%.", f"So the answer is {ans}."]
        check = f"Check: {ans} as a decimal is {fs(parse(ans)[1]/100)}, which is more than 1."
        for c in ch.values():
            k = parse(c)
            if k[1] < 100:
                C.append((k, f"{c} is less than 100%, so it is only part of a whole."))
            elif k[1] == 100:
                C.append((k, "100% is exactly one whole, not more than one whole."))
        return steps, check, C, parse(ans)
    if t.startswith("Which percent is LESS than 1%"):
        steps = ["1% means 1 out of 100.", "A percent less than 1% has a number in front that is less than 1.",
                 "0.5 is less than 1, while 5, 10 and 50 are all more than 1.", "So the answer is 0.5%."]
        check = "Check: 0.5 / 100 = 0.005, and 1 / 100 = 0.01. Since 0.005 is less than 0.01, 0.5% is less than 1%."
        for c in ch.values():
            if parse(c) != P(F(1, 2)):
                C.append((parse(c), f"{c} is more than 1%, because {c[:-1]} is more than 1."))
        return steps, check, C, P(F(1, 2))
    m = re.match(r"Which is the (SMALLEST|LARGEST) amount", t)
    if m:
        big = m.group(1) == "LARGEST"
        vals = [(c, parse(c)[1]) for c in ch.values()]
        best = max(vals, key=lambda x: x[1]) if big else min(vals, key=lambda x: x[1])
        steps = ["All of the choices are percents, so compare the numbers in front of the % signs.",
                 f"The numbers are {', '.join(fs(v) for _, v in vals)}.",
                 f"{fs(best[1])} is the {'largest' if big else 'smallest'} of them.", f"So the answer is {best[0]}."]
        check = f"Check: put the numbers in order and look at the {'last' if big else 'first'} one: {', '.join(fs(v) for _, v in sorted(vals, key=lambda x: x[1]))}."
        for c, v in vals:
            if c != best[0]:
                C.append((parse(c), f"{c} is {'smaller' if big else 'larger'} than {best[0]}."))
        return steps, check, C, parse(best[0])
    m = re.search(r"(?:equals?|equal to) the whole number (\d+)", t)
    if m:
        n = int(m.group(1))
        w = "whole" if n == 1 else "wholes"
        nd = "needs" if n == 1 else "need"
        steps = ["One whole is 100%.", f"For {n} {w}, multiply: {n} x 100 = {n*100}.", f"So {n} = {n*100}%."]
        check = f"Check: {n*100} / 100 = {n}, so {n*100}% is {n}."
        C = [(P(n), f"{n}% means {n} out of 100, which is a small part of one whole, not {n} {w}."),
             (P(n * 10), f"{n*10}% is only {fs(F(n*10,100))} of a whole. {n} {w} {nd} {n*100}%."),
             (P(n * 1000), f"{n*1000}% is {n*10} wholes. {n} {w} {nd} only {n*100}%.")]
        return steps, check, C, P(n * 100)
    if "times the original" in t:
        steps = ["100% means 1 times the original.", "400 / 100 = 4.", "So 400% is 4 times the original."]
        check = "Check: 4 x 100 = 400, so 4 times the original is 400%."
        C = [(N(40), "40 times would be 4000%. Divide 400 by 100 to get the number of times."),
             (N(F(4, 10)), "0.4 times would be 40%. 400% is more than the original, not less."),
             (T("4 hundred"), "4 hundred times means 400 times. 400% means 400 out of 100, which is 4 times."),
             (N(400), "400 times would be 40,000%. The percent already means out of 100, so divide 400 by 100.")]
        return steps, check, C, N(4)
    m = re.match(r"Order from (LEAST|GREATEST) to (?:GREATEST|LEAST): (.+)\.", t)
    if m:
        items = split_items(m.group(2))
        rev = m.group(1) == "GREATEST"
        return order_q(items, rev)
    if t.startswith("Which is GREATER, 0.3% or 0.03"):
        steps = ["Write both as decimals.", "0.3% = 0.3 / 100 = 0.003.", "0.03 stays 0.03.",
                 "0.03 is 0.030 and 0.003 is smaller, so 0.03 is greater."]
        check = "Check: 0.03 x 100 = 3, so 0.03 = 3%. And 3% is more than 0.3%."
        C = [(T("0.3% is greater"), "0.3% is only 0.003 as a decimal. It is not 0.3."),
             (T("they are equal"), "0.3% is 0.003 and 0.03 is 0.030. These are different amounts.")]
        return steps, check, C, T("0.03 is greater")
    m = re.search(r"Write ([\d.]+) as a percent", t)
    if m:
        raw = m.group(1)
        v = F(D(raw))
        steps = ["Percent means out of 100, so multiply by 100.",
                 f"{raw} x 100 = {fs(v*100)}.",
                 "Multiplying by 100 moves the decimal point two places to the right.", f"So {raw} = {fs(v*100)}%."]
        check = f"Check: {fs(v*100)} / 100 = {fs(v)}, which is the decimal we started with."
        return steps, check, shift_cands(v, 100, "right"), P(v * 100)
    # percent -> decimal (including word problems)
    if "decimal" in t:
        m = re.search(r"([\d.]+)%", t)
        raw = m.group(1)
        v = F(D(raw))
        ans = v / 100
        steps = ["Percent means out of 100, so divide by 100.",
                 f"{raw} / 100 = {fs(ans)}.",
                 "Dividing by 100 moves the decimal point two places to the left.", f"So {raw}% = {decs(ans)}."]
        if ans < 1:
            steps[3] = f"So {raw}% = {fs(ans)}."
        check = f"Check: {fs(ans)} x 100 = {fs(v)}, so {fs(ans)} is {raw}%."
        C = []
        for k in (0, 1, 3, 4):
            val = v / F(10) ** k
            C.append((N(val), shift_sentence(k, "left", decs(val))))
        val = v * 10
        C.append((N(val), shift_sentence(-1, "left", decs(val))))
        return steps, check, C, N(ans)
    raise ValueError("63 unhandled: " + t)


# ---------------------------------------------------------------- lesson 6-4
def comps_for(p):
    if p == 1:
        return [1]
    if p == 2:
        return [1, 1]
    if p == 5:
        return [5]
    tens = p // 10
    out = [10] * tens
    if p % 10 == 5:
        out.append(5)
    return out


def mental_steps(p, n, money):
    n = F(n)
    t = n / 10
    r = n * p / 100
    cur = "$" if money else ""
    s = []
    if p == 10:
        s += ["10% means 1 out of 10, so divide by 10.", f"{fs(n)} / 10 = {fs(r)}."]
    elif p == 1:
        s += ["1% means 1 out of 100, so divide by 100.", f"{fs(n)} / 100 = {fs(r)}."]
    elif p == 2:
        u = n / 100
        s += [f"First find 1%: {fs(n)} / 100 = {fs(u)}.", f"2% is 2 x 1%, so 2 x {fs(u)} = {fs(r)}."]
    elif p == 5:
        s += [f"First find 10%: {fs(n)} / 10 = {fs(t)}.", f"5% is half of 10%: {fs(t)} / 2 = {fs(r)}."]
    elif p % 10 == 0:
        k = p // 10
        s += [f"First find 10%: {fs(n)} / 10 = {fs(t)}.", f"{p}% is {k} groups of 10%.", f"{k} x {fs(t)} = {fs(r)}."]
    else:
        tens = (p - 5) // 10
        base = tens * 10
        parts = " + ".join(["10%"] * tens + ["5%"])
        s += [f"Split {p}% into easy parts: {p}% = {parts}.", f"First find 10%: {fs(n)} / 10 = {fs(t)}."]
        if tens == 1:
            s.append("10% is the first part: 10% of the amount is " + fs(t) + ".")
            s.pop()
            half = t / 2
            s += [f"5% is half of 10%: {fs(t)} / 2 = {fs(half)}.", f"Add the parts: {fs(t)} + {fs(half)} = {fs(r)}."]
        else:
            half = t / 2
            s += [f"{base}% is {tens} groups of 10%: {tens} x {fs(t)} = {fs(tens*t)}.",
                  f"5% is half of 10%: {fs(t)} / 2 = {fs(half)}.",
                  f"Add the parts: {fs(tens*t)} + {fs(half)} = {fs(r)}."]
    return s, r


def pct_of_cands(p, n, r, given_t=None):
    n = F(n)
    t = n / 10
    comps = comps_for(p)
    C = []

    def add(val, sent):
        C.append((N(val), sent))

    add(n, f"{fs(n)} is the whole amount. The percent was never taken.")
    add(p, f"{p} is the percent number itself, not {p}% of {fs(n)}.")
    add(r * 10, f"{fs(r*10)} is 10 times too big. The decimal point went the wrong way.")
    add(r / 10, f"{fs(r/10)} is 10 times too small. The decimal point moved too far.")
    if p == 10:
        add(r + 10, f"{fs(r+10)} is {fs(r)} + 10. The 10 from 10% was added on instead of being used as a percent.")
    # partial sums
    if len(comps) > 1:
        for i in range(1, len(comps)):
            c = sum(comps[:i])
            sm = F(c) * n / 100
            add(sm, f"{fs(sm)} is only {c}% of {fs(n)}. {p}% needs all the parts added: {' + '.join(str(x) + '%' for x in comps)}.")
        if comps[-1] == 5:
            add(len(comps) * t, f"{fs(len(comps)*t)} counts 10% for every part. The last part is only 5%, which is half of 10%.")
            add(sum(F(c) * n / 100 for c in comps[:-1]) + t,
                f"{fs(sum(F(c)*n/100 for c in comps[:-1])+t)} counts 10% for the last part. It is only 5%, which is half of 10%.")
    if p == 10:
        add(n * 10, f"{fs(n*10)} multiplies {fs(n)} by 10. Finding 10% means dividing by 10.")
    if p == 5:
        add(t, f"{fs(t)} is 10% of {fs(n)}. A 5% amount is half of that.")
        add(2 * t, f"{fs(2*t)} doubles 10% instead of halving it.")
        add(n / 2, f"{fs(n/2)} is half of {fs(n)}, which is 50%, not 5%.")
    if p == 1:
        add(10 * r, f"{fs(10*r)} is 10% of {fs(n)}, not 1%.")
    if p == 2:
        add(r / 2, f"{fs(r/2)} is only 1% of {fs(n)}. 2% is twice that.")
    if p == 10:
        pass
    return C


def g64(q):
    t = q["question"]
    ch = q["choices"]
    m = re.match(r"If 10% of (\d+) is (\d+), what is (\d+)% of (\d+)\?", t)
    if m:
        n, a, p = int(m.group(1)), int(m.group(2)), int(m.group(3))
        assert F(a) == F(n, 10)
        r = F(a * p, 10)
        if p == 5:
            steps = ["5% is half of 10%.", f"10% of {n} is {a}, so {a} / 2 = {fs(r)}.", f"So 5% of {n} is {fs(r)}."]
        else:
            k = p // 10
            steps = [f"{p}% is {k} times 10%.", f"10% of {n} is {a}, so {k} x {a} = {fs(r)}.", f"So {p}% of {n} is {fs(r)}."]
        check = f"Check: {fs(r)} / {n} = {fs(r/n)}, which is {p}%."
        C = []
        comps = comps_for(p)
        C.append((N(a), f"{a} is the same as the 10% amount. {p}% is a different amount."))
        if p > 10:
            for j in range(2, p // 10):
                C.append((N(j * a), f"{fs(j*a)} is {j} x {a}. Use {p // 10} groups of 10%, not {j}."))
            C.append((N(F(a, 2)), f"{fs(F(a,2))} halves {a}. For {p}%, multiply by {p // 10} instead."))
        if p == 5:
            C.append((N(2 * a), f"{2*a} doubles {a} instead of halving it."))
            C.append((N(F(n, 2)), f"{fs(F(n,2))} is half of {n}, which is 50%, not 5%."))
        C.append((N(n), f"{n} is the whole amount. The percent was never taken."))
        return steps, check, C, N(r)
    m = re.match(r"Estimate a (\d+)% tip on a \$(\d+)", t) or re.search(r"(\d+)% .*?\$(\d+)", t) or None
    if m and ("tip" in t):
        p, n = int(m.group(1)), int(m.group(2))
        money = True
    else:
        m = re.search(r"\$(\d+)", t)
        mp = re.search(r"(\d+)%", t)
        if m and mp and ("discount" in t or "off" in t):
            n, p, money = int(m.group(1)), int(mp.group(1)), True
        else:
            m2 = re.search(r"(\d+)% of (\d+)", t)
            p, n, money = int(m2.group(1)), int(m2.group(2)), False
    if p == 15 and "tip" in t and False:
        pass
    s, r = mental_steps(p, n, money)
    cur = "$" if money else ""
    last = f"So the answer is {mon(r)}." if money else f"So {p}% of {fs(F(n))} is {fs(r)}."
    steps = s + [last]
    check = f"Check: {cur}{fs(r)} / {cur}{fs(F(n))} = {fs(F(r)/n)}, which is {p}%." if False else f"Check: {fs(r)} / {fs(F(n))} = {fs(F(r)/n)}, which is {p}%."
    C = pct_of_cands(p, n, r)
    return steps, check, C, N(r)


# ---------------------------------------------------------------- lesson 6-5
def g65(q):
    t = q["question"]
    m = re.search(r"(\d+)% of (\d+)", t)
    if m:
        p, n = int(m.group(1)), int(m.group(2))
        money = False
    else:
        p = int(re.search(r"(\d+)%", t).group(1))
        n = int(re.search(r"\$?(\d+)", re.sub(r"\d+%", "", t)).group(1))
        money = "$" in t
        # class with students
        if "students" in t:
            n = int(re.search(r"(\d+) students", t).group(1))
    n = F(n)
    r = n * p / 100
    cur = "$" if money else ""
    s = []
    if p == 100:
        s = ["100% means the whole amount.", f"100% of {fs(n)} is {fs(n)}."]
    elif p == 50:
        s = ["50% means half, because 50 out of 100 is 1/2.", f"Half of {fs(n)}: {fs(n)} / 2 = {fs(r)}."]
    elif p == 25:
        s = ["25% means one quarter, because 25 out of 100 is 1/4.", f"A quarter of {fs(n)}: {fs(n)} / 4 = {fs(r)}."]
    elif p == 10:
        s = ["10% means 1 out of 10, so divide by 10.", f"{fs(n)} / 10 = {fs(r)}."]
    elif p == 5:
        t10 = n / 10
        s = [f"First find 10%: {fs(n)} / 10 = {fs(t10)}.", f"5% is half of 10%: {fs(t10)} / 2 = {fs(r)}."]
    elif p == 75:
        qn = n / 4
        s = ["75% means three quarters, because 75 out of 100 is 3/4.", f"One quarter of {fs(n)}: {fs(n)} / 4 = {fs(qn)}.", f"Three quarters: 3 x {fs(qn)} = {fs(r)}."]
    else:
        s = [f"{p}% means {p} out of 100, so multiply by {p} and divide by 100.",
             f"{p} x {fs(n)} = {fs(p*n)}.", f"{fs(p*n)} / 100 = {fs(r)}."]
    if money or "students" in t:
        what = "dollars" if money else "students"
        s.append(f"So the answer is {mon(r)}." if money else f"So the answer is {fs(r)}.")
    else:
        s.append(f"So {p}% of {fs(n)} is {fs(r)}.")
    steps = s
    check = f"Check: {fs(r)} / {fs(n)} = {fs(r/n)}, which is {p}%."
    C = []

    def add(val, sent):
        C.append((N(val), sent))
    add(p, f"{p} is the percent number itself, not {p}% of {fs(n)}.")
    add(n, f"{fs(n)} is the whole amount. The percent was never taken.")
    if p == 75:
        add(n / 4, f"{fs(n/4)} is only one quarter of {fs(n)}. 75% is three quarters, so multiply by 3.")
    if p < 100:
        if money and re.search(r"off|discount", t):
            add(n - r, f"{fs(n-r)} is what is left to pay after the discount ({fs(n)} - {fs(r)}), not the amount taken off.")
        else:
            add(n - r, f"{fs(n-r)} is what is left over ({fs(n)} - {fs(r)}), not the {p}% part.")
    add(r * 10, f"{fs(r*10)} is 10 times too big. The decimal point is in the wrong place.")
    add(r / 10, f"{fs(r/10)} is 10 times too small. The decimal point is in the wrong place.")
    if p not in (10, 100):
        add(n / 10, f"{fs(n/10)} is only 10% of {fs(n)}.")
    if p == 50:
        add(2 * n, f"{fs(2*n)} doubles {fs(n)} instead of halving it.")
    if p > 100:
        extra = p - 100
        add(n - n * extra / 100, f"{fs(n-n*extra/100)} takes {extra}% away. Over 100% means adding {extra}% of {fs(n)} to {fs(n)}.")
        add(n * extra / 100, f"{fs(n*extra/100)} is only the extra {extra}%. It leaves out the whole {fs(n)}.")
        add(n + extra, f"{fs(n+extra)} adds the number {extra} to {fs(n)}. It should add {extra}% of {fs(n)}.")
    if p == 100:
        add(2 * n, f"{fs(2*n)} doubles {fs(n)}. 100% is the whole amount, not twice it.")
    return steps, check, C, N(r)


# ---------------------------------------------------------------- lesson 6-6
def g66(q):
    t = q["question"]
    a = int(re.search(r"\d+", t).group(0))
    p = int(re.search(r"(\d+)%", t).group(1))
    a = F(a)
    whole = a * 100 / p
    s = []
    if p == 100:
        s = [f"100% is the whole thing, so the whole is the same as the part.", f"The whole is {fs(a)}."]
    elif p == 50:
        s = [f"50% is half of the whole, so {fs(a)} is half.", f"The whole is double: 2 x {fs(a)} = {fs(whole)}."]
    elif p == 5:
        t10 = a * 2
        s = [f"5% is half of 10%, so 10% is double {fs(a)}: 2 x {fs(a)} = {fs(t10)}.",
             f"The whole is 10 groups of 10%: 10 x {fs(t10)} = {fs(whole)}."]
    elif p in (25, 75):
        k = p // 25
        qn = a / k
        if k == 1:
            s = [f"25% is one quarter, so {fs(a)} is one quarter of the whole.", f"The whole is 4 quarters: 4 x {fs(a)} = {fs(whole)}."]
        else:
            s = ["75% is three quarters, so the amount is 3 quarters of the whole.", f"One quarter: {fs(a)} / 3 = {fs(qn)}.",
                 f"The whole is 4 quarters: 4 x {fs(qn)} = {fs(whole)}."]
    elif p == 10:
        s = [f"10% is one tenth of the whole, so {fs(a)} is one tenth.", f"The whole is 10 tenths: 10 x {fs(a)} = {fs(whole)}."]
    else:
        k = p // 10
        t10 = a / k
        s = [f"{p}% is {k} groups of 10%, so divide the amount by {k} to find 10%.", f"{fs(a)} / {k} = {fs(t10)}, so 10% is {fs(t10)}.",
             f"The whole is 10 groups of 10%: 10 x {fs(t10)} = {fs(whole)}."]
    s.append(f"So the whole number is {fs(whole)}.")
    steps = s
    check = f"Check: {p}% of {fs(whole)} is {fs(whole)} x {p} / 100 = {fs(a)}." if False else f"Check: {fs(whole)} x {p} = {fs(whole*p)} and {fs(whole*p)} / 100 = {fs(a)}, which is the amount we started with."
    C = []

    def add(val, sent):
        C.append((N(val), sent))
    if p != 100:
        add(a * p / 100, f"{fs(a*p/100)} is {p}% of {fs(a)}, which goes the wrong way. {fs(a)} is the part, so the whole must be bigger than {fs(a)}.")
        add(a, f"{fs(a)} is the part given in the problem, not the whole.")
        add(a * p, f"{fs(a*p)} multiplies {fs(a)} by the percent number {p}.")
        add(a + 10, f"{fs(a+10)} is {fs(a)} + 10. The 10 from 10% was added on instead of working backward.")
        add(a + p, f"{fs(a+p)} is {fs(a)} + {p}. The percent number was added instead of working backward.")
        if p % 10 == 0 and p not in (10, 100):
            add(a * (p // 10), f"{fs(a*(p//10))} multiplies {fs(a)} by {p//10}. It should divide by {p//10} to find 10% and then multiply by 10.")
        add(a * 10, f"{fs(a*10)} is {fs(a)} x 10. That would be right if {fs(a)} were 10%, but here it is {p}%.")
        add(a / 10, f"{fs(a/10)} divides {fs(a)} by 10. The whole must be bigger than the part.")
        add(p, f"{p} is the percent number itself, not the whole.")
        if p == 75:
            add(a * 3, f"{fs(a*3)} is {fs(a)} x 3. It uses the 3 from 3/4 but ignores that {fs(a)} is already 3 quarters.")
    else:
        add(a / 10, f"{fs(a/10)} divides {fs(a)} by 10. 100% is the whole, so the whole is the same as the part.")
        add(a * 2, f"{fs(a*2)} doubles {fs(a)}. That would be right for 50%, not 100%.")
        add(a * 10, f"{fs(a*10)} is {fs(a)} x 10. That would be right if {fs(a)} were 10%, but here it is 100%.")
    return steps, check, C, N(whole)


GENS = {"6-1": g61, "6-2": g62, "6-3": g63, "6-4": g64, "6-5": g65, "6-6": g66}
