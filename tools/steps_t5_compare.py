"""Compare two items by a rate or a ratio (used by lessons 5-3 and 5-6)."""
import re
from fractions import Fraction

from steps_t5_common import F, fmt, money, lcm, strip_end, terminating, build_mistakes

STOP = {"in", "to", "for", "and", "of", "per", "at", "a", "the"}


def singular(w):
    if w.lower() in ("oz", "lb", "gb") or len(w) <= 3 or not w.endswith("s"):
        return w
    if w.endswith("ies"):
        return w[:-3] + "y"
    if w.endswith("ces"):
        return w[:-1]
    return w[:-1]


def word_after(text, numstr, start=0):
    m = re.compile(re.escape(numstr) + r" ([A-Za-z]+)").search(text, start)
    if not m:
        return ""
    w = m.group(1)
    return "" if w.lower() in STOP else w


def label_of_choice(txt):
    m = re.match(r"^(.*? [AB])\b", txt.strip())
    return m.group(1) if m else strip_end(txt)


def which_item(txt, quantities):
    s = txt.strip()
    low = s.lower()
    if re.match(r"^(same|both equal|equal|they are equal)", low) or "same" in low.split():
        return "same"
    if low.startswith("cannot"):
        return None
    if not re.match(r"^\d", s):
        m = re.search(r"\b([AB])\b", s)
        if m:
            return 0 if m.group(1) == "A" else 1
        return None
    m = re.match(r"^(\d+(?:\.\d+)?)", s)
    v = Fraction(m.group(1))
    for i, qv in enumerate(quantities):
        if Fraction(qv) == v:
            return i
    return None


def compare_items(q):
    t = q["question"]
    ch = q["choices"]
    toks = re.findall(r"(\$?)(\d+(?:\.\d+)?)", t)
    assert len(toks) == 4, (q["id"], toks)
    price = "$" in t
    items = []
    for i in range(2):
        (f1, s1), (f2, s2) = toks[2 * i], toks[2 * i + 1]
        if price:
            assert (f1 == "$") != (f2 == "$"), (q["id"], toks)
            if f1 == "$":
                p, qty, ps, qs = F(s1), F(s2), s1, s2
            else:
                p, qty, ps, qs = F(s2), F(s1), s2, s1
            items.append(dict(top=p, bot=qty, ts=ps, bs=qs))
        else:
            items.append(dict(top=F(s1), bot=F(s2), ts=s1, bs=s2))
    # labels from the choices
    quantities = [it["bot"] if price else None for it in items]
    labels = [None, None]
    idx_of = {}
    for L, tx in ch.items():
        key = which_item(tx, [it["bot"] if price else it["bot"] for it in items] if price else [None, None])
        idx_of[L] = key
    for L, key in idx_of.items():
        if key in (0, 1) and labels[key] is None:
            labels[key] = label_of_choice(ch[L]) if not re.match(r"^\d", ch[L].strip()) else strip_end(ch[L])
    assert all(labels), (q["id"], labels, idx_of)
    # unit phrase
    if price:
        unit = singular(word_after(t, items[0]["bs"]))
        per = f"per {unit}" if unit else "for 1"
        nm = "price"
    else:
        nu = word_after(t, items[0]["ts"])
        du = word_after(t, items[0]["bs"], t.find(items[0]["ts"]))
        low = t.lower()
        if "mix" in low and "water" in low:
            per = "cups of mix per cup of water"
        elif "red" in low and "white" in low:
            per = "red per white"
        elif "teacher" in low:
            per = "students per teacher"
        else:
            nu = nu if nu else ""
            du = du if du and du.lower() != "units" else "unit of time"
            per = (f"{nu} per {singular(du)}" if nu else f"per {singular(du)}").strip()
    r = [it["top"] / it["bot"] for it in items]
    n_ = [it["top"] for it in items]
    d_ = [it["bot"] for it in items]
    lower_better = price
    steps = []
    if not price and d_[0] == d_[1]:
        steps.append(f"Both have the same second number, {fmt(d_[0])}, so compare the first numbers.")
        steps.append(f"{labels[0]} has {fmt(n_[0])} and {labels[1]} has {fmt(n_[1])}.")
        method = "same"
    elif terminating(r[0]) and terminating(r[1]):
        if price:
            steps.append(f"Find the price of one {unit if unit else 'item'} for each by dividing the price by the amount.")
        else:
            steps.append("Find the amount for 1 of each by dividing the first number by the second.")
        for i in range(2):
            if price:
                steps.append(f"{labels[i]}: {money(n_[i])} / {fmt(d_[i])} = {money(r[i])} {per}.")
            else:
                steps.append(f"{labels[i]}: {fmt(n_[i])} / {fmt(d_[i])} = {fmt(r[i])} {per}.")
        method = "unit"
    else:
        raise ValueError("fraction method not needed: " + q["id"])
    # decide winner
    if method == "same":
        vals = n_
    else:
        vals = r
    if vals[0] == vals[1]:
        win = "same"
    elif (vals[0] < vals[1]) == lower_better:
        win = 0
    else:
        win = 1
    fv = (lambda x: money(x)) if price else fmt
    if win == "same":
        if method == "same":
            steps.append(f"{fmt(n_[0])} and {fmt(n_[1])} are equal, so the two are the same.")
        else:
            steps.append(f"{fv(r[0])} and {fv(r[1])} are equal, so both are the same.")
    else:
        lo, hi = (win, 1 - win)
        if method == "same":
            steps.append(f"{fmt(n_[win])} is more than {fmt(n_[1 - win])}, so {labels[win]} is the answer.")
        else:
            cmpw = "less" if lower_better else "more"
            reason = "the lower price is the better buy" if price else "the higher rate is the greater one"
            steps.append(f"{fv(r[win])} is {cmpw} than {fv(r[1 - win])}, and {reason}, so {labels[win]} is the answer.")
    # answer
    cor = q["correctAnswer"]
    assert idx_of[cor] == win, (q["id"], idx_of[cor], win)
    steps.append(f"So the answer is: {strip_end(ch[cor])}.")
    # check
    if method == "unit":
        if price:
            check = (f"Check: multiply each price back. {fv(r[0])} x {fmt(d_[0])} = {money(n_[0])} and "
                     f"{fv(r[1])} x {fmt(d_[1])} = {money(n_[1])}.")
        else:
            check = (f"Check: multiply each rate back. {fmt(r[0])} x {fmt(d_[0])} = {fmt(n_[0])} and "
                     f"{fmt(r[1])} x {fmt(d_[1])} = {fmt(n_[1])}.")
    else:
        check = f"Check: with the same second number, the bigger first number means the bigger ratio. {fmt(n_[win])} is the bigger one." if win != "same" else "Check: the first numbers are equal, so the ratios are equal."
    # mistakes
    mist = {}
    if win != "same":
        for L, key in idx_of.items():
            if L == cor or key not in (0, 1):
                continue
            w = key
            wl = labels[w]
            if price and method == "unit":
                if n_[w] < n_[1 - w]:
                    mist[L] = (f"{wl} has the lower total price ({money(n_[w])} against {money(n_[1 - w])}), but total price does not decide. "
                               f"Per {unit if unit else 'item'} it costs {fv(r[w])} against {fv(r[1 - w])}.")
                elif d_[w] > d_[1 - w]:
                    mist[L] = (f"{wl} is the bigger package, but size does not decide. "
                               f"Per {unit if unit else 'item'} it costs {fv(r[w])} against {fv(r[1 - w])}.")
            elif not price and method == "unit":
                if n_[w] > n_[1 - w]:
                    mist[L] = (f"{wl} has the bigger first number ({fmt(n_[w])} against {fmt(n_[1 - w])}), but the first number alone does not decide. "
                               f"For 1 it is {fmt(r[w])} against {fmt(r[1 - w])}.")
    return steps, check, mist
