"""Worked answers for the number lessons of Topic 3: 3-1 exponents, 3-2 GCF, 3-3 order of
operations, 3-5 evaluating expressions.  Every handler returns
    dict(steps=[...], check="...", kind="num"|"expr"|"text", target=..., cands=[(target, note), ...])
The runner asserts target == the keyed choice before anything is saved."""
import re
from fractions import Fraction
from math import gcd, isqrt

from steps_t3_common import (
    alg_tokens, back_check, factors, final_text, fmt, join_list, lcm, norm, numeric_candidates,
    prime_factors, render, run, same_expr, stage_steps, subst, tokenize, eval_expr, choice_num,
)


def ct(q):
    return q["choices"][q["correctAnswer"]]


def power_chain_steps(a, b):
    """Meaning, two-at-a-time products.  Returns (list_of_steps, value)."""
    v = a ** b
    steps = [f"{a}^{b} means {a} is used as a factor {b} times: " + " x ".join([str(a)] * b) + "."]
    if a == 1:
        steps.append("1 x 1 = 1, and multiplying by 1 again and again never changes the answer.")
    else:
        acc = a
        items = []
        for _ in range(b - 1):
            new = acc * a
            items.append(f"{acc} x {a} = {new}")
            acc = new
        steps.append("Multiply two at a time: " + ", ".join(items) + ".")
    return steps, v


def divback(a, b, v):
    if a == 1:
        return "1 times itself any number of times is still 1."
    items = []
    acc = v
    for _ in range(b - 1):
        items.append(f"{acc} ÷ {a} = {acc // a}")
        acc //= a
    return "Check by dividing back by " + str(a) + ": " + ", ".join(items) + "."


# ===================================================================== 3-1
def t3_1(q):
    t = q["question"].replace("−", "-")
    ch = q["choices"]
    key = q["correctAnswer"]

    m = re.fullmatch(r"In the expression (\d+)\^(\d+), which number is the (base|exponent)\?", t)
    if m:
        a, b, which = int(m[1]), int(m[2]), m[3]
        ans = a if which == "base" else b
        other = b if which == "base" else a
        steps = [f"In {a}^{b}, the big number {a} is the base and the small raised number {b} is the exponent.",
                 "The base is the number that gets multiplied. The exponent says how many times.",
                 f"So the {which} is {ans}."]
        check = (f"Check: {a}^{b} means " + " x ".join([str(a)] * b) +
                 f", so {a} is the number being multiplied and {b} counts the {a}s.")
        note = (f"{other} is the {'exponent' if which == 'base' else 'base'}, not the {which}: the base is the number being "
                "multiplied and the exponent says how many times.")
        return dict(steps=steps, check=check, kind="num", target=Fraction(ans), cands=[(Fraction(other), note)])

    m = re.fullmatch(r"Which expression is the same as ((?:\d+ × )+\d+)\?", t)
    if m:
        nums = [int(x) for x in m[1].split(" × ")]
        a, n = nums[0], len(nums)
        assert all(x == a for x in nums)
        steps = [f"Count how many times {a} is multiplied: {n} times.",
                 f"The number being multiplied is the base: {a}.",
                 f"The number of times is the exponent: {n}.",
                 f"So the expression is {a}^{n}."]
        v = a ** n
        check = f"Check: {a}^{n} = " + " x ".join([str(a)] * n) + f" = {v}."
        cands = [(f"{a}^{n - 1}", f"{a}^{n - 1} counts the {n - 1} multiplication signs instead of the {n} numbers."),
                 (f"{n}^{a}", f"{n}^{a} has the base and exponent the wrong way round: the base is {a} and the exponent is {n}."),
                 (str(a * n), f"{a * n} is {a} x {n}: it multiplies {a} by the count instead of writing an exponent.")]
        return dict(steps=steps, check=check, kind="expr", target=f"{a}^{n}", cands=cands)

    m = re.fullmatch(r"What is (\d+)\^(\d+) written as repeated multiplication\?", t)
    if m:
        a, b = int(m[1]), int(m[2])
        rep = " × ".join([str(a)] * b)
        steps = [f"In {a}^{b}, the base is {a} and the exponent is {b}.",
                 f"The exponent tells how many {a}s to multiply: {b}.",
                 f"So {a}^{b} = " + " x ".join([str(a)] * b) + "."]
        check = f"Check: " + " x ".join([str(a)] * b) + f" = {a ** b}, and {a}^{b} = {a ** b}."
        cands = [(f"{a} × {b}", f"{a} x {b} multiplies the base by the exponent just once; the base must be written {b} times."),
                 (" × ".join([str(b)] * a), f"{b} x {b} uses the exponent {b} as the base; the base is {a}."),
                 ]
        return dict(steps=steps, check=check, kind="text", target=rep, cands=cands)

    m = re.fullmatch(r"What does “(\d+) cubed” mean\?", t)
    if m:
        a = int(m[1])
        steps = ["Cubed means the exponent is 3.", f"So {a} cubed is {a}^3.",
                 f"{a}^3 means {a} is used as a factor 3 times: {a} x {a} x {a}."]
        check = f"Check: {a} x {a} x {a} = {a ** 3}, and {a}^3 = {a ** 3}."
        rep = f"{a} × {a} × {a}"
        cands = [(f"{a} × 3", f"{a} x 3 multiplies by 3 once; cubed means three {a}s multiplied together."),
                 (f"{a} × {a}", f"{a} x {a} has only two {a}s; that is {a} squared, not cubed."),
                 (f"{a} + {a} + {a}", f"{a} + {a} + {a} adds the {a}s; an exponent means multiply.")]
        return dict(steps=steps, check=check, kind="text", target=rep, cands=cands)

    m = re.fullmatch(r"What (?:is|does) (?:the value of )?(\d+)\^(\d+)(?: equal)?\?", t) or \
        re.fullmatch(r"What is the value of (\d+)\^(\d+)\?", t)
    if m:
        a, b = int(m[1]), int(m[2])
        steps, v = power_chain_steps(a, b)
        steps.append(f"So {a}^{b} = {v}.")
        toks = [Fraction(a), "^", Fraction(b)]
        cands = numeric_candidates(toks, Fraction(v))
        return dict(steps=steps, check=divback(a, b, v), kind="num", target=Fraction(v), cands=cands)

    m = re.fullmatch(r"A number (squared|cubed) equals (\d+)\. What is the number\?", t)
    if m:
        k = 2 if m[1] == "squared" else 3
        N = int(m[2])
        n = round(N ** (1.0 / k))
        assert n ** k == N
        steps = [f"We need a number n so that " + " x ".join(["n"] * k) + f" = {N}."]
        trials = []
        for c in range(max(1, n - 2), n + 1):
            prod = " x ".join([str(c)] * k)
            trials.append(f"{prod} = {c ** k}" + (" (too small)" if c < n else ""))
        steps.append("Try whole numbers: " + ", ".join(trials) + ".")
        steps.append(f"{n} works, so the number is {n}.")
        check = f"Check: {n}^{k} = " + " x ".join([str(n)] * k) + f" = {N}."
        cands = []
        if k == 3 and isqrt(N) ** 2 == N:
            r = isqrt(N)
            cands.append((Fraction(r), f"{r} x {r} = {N} uses only two factors; cubed needs three."))
        if k == 2 and round(N ** (1 / 3)) ** 3 == N:
            r = round(N ** (1 / 3))
            cands.append((Fraction(r), f"{r} x {r} x {r} = {N} uses three factors; squared needs two."))
        cands.append((Fraction(N, k), f"{fmt(Fraction(N, k))} is {N} ÷ {k}: it divides by the exponent instead of finding a number that multiplies to {N}."))
        return dict(steps=steps, check=check, kind="num", target=Fraction(n), cands=cands)

    m = re.fullmatch(r"Which is greater: (\d+)\^(\d+) or (\d+)\^(\d+)\?", t)
    if m:
        a, b, c, d = map(int, m.groups())
        va, vb = a ** b, c ** d
        la, lb = f"{a}^{b}", f"{c}^{d}"
        ca = " x ".join([str(a)] * b)
        cb = " x ".join([str(c)] * d)
        steps = ["Work out both powers. Do not guess from the small exponents.",
                 f"{la} = {ca} = {va}.", f"{lb} = {cb} = {vb}."]
        if va == vb:
            steps.append(f"{va} and {vb} are the same, so they are equal.")
            target = "They are equal"
        elif va > vb:
            steps.append(f"{va} is bigger than {vb}, so {la} is greater.")
            target = f"{la} is greater"
        else:
            steps.append(f"{vb} is bigger than {va}, so {lb} is greater.")
            target = f"{lb} is greater"
        check = f"Check: {va} ÷ {a} = {va // a} and {vb} ÷ {c} = {vb // c}, which is one {a} and one {c} fewer in each product."
        # simpler, truly checkable form
        check = f"Check by dividing back: {va} ÷ {a} = {va // a} and {vb} ÷ {c} = {vb // c}; each answer now has one factor less."
        cands = []
        pick_exp = la if b > d else lb if d > b else None
        pick_base = la if a > c else lb if c > a else None
        if pick_exp and (va == vb or (va > vb) != (pick_exp == la)):
            cands.append((f"{pick_exp} is greater", f"{pick_exp} has the bigger exponent, but a bigger exponent does not always mean a bigger value: {la} = {va} and {lb} = {vb}."))
        if pick_base and (va == vb or (va > vb) != (pick_base == la)):
            cands.append((f"{pick_base} is greater", f"{pick_base} has the bigger base, but the base alone does not decide it: {la} = {va} and {lb} = {vb}."))
        return dict(steps=steps, check=check, kind="text", target=target, cands=cands)

    if t == "Which is the largest value?":
        opts = {L: ch[L] for L in "ABCD"}
        vals = {}
        for L, s in opts.items():
            a, b = map(int, s.split("^"))
            vals[L] = (a, b, a ** b)
        big = max(vals, key=lambda L: vals[L][2])
        lines = [f"{opts[L]} = " + " x ".join([str(vals[L][0])] * vals[L][1]) + f" = {vals[L][2]}" for L in "ABCD"]
        steps = ["Work out every choice. Do not guess from the exponents.",
                 lines[0] + ". " + lines[1] + ".", lines[2] + ". " + lines[3] + ".",
                 f"The values are " + join_list([vals[L][2] for L in "ABCD"]) + f". The largest is {vals[big][2]}, which is {opts[big]}."]
        check = "Check: " + "; ".join(f"{vals[L][2]} ÷ {vals[L][0]} = {vals[L][2] // vals[L][0]}" for L in "ABCD") + "."
        cands = []
        top_exp = max(vals, key=lambda L: vals[L][1])
        if top_exp != big and sum(1 for L in vals if vals[L][1] == vals[top_exp][1]) == 1:
            cands.append((opts[top_exp], f"{opts[top_exp]} has the biggest exponent ({vals[top_exp][1]}), but it equals only {vals[top_exp][2]}; the exponent alone does not decide."))
        return dict(steps=steps, check=check, kind="expr", target=opts[big], cands=cands)

    m = re.fullmatch(r"Which expression equals (\d+)\?", t)
    if m:
        N = int(m[1])
        opts = {L: ch[L] for L in "ABCD"}
        vals = {L: eval_expr(opts[L]) for L in "ABCD"}
        good = [L for L in "ABCD" if vals[L] == N]
        assert len(good) == 1
        g = good[0]

        def expand(s0):
            s = s0.replace("\u00d7", "x")
            mm = re.fullmatch(r"(\d+)\^(\d+)", s)
            if mm:
                a, b = int(mm[1]), int(mm[2])
                if b <= 4:
                    return f"{s} = " + " x ".join([str(a)] * b) + f" = {a ** b}"
                return f"{s} = {a ** b}"
            return f"{s} = {fmt(eval_expr(s0))}"
        steps = [f"Work out each choice and see which one equals {N}.",
                 expand(opts["A"]) + ". " + expand(opts["B"]) + ".",
                 expand(opts["C"]) + ". " + expand(opts["D"]) + ".",
                 f"Only {opts[g]} equals {N}."]
        a0, b0 = map(int, opts[g].split("^")) if re.fullmatch(r"\d+\^\d+", opts[g]) else (0, 0)
        check = f"Check: {opts[g]} = " + " x ".join([str(a0)] * b0) + f" = {N}." if a0 else f"Check: {opts[g]} = {N}."
        cands = []
        if a0:
            cands.append((f"{b0}^{a0}", f"{b0}^{a0} has the base and exponent swapped: it equals {b0 ** a0}, not {N}."))
        return dict(steps=steps, check=check, kind="expr", target=opts[g], cands=cands)

    m = re.fullmatch(r"A square garden has sides of (\d+) feet\. Using an exponent, its area is (\d+)\^2 square feet\. What is the area\?", t)
    if m:
        a = int(m[1])
        steps = [f"The area is {a}^2 square feet.", f"{a}^2 means {a} x {a}.", f"{a} x {a} = {a * a}.",
                 f"So the area is {ct(q)}."]
        cands = numeric_candidates([Fraction(a), "^", Fraction(2)], Fraction(a * a))
        return dict(steps=steps, check=divback(a, 2, a * a), kind="num", target=Fraction(a * a), cands=cands)

    m = re.fullmatch(r"A bacteria doubles every hour starting from 1\. After 5 hours there are 2\^5 bacteria\. How many is that\?", t)
    if m:
        st, v = power_chain_steps(2, 5)
        steps = ["The count doubles every hour, so after 5 hours there are 2^5 bacteria."] + st + [f"So there are {ct(q)} bacteria."]
        cands = numeric_candidates([Fraction(2), "^", Fraction(5)], Fraction(v))
        return dict(steps=steps, check=divback(2, 5, v), kind="num", target=Fraction(v), cands=cands)

    m = re.fullmatch(r"Evaluate (.+?)\.", t)
    if m:
        return expression_solution(q, tokenize(m[1]))
    return None


def order_intro(acts):
    names = {"brackets": "brackets", "exp": "exponents", "muldiv": "multiplying and dividing from left to right",
             "addsub": "adding and subtracting from left to right"}
    kinds = []
    for a in acts:
        if a["kind"] not in kinds:
            kinds.append(a["kind"])
    if len(kinds) == 1:
        if kinds[0] == "brackets":
            return "Work inside the brackets first."
        return f"This only needs {names[kinds[0]].replace(' from left to right', '')}, so work from left to right."
    return "Work in this order: " + ", then ".join(names[k] for k in kinds) + "."


def expression_solution(q, toks, lead=None, final=None, implicit_concat=False, use_intro=True):
    v, acts = run(toks)
    steps = []
    if lead:
        steps.append(lead)
    if use_intro:
        steps.append(order_intro(acts))
    steps += stage_steps(acts)
    steps.append(final or f"So the value is {ct(q)}.")
    cands = numeric_candidates(toks, v, implicit_concat=implicit_concat)
    return dict(steps=steps, check=back_check(acts), kind="num", target=v, cands=cands)


# ===================================================================== 3-2
def t3_2(q):
    t = q["question"]
    nums = [int(x) for x in re.findall(r"\d+", t)]
    word = {
        "3-2-q9": ("kits", "The number of kits has to divide both {a} and {b} evenly, so we need the GCF of {a} and {b}.", "the largest number of kits is"),
        "3-2-q31": ("boxes", "The number of boxes has to divide both {a} and {b} evenly, so we need the GCF of {a} and {b}.", "the largest number of boxes is"),
        "3-2-q32": ("bouquets", "The number of bouquets has to divide both {a} and {b} evenly, so we need the GCF of {a} and {b}.", "the greatest number of bouquets is"),
        "3-2-q34": ("cm", "Each piece length has to divide both {a} and {b} evenly, so we need the GCF of {a} and {b}.", "the longest each piece can be is"),
        "3-2-q36": ("sets", "The number of sets has to divide both {a} and {b} evenly, so we need the GCF of {a} and {b}.", "the greatest number of sets is"),
        "3-2-q40": ("rows", "The number of rows has to divide both {a} and {b} evenly, so we need the GCF of {a} and {b}.", "the greatest number of rows is"),
    }.get(q["id"])
    if word:
        assert len(nums) == 2 or q["id"] in ("3-2-q34",), nums
        nums = nums[:2]
    elif q["id"] == "3-2-q22":
        nums = nums[-2:]
    g = nums[0]
    for n in nums[1:]:
        g = gcd(g, n)
    steps = []
    label = join_list(nums)
    if word:
        steps.append(word[1].format(a=nums[0], b=nums[1]))
    if q["id"] == "3-2-q22":
        pf = [prime_factors(n) for n in nums]
        steps.append("Break each number into prime factors: " +
                     " and ".join(f"{n} = " + " x ".join(map(str, p)) for n, p in zip(nums, pf)) + ".")
        shared = []
        for p in sorted(set(pf[0])):
            for _ in range(min(pf[0].count(p), pf[1].count(p))):
                shared.append(p)
        steps.append("Find the primes both numbers share: " + join_list(shared) + ".")
        prod = 1
        for p in shared:
            prod *= p
        steps.append("Multiply the shared primes: " + " x ".join(map(str, shared)) + f" = {prod}.")
        assert prod == g
        steps.append(f"So the GCF of {label} is {g}.")
    else:
        fl = [factors(n) for n in nums]
        for n, f in zip(nums, fl):
            steps.append(f"Factors of {n}: " + ", ".join(map(str, f)) + ".")
        common = [d for d in fl[0] if all(d in f for f in fl[1:])]
        steps.append("Factors that are in every list: " + ", ".join(map(str, common)) + ".")
        if word:
            tail = ct(q)
            steps.append(f"The greatest of these is {g}, so {word[2]} {tail}.")
        else:
            steps.append(f"The greatest of these is {g}, so the GCF of {label} is {g}.")
    quotients = [n // g for n in nums]
    check = ("Check: " + ", ".join(f"{n} ÷ {g} = {n // g}" for n in nums[:-1]) +
             f" and {nums[-1]} ÷ {g} = {nums[-1] // g}; " + join_list(quotients) +
             " have no common factor except 1, so no bigger number divides all of them.")
    L = nums[0]
    for n in nums[1:]:
        L = lcm(L, n)
    cands = []
    common_all = [d for d in factors(nums[0]) if all(n % d == 0 for n in nums)]
    for d in common_all:
        if d != g:
            who = f"{label}" if len(nums) > 2 else f"{nums[0]} and {nums[1]}"
            cands.append((Fraction(d), f"{d} divides {who}, but it is not the greatest one: {g} divides them too."))
    if L != g:
        who_l = f"{nums[0]} and {nums[1]} both" if len(nums) == 2 else join_list(nums, "and") + " all"
        cands.insert(0, (Fraction(L), f"{L} is the LCM, the smallest number that {who_l} divide into. The question asks for the GCF."))
    return dict(steps=steps, check=check, kind="num", target=Fraction(g), cands=cands)


# ===================================================================== 3-3
def t3_3(q):
    t = q["question"]
    m = re.fullmatch(r"Evaluate: (.+)", t)
    if m:
        return expression_solution(q, tokenize(m[1]))
    m = re.fullmatch(r"A pizza shop sells 3 pizzas at \$8 each and 2 sodas at \$2 each\. The expression 3 × 8 \+ 2 × 2 gives the total\. What is it\?", t)
    if m:
        toks = tokenize("3 × 8 + 2 × 2")
        lead = "The pizzas cost 3 x 8 dollars and the sodas cost 2 x 2 dollars, so the total is 3 x 8 + 2 x 2."
        return expression_solution(q, toks, lead=lead, final=f"So the total is {ct(q)}.", use_intro=False)
    return None


# ===================================================================== 3-5
SPECIAL_35 = {
    "3-5-q10": ("60m", {"m": 3}, "The car goes 60m miles in m hours, so for 3 hours use m = 3.", "So in 3 hours it goes {ct}."),
    "3-5-q35": ("5h + 8", {"h": 4}, "The cost is 5h + 8 dollars, so for 4 hours use h = 4.", "So 4 hours cost {ct}."),
    "3-5-q38": ("(b × h) ÷ 2", {"b": 6, "h": 8}, "The area is (b x h) ÷ 2, so use b = 6 and h = 8.", "So the area is {ct}."),
    "3-5-q40": ("15 + 0.10t", {"t": 50}, "The cost is 15 + 0.10t dollars, so for 50 texts use t = 50.", "So 50 texts cost {ct}."),
}


def t3_5(q):
    t = q["question"]
    lead = None
    final = None
    if q["id"] in SPECIAL_35:
        expr, env, lead, fin = SPECIAL_35[q["id"]]
        final = fin.format(ct=ct(q))
    else:
        m = re.fullmatch(r"Evaluate (.+?) when (.+)\.", t)
        expr = m[1]
        env = {}
        for part in re.split(r" and ", m[2]):
            vv = re.fullmatch(r"([a-z]) = (\d+)", part.strip())
            env[vv[1]] = int(vv[2])
    toks = alg_tokens(expr)
    sub = subst(toks, env)
    names = join_list([f"{k} with {v}" for k, v in env.items()])
    steps = []
    if lead:
        steps.append(lead)
    steps.append(f"Replace {names}: {render(sub)}.")
    v, acts = run(sub)
    steps += stage_steps(acts)
    steps.append(final or f"So the value is {ct(q)}.")
    cands = numeric_candidates(sub, v, implicit_concat=True)
    return dict(steps=steps, check=back_check(acts), kind="num", target=v, cands=cands)
