"""Lessons 5-5, 5-6, 5-7: unit rates, comparing rates, scaling rates."""
import re
from fractions import Fraction

from steps_t5_common import (F, fmt, money, strip_end, terminating, c_num, c_text,
                             build_mistakes, answer_line)
from steps_t5_compare import compare_items


def nums_of(t):
    return [(f, F(s)) for f, s in re.findall(r"(\$?)(\d+(?:\.\d+)?)", t)]


RATE_RE = re.compile(r"(\$?\d+(?:\.\d+)?)(?: ([a-z ]+?))? per (\w+)")


def val(x, dollar):
    return money(x) if dollar else fmt(x)


# =====================================================================
# 5-5 unit rates
# =====================================================================
def l55(n, q):
    t = q["question"]
    ch = q["choices"]
    key = q["correctAnswer"]
    if n == 3:
        steps = ["A rate compares two amounts with different units.",
                 "60 miles in 2 hours compares miles with hours, which are different units.",
                 "The other choices compare the same kind of thing with itself or two counts of people.",
                 "So 60 miles in 2 hours is the rate."]
        check = "Check: 60 / 2 = 30, and that answer is in miles per hour, a mix of two units."
        mist = {"A": "3 boys to 2 girls compares two counts of people. It is a ratio, not a rate.",
                "C": "4 apples to 5 apples uses the same unit, apples, on both sides. It is a ratio, not a rate.",
                "D": "7 red to 9 red uses the same unit on both sides. It is a ratio, not a rate."}
        assert key == "B"
        return steps, check, mist
    if n == 23:
        steps = ["A rate compares two amounts with different units.",
                 "72 miles in 3 hours compares miles with hours, which are different units.",
                 "The other choices put cups with cups, boys with boys, and cats with cats.",
                 "So 72 miles in 3 hours is the rate."]
        check = "Check: 72 / 3 = 24, and that answer is in miles per hour, a mix of two units."
        mist = {"A": "4 cups to 6 cups uses the same unit, cups, on both sides. It is a ratio, not a rate.",
                "B": "5 boys to 8 boys uses the same unit on both sides. It is a ratio, not a rate.",
                "C": "2 cats to 3 cats uses the same unit on both sides. It is a ratio, not a rate."}
        assert key == "D"
        return steps, check, mist
    if n == 24:
        steps = ["A unit rate tells the amount for exactly 1 of something.",
                 "$3 per pound says $3 for 1 pound, so it is a unit rate.",
                 "The other choices are for more than 1, or are not rates at all.",
                 "So the unit rate is $3 per pound."]
        check = "Check: $12 for 4 pounds is 12 / 4 = 3, which is the same $3 for 1 pound."
        mist = {"B": "$12 for 4 pounds is the price for 4 pounds, not for 1. Divide to get 12 / 4 = 3 dollars for 1 pound.",
                "C": "6 to 9 is a ratio of two numbers. It has no unit and does not say 'for 1'.",
                "D": "150 miles in 3 hours is the distance for 3 hours, not for 1. Divide to get 150 / 3 = 50 miles for 1 hour."}
        assert key == "A"
        return steps, check, mist
    if n == 31:
        steps = ["A unit rate is the amount for 1 minute.",
                 "To share 210 words equally over 6 minutes, divide: 210 / 6 = 35.",
                 f"So the answer is: {strip_end(ch[key])}."]
        check = "Check: 35 x 6 = 210, so 35 words in each of 6 minutes gives 210 words."
        mist = {"A": "210 x 6 = 1260 is much bigger than 210. A rate for 1 minute is smaller than the whole amount, so divide.",
                "B": "210 + 6 = 216 adds words to minutes, which are different units. Dividing finds the amount for 1 minute.",
                "C": "6 / 210 puts the numbers upside down. That gives minutes for 1 word, not words for 1 minute."}
        assert key == "D"
        return steps, check, mist

    nm = nums_of(t)
    assert len(nm) == 2, (q["id"], nm)
    (f1, a), (f2, b) = nm
    price = "price" in t.lower() or "cost" in t.lower()
    ans = None
    for N, M in ((a, b), (b, a)):
        if M != 0 and c_num(ch[key]) == N / M:
            ans, num, den = N / M, N, M
            break
    assert ans is not None, (q["id"], "key is neither a/b nor b/a", ch[key])
    dollar = "$" in ch[key]
    m = re.search(r"per (\w+)\?", t)
    unit = m.group(1) if m else ""
    ndollar = "$" in t and (f1 == "$" and num == a or f2 == "$" and num == b)
    if dollar:
        steps = [f"A unit rate is the amount for 1. To find the price for 1 {unit}, divide the cost by the number of {unit}s: {money(num)} / {fmt(den)}."
                 if unit else f"A unit rate is the amount for 1, so divide {money(num)} by {fmt(den)}.",
                 f"{money(num)} / {fmt(den)} = {money(ans)}.",
                 f"So the answer is {strip_end(ch[key])}."]
    else:
        steps = [f"A unit rate is the amount for 1. To find {unit and ('the amount per ' + unit)}, divide {fmt(num)} by {fmt(den)}." if unit else f"A unit rate is the amount for 1, so divide {fmt(num)} by {fmt(den)}.",
                 f"{fmt(num)} / {fmt(den)} = {fmt(ans)}.",
                 f"So the answer is {strip_end(ch[key])}."]
    if dollar:
        check = f"Check: {money(ans)} x {fmt(den)} = {money(num)}, the cost in the problem."
    else:
        check = f"Check: {fmt(ans)} x {fmt(den)} = {fmt(num)}, the amount in the problem."
    cands = []
    S = lambda v: val(v, dollar)
    cands.append((num - den, f"{S(num - den)} is {fmt(num)} - {fmt(den)}. A unit rate comes from dividing, not subtracting."))
    cands.append((num + den, f"{S(num + den)} is {fmt(num)} + {fmt(den)}. A unit rate comes from dividing, not adding."))
    cands.append((num * den, f"{S(num * den)} is {fmt(num)} x {fmt(den)}. A unit rate comes from dividing, not multiplying."))
    cands.append((num, f"{S(num)} is just the {fmt(num)} from the problem. Divide it by {fmt(den)} to get the amount for 1."))
    if den != num:
        cands.append((den, f"{S(den)} is just the {fmt(den)} from the problem, not the amount for 1."))
    return steps, check, build_mistakes(q, c_num, ans, cands)


# =====================================================================
# 5-6 comparing rates
# =====================================================================
def l56(n, q):
    ch = q["choices"]
    key = q["correctAnswer"]
    if n == 24:
        steps = ["The cost per unit is what you pay for 1 of something.",
                 "If you pay less for each one, you save money on every one you buy.",
                 "So the lower cost per unit makes the better buy."]
        check = "Check: $2 for 1 apple is a better buy than $3 for 1 apple, and 2 is the lower cost per unit."
        mist = {"B": "A higher cost per unit means you pay more for each one, which is the worse buy.",
                "C": "A bigger total price can just come from a bigger package. Compare the cost for 1 instead.",
                "D": "A bigger package is not always cheaper for each one. Compare the cost for 1 instead."}
        assert key == "A"
        return steps, check, mist
    if n == 25:
        steps = ["Speed is the distance for 1 hour.",
                 "The car that goes farther in each hour is faster.",
                 "So the higher distance per hour is the faster speed."]
        check = "Check: 60 miles per hour is faster than 40 miles per hour, and 60 is the higher distance per hour."
        mist = {"A": "A lower distance per hour means slower, not faster.",
                "C": "A longer total time does not say how fast. Speed is the distance in 1 hour.",
                "D": "A shorter total distance just means less ground was covered. It does not say how fast."}
        assert key == "B"
        return steps, check, mist
    if n == 40:
        steps = ["The unit price is the total cost divided by the amount in the bag.",
                 "The cost is the same, so a bigger amount shares that cost among more units.",
                 "For example, $12 for 3 lb is 12 / 3 = 4 dollars per lb, and $12 for 4 lb is 12 / 4 = 3 dollars per lb.",
                 "So the bag that holds more has the lower unit price."]
        check = "Check: in the example the 4 lb bag holds more and costs 3 dollars per lb, which is less than the 4 dollars per lb of the 3 lb bag."
        mist = {"A": "The bag that holds less costs more for each unit. In the example, the 3 lb bag costs 4 dollars per lb and the 4 lb bag costs 3 dollars per lb.",
                "C": "They are not equal. In the example, 12 / 3 = 4 and 12 / 4 = 3 are different."}
        assert key == "B"
        return steps, check, mist
    return compare_items(q)


# =====================================================================
# 5-7 scaling rates
# =====================================================================
def l57(n, q):
    t = q["question"]
    ch = q["choices"]
    key = q["correctAnswer"]
    if n == 32:
        steps = ["The car goes 50 miles in each hour.",
                 "For 8 hours there are 8 of those hours, so multiply: 50 x 8 = 400.",
                 "So you multiply 50 by 8."]
        check = "Check: 400 / 8 = 50, the miles in 1 hour."
        mist = {"A": "50 / 8 splits 50 miles over 8 hours. The question has 50 miles in each hour, so the distance is bigger, not smaller.",
                "C": "50 + 8 = 58 adds miles to hours, which are different units.",
                "D": "8 / 50 puts the numbers upside down and gives hours for 1 mile."}
        assert key == "B"
        return steps, check, mist
    nm = nums_of(t)
    low = t.lower()

    # ----- (d) N things every M units, find K units -----
    if n in (10, 24, 25):
        (_, N), (_, M), (_, K) = nm
        u = N / M
        ans = u * K
        steps = [f"Find the amount for 1: {fmt(N)} / {fmt(M)} = {fmt(u)}.",
                 f"Multiply by {fmt(K)}: {fmt(u)} x {fmt(K)} = {fmt(ans)}.",
                 f"So the answer is {strip_end(ch[key])}."]
        check = f"Check: {fmt(ans)} / {fmt(K)} = {fmt(u)}, the amount for 1."
        cands = [(N * K, f"{fmt(N * K)} is {fmt(N)} x {fmt(K)}. That ignores 'every {fmt(M)}': {fmt(N)} is made every {fmt(M)}, not every 1."),
                 (N + K, f"{fmt(N + K)} is {fmt(N)} + {fmt(K)}. A rate is scaled by multiplying, not adding.")]
        return steps, check, build_mistakes(q, c_num, ans, cands)

    # ----- (b) price for M, find price for K -----
    if n in (1, 5, 8, 17, 18, 19, 20, 37, 38):
        toks = nums_of(t)
        pr = [x for f, x in toks if f == "$"]
        others = [x for f, x in toks if f != "$"]
        assert len(pr) == 1 and len(others) == 2, (q["id"], toks)
        P_ = pr[0]
        M, K = others
        ans = P_ / M * K
        if K % M == 0:
            k = K / M
            steps = [f"Find how many times bigger {fmt(K)} is than {fmt(M)}: {fmt(K)} / {fmt(M)} = {fmt(k)}.",
                     f"The cost is {fmt(k)} times as much: {money(P_)} x {fmt(k)} = {money(ans)}.",
                     f"So the answer is {strip_end(ch[key])}."]
            check = f"Check: {money(ans)} / {fmt(k)} = {money(P_)}, the cost for {fmt(M)}."
        else:
            u = P_ / M
            assert terminating(u), q["id"]
            steps = [f"Find the cost for 1: {money(P_)} / {fmt(M)} = {money(u)}.",
                     f"Multiply by {fmt(K)}: {money(u)} x {fmt(K)} = {money(ans)}.",
                     f"So the answer is {strip_end(ch[key])}."]
            check = f"Check: {money(ans)} / {fmt(K)} = {money(u)}, the cost for 1."
        cands = [(P_ * K, f"{money(P_ * K)} is {money(P_)} x {fmt(K)}. {money(P_)} is the cost for {fmt(M)}, not for 1, so it cannot be multiplied by {fmt(K)} directly."),
                 (P_ * M, f"{money(P_ * M)} is {money(P_)} x {fmt(M)}. That uses {fmt(M)}, the amount in the problem, instead of {fmt(K)}."),
                 (P_ / M, f"{money(P_ / M)} is only the cost for 1. It still has to be multiplied by {fmt(K)}.")]
        return steps, check, build_mistakes(q, c_num, ans, cands)

    # ----- (c) time to reach a total at a rate -----
    if n in (6, 9, 21, 22, 23, 28, 29, 35, 36, 40):
        (_, r), (_, T) = nm
        ans = T / r
        m = RATE_RE.search(t)
        rate_txt = f"{money(r) if '$' in t else fmt(r)}{(' ' + m.group(2)) if m and m.group(2) else ''} per {m.group(3)}" if m else fmt(r)
        steps = [f"The rate is {rate_txt}. To find how many it takes, divide the total by the rate.",
                 f"{fmt(T)} / {fmt(r)} = {fmt(ans)}.",
                 f"So the answer is {strip_end(ch[key])}."]
        check = f"Check: {fmt(r)} x {fmt(ans)} = {fmt(T)}, the total in the problem."
        cands = [(T - r, f"{fmt(T - r)} is {fmt(T)} - {fmt(r)}. Finding how long it takes needs dividing, not subtracting."),
                 (T + r, f"{fmt(T + r)} is {fmt(T)} + {fmt(r)}. Finding how long it takes needs dividing, not adding."),
                 (T * r, f"{fmt(T * r)} is {fmt(T)} x {fmt(r)}. Finding how long it takes needs dividing, not multiplying."),
                 (T, f"{fmt(T)} is the total from the problem, not the time it takes."),
                 (r, f"{fmt(r)} is the rate from the problem, not the time it takes.")]
        dollar = "$" in ch[key]
        return steps, check, build_mistakes(q, c_num, ans, cands)

    # ----- (a) rate x amount -----
    (f1, r), (_, K) = nm
    ans = r * K
    dollar = f1 == "$"
    m = RATE_RE.search(t)
    unit = m.group(3) if m else ""
    noun = m.group(2) or "" if m else ""
    S = (lambda v: money(v)) if dollar else fmt
    steps = [f"The rate is {S(r)}{(' ' + noun) if noun else ''} for every 1 {unit}.".replace("  ", " "),
             f"For the amount in the problem, multiply the rate by {fmt(K)}: {S(r)} x {fmt(K)} = {S(ans)}.",
             f"So the answer is {strip_end(ch[key])}."]
    check = f"Check: {S(ans)} / {fmt(K)} = {S(r)}, the rate we started with."
    cands = [(r + K, f"{S(r + K)} is {S(r)} + {fmt(K)}. A rate is scaled by multiplying, not adding."),
             (r / K, f"{S(r / K)} is {S(r)} / {fmt(K)}. Scaling up needs multiplying, not dividing.")]
    return steps, check, build_mistakes(q, c_num, ans, cands)
