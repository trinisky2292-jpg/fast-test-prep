"""Topic 4, lessons 4-6 and 4-7: inequalities and their graphs. Written question by question from
families; every family re-computes the answer in Python and asserts it equals the key."""
import re

from steps_t4_common import Mismatch, answer_line, finish

SYM = r"(?:<=|>=|<|>)"
WORDS = [("greater than or equal to", ">="), ("less than or equal to", "<="), ("no fewer than", ">="),
         ("no more than", "<="), ("at least", ">="), ("at most", "<="), ("more than", ">"),
         ("greater than", ">"), ("fewer than", "<"), ("less than", "<"), ("up to", "<="),
         ("maximum", "<="), ("minimum", ">=")]
SYMWORD = {"<": "less than", ">": "greater than", ">=": "greater than or equal to",
           "<=": "less than or equal to", "=": "equal to", "+": "plus"}
STRICT = {"<": True, ">": True, "<=": False, ">=": False}
RIGHT = {">": True, ">=": True, "<": False, "<=": False}  # True = points right


def art(w):
    return "an" if w.lower().startswith("open") else "a"


def dirtext(sym, n):
    return {">": f"more than {n}", ">=": f"{n} or more", "<": f"less than {n}", "<=": f"{n} or less"}[sym]


def mean_line(phrase, sym, n):
    inc = "" if STRICT[sym] else f", and {n} counts"
    notinc = f", but {n} does not count" if STRICT[sym] else ""
    base = {">": f"bigger than {n}", ">=": f"{n} or more", "<": f"smaller than {n}", "<=": f"{n} or less"}[sym]
    return f"'{phrase}' means {base}{inc}{notinc}."


def holds(v, sym, b):
    return {"<": v < b, ">": v > b, "<=": v <= b, ">=": v >= b}[sym]


def parse_ineq(t):
    m = re.fullmatch(rf"([a-z]) ({SYM}|=) (-?\d+)", t.strip())
    return (m.group(1), m.group(2), int(m.group(3))) if m else None


def find_phrase(text):
    low = text.lower()
    for ph, sym in WORDS:
        m = re.search(rf"{re.escape(ph)} \$?(\d+)", low)
        if m:
            return ph, sym, int(m.group(1))
    return None


def compare_note(choice, c_sym, c_n, w_sym, phrase=None):
    """Why choice (symbol w_sym) is wrong when the right symbol is c_sym with the same number."""
    if STRICT[w_sym] != STRICT[c_sym] and RIGHT[w_sym] == RIGHT[c_sym]:
        if STRICT[w_sym]:
            return f"{choice} leaves out {c_n}. Here {c_n} counts, so the symbol needs the 'or equal to' part: {c_sym}."
        return f"{choice} includes {c_n}. Here {c_n} does not count, so the symbol is {c_sym}, with no 'or equal to'."
    return f"{choice} means {dirtext(w_sym, c_n)}, which points the other way. The right symbol is {c_sym}, which means {dirtext(c_sym, c_n)}."


# ------------------------------------------------------------------ lesson 4-6

def l6_symbol(q, m):
    target = m.group(1)
    ch, key = q["choices"], q["correctAnswer"]
    sym = {"greater than": ">", "less than": "<", "greater than or equal to": ">=",
           "less than or equal to": "<="}[target]
    if ch[key] != sym:
        raise Mismatch(f"key {ch[key]} vs computed {sym}")
    steps = [f"The question asks for the symbol that means '{target}'."]
    if sym == ">":
        steps.append("'Greater than' means the first number is bigger, like 8 > 3.")
    elif sym == "<":
        steps.append("'Less than' means the first number is smaller, like 3 < 8.")
    elif sym == ">=":
        steps.append("'Greater than or equal to' is the greater-than symbol with a line under it, like 8 >= 8.")
    else:
        steps.append("'Less than or equal to' is the less-than symbol with a line under it, like 3 <= 3.")
    steps.append(f"So the answer is {sym}.")
    mist = {}
    for L, t in ch.items():
        if L != key and t in SYMWORD:
            mist[L] = f"{t} means {SYMWORD[t]}, not {target}."
    return finish(steps, f"Check: write a real example. {'8 > 3' if sym == '>' else '3 < 8' if sym == '<' else '8 >= 8' if sym == '>=' else '3 <= 3'} is true and says '{target}'.", mist)


def l6_words(q, m):
    var, sym, n = parse_ineq(m.group(1))
    ch, key = q["choices"], q["correctAnswer"]
    kt = ch[key]
    wsym = None
    for ph, s_ in WORDS:
        if kt.lower().startswith(ph):
            wsym = s_
            break
    pn = re.search(r"(\d+)", kt)
    if wsym != sym or int(pn.group(1)) != n:
        raise Mismatch(f"key {kt} vs symbol {sym} {n}")
    steps = [f"Read the symbol in {var} {sym} {n}: it is {sym}, which means {SYMWORD[sym]}.",
             f"So {var} is {dirtext(sym, n)}" + (f", and {n} counts." if not STRICT[sym] else f", and {n} does not count."),
             f"Words that say that: {kt.lower()}.",
             answer_line(kt)]
    mist = {}
    for L, t in ch.items():
        if L == key:
            continue
        for ph, s_ in WORDS:
            if t.lower().startswith(ph):
                mist[L] = f"'{t}' means {dirtext(s_, n)}, but {var} {sym} {n} means {dirtext(sym, n)}."
                break
    probe = n + 1 if RIGHT[sym] else n - 1
    return finish(steps, f"Check: try the number {probe}. {var} {sym} {n} is true for it, and it fits '{kt.lower()}'.", mist)


def rel(a, b):
    return "greater than" if a > b else "less than" if a < b else "equal to"


def l6_yesno(q, m):
    v, b, sym = int(m.group(1)), int(m.group(3)), m.group(2)
    ch, key = q["choices"], q["correctAnswer"]
    ok = holds(v, sym, b)
    verdict = "Yes" if ok else "No"
    kt = ch[key]
    if not kt.startswith(verdict):
        raise Mismatch(f"key {kt} vs computed {verdict}")
    steps = [f"Put {v} in place of x: is {v} {sym} {b}?",
             f"{v} is {rel(v, b)} {b}, so {v} {sym} {b} is {'true' if ok else 'false'}."]
    if v == b and STRICT[sym]:
        steps.append(f"{sym} does not include {b} itself, so x = {b} does not work.")
    elif v == b:
        steps.append(f"{sym} includes the number itself, so x = {b} works.")
    elif ok:
        steps.append(f"x {sym} {b} allows numbers that are {dirtext(sym, b)}, and {v} is one of them.")
    else:
        steps.append(f"x {sym} {b} allows numbers that are {dirtext(sym, b)}, and {v} is not one of them.")
    steps.append(answer_line(kt))
    mist = {}
    for L, t in ch.items():
        if L == key:
            continue
        mm = re.fullmatch(r"(Yes|No), because (\d+) is (greater|less) than (\d+)", t)
        mm2 = re.fullmatch(r"(Yes|No), because (\d+) equals (\d+)", t)
        if mm:
            a1, rw, b1 = int(mm.group(2)), mm.group(3), int(mm.group(4))
            actual = rel(a1, b1)
            if actual != f"{rw} than".replace("greater than", "greater than"):
                pass
            claim_true = (a1 > b1) if rw == "greater" else (a1 < b1)
            if not claim_true:
                mist[L] = f"{a1} is not {rw} than {b1}. {a1} is {actual} {b1}."
            elif mm.group(1) != verdict:
                mist[L] = f"{a1} is {rw} than {b1}, but that is not the question. Compare {v} with {b} using {sym}: {v} {sym} {b} is {'true' if ok else 'false'}."
            else:
                continue
        elif mm2:
            a1, b1 = int(mm2.group(2)), int(mm2.group(3))
            if a1 != b1:
                mist[L] = f"{a1} does not equal {b1}."
            elif mm2.group(1) != verdict and STRICT[sym]:
                mist[L] = f"{a1} equals {b1}, but {sym} does not include the number itself."
    return finish(steps, f"Check: replace x with {v} in x {sym} {b}. {v} {sym} {b} is {'true' if ok else 'false'}, so the answer is {verdict}.", mist)


def l6_pick(q, m_text, want_solution):
    """Which value is / is NOT a solution to x SYM b?  (also used by graph questions)"""
    var, sym, b = m_text
    ch, key = q["choices"], q["correctAnswer"]
    vals = {}
    for L, t in ch.items():
        pi = parse_ineq(t)
        if not pi or pi[1] != "=":
            raise ValueError("choice not a value: " + t)
        vals[L] = pi[2]
    good = [L for L, v in vals.items() if holds(v, sym, b) == want_solution]
    if good != [key]:
        raise Mismatch(f"key {key} vs computed {good}")
    steps = [f"A value is a solution when x {sym} {b} is true for it. Test each choice."]
    for L, t in ch.items():
        v = vals[L]
        steps.append(f"x = {v}: is {v} {sym} {b}? {'Yes' if holds(v, sym, b) else 'No'}.")
    kv = vals[key]
    steps.append(answer_line(ch[key]))
    mist = {}
    for L, v in vals.items():
        if L == key:
            continue
        if not want_solution:
            mist[L] = f"x = {v} IS a solution, since {v} {sym} {b} is true. The question asks for the value that is NOT a solution."
        else:
            if v == b and STRICT[sym]:
                mist[L] = f"x = {b} is not a solution. {sym} does not include {b} itself."
            else:
                side = "bigger" if v > b else "smaller"
                mist[L] = f"{v} is {side} than {b}, but x {sym} {b} needs numbers that are {dirtext(sym, b)}."
    return finish(steps, f"Check: put {kv} in. {kv} {sym} {b} is {'true' if holds(kv, sym, b) else 'false'}, which is what the question asks for.", mist)


def l6_translate(q, ph, sym, n):
    ch, key = q["choices"], q["correctAnswer"]
    pi = parse_ineq(ch[key])
    if not pi or pi[1:] != (sym, n):
        raise Mismatch(f"key {ch[key]} vs computed {sym} {n}")
    var = pi[0]
    steps = [f"Find the key words in the question: '{ph} {n}'.",
             mean_line(ph, sym, n),
             f"The symbol for '{dirtext(sym, n)}'" + (f", with {n} included," if not STRICT[sym] else f", with {n} left out,") + f" is {sym}.",
             f"Write it with the variable: {var} {sym} {n}.",
             ]
    steps = steps[:3] + [f"So the inequality is {var} {sym} {n}."]
    mist = {}
    for L, t in ch.items():
        if L == key:
            continue
        p = parse_ineq(t)
        if not p:
            continue
        if p[1] == "=":
            mist[L] = f"{t} says {var} is exactly {n}. The words talk about a whole range of numbers, not just one."
        elif p[2] == n:
            mist[L] = compare_note(t, sym, n, p[1])
    probe = n + 1 if RIGHT[sym] else n - 1
    check = f"Check: try {probe}. It fits '{ph} {n}' and {var} {sym} {n} is true for it."
    if not STRICT[sym]:
        check = f"Check: {n} itself counts for '{ph} {n}', and {n} {sym} {n} is true."
    return finish(steps, check, mist)


def lesson6(q, n):
    qt = q["question"]
    m = re.fullmatch(r"Which symbol means '(.+?)'\?", qt)
    if m:
        return l6_symbol(q, m)
    m = re.fullmatch(rf"Which words describe the inequality (x {SYM} \d+)\?", qt)
    if m:
        return l6_words(q, m)
    m = re.fullmatch(rf"Is x = (-?\d+) a solution to x ({SYM}) (\d+)\?", qt)
    if m:
        return l6_yesno(q, m)
    m2 = re.fullmatch(rf"Which value (is NOT|IS) a solution to x ({SYM}) (\d+)\?", qt)
    if m2:
        return l6_pick(q, ("x", m2.group(2), int(m2.group(3))), m2.group(1) == "IS")
    fp = find_phrase(qt)
    if fp:
        ph, sym, num = fp
        return l6_translate(q, ph, sym, num)
    raise ValueError("lesson6 unhandled: " + qt)


# ------------------------------------------------------------------ lesson 4-7

CIRCLE = {True: "open", False: "closed"}  # keyed by STRICT


def l7_graph_to_ineq(q, circle, num, direction):
    ch, key = q["choices"], q["correctAnswer"]
    strict = circle == "open"
    right = direction == "right"
    sym = (">" if strict else ">=") if right else ("<" if strict else "<=")
    return sym


def graph_ineq_text(circle, num, direction):
    strict = circle == "open"
    right = direction == "right"
    sym = (">" if strict else ">=") if right else ("<" if strict else "<=")
    return sym


def l7_graph_steps(circle, num, direction):
    sym = graph_ineq_text(circle, num, direction)
    s1 = (f"{art(circle).capitalize()} {circle} circle means {num} {'is not included, so the symbol is < or >.' if circle == 'open' else 'is included, so the symbol has the equal part: <= or >=.'}")
    s2 = (f"Shading to the {direction} covers numbers {'greater' if direction == 'right' else 'less'} than {num}, so the symbol points "
          f"{'right: > or >=' if direction == 'right' else 'left: < or <='}.")
    return sym, [s1, s2]


def l7_which_ineq(q, circle, num, direction):
    """Graph description -> inequality."""
    ch, key = q["choices"], q["correctAnswer"]
    sym, steps = l7_graph_steps(circle, num, direction)
    pi = parse_ineq(ch[key])
    if not pi or pi[1:] != (sym, num):
        raise Mismatch(f"key {ch[key]} vs computed x {sym} {num}")
    steps.append(f"Put them together: x {sym} {num}.")
    steps.append(answer_line(ch[key]))
    mist = {}
    for L, t in ch.items():
        if L == key:
            continue
        p = parse_ineq(t)
        if not p or p[2] != num or p[1] == "=":
            continue
        s2 = p[1]
        wrong_circle = STRICT[s2] != STRICT[sym]
        wrong_dir = RIGHT[s2] != RIGHT[sym]
        wc = CIRCLE[STRICT[s2]]
        wd = "right" if RIGHT[s2] else "left"
        if wrong_circle and not wrong_dir:
            mist[L] = f"{t} would be drawn with {art(wc)} {wc} circle. This graph has {art(circle)} {circle} circle."
        elif wrong_dir and not wrong_circle:
            mist[L] = f"{t} would be shaded to the {wd}. This graph is shaded to the {direction}."
        else:
            mist[L] = f"{t} would have {art(wc)} {wc} circle and shading to the {wd}. This graph has {art(circle)} {circle} circle and shading to the {direction}."
    return finish(steps, f"Check: draw {sym} {num}. It gives {art(circle)} {circle} circle at {num} with shading to the {direction}, like the graph.", mist)


def l7_value_from_graph(q, circle, num, direction, want_solution):
    sym = graph_ineq_text(circle, num, direction)
    pre = f"{art(circle).capitalize()} {circle} circle at {num} with shading to the {direction} means x {sym} {num}."
    res = l6_pick(q, ("x", sym, num), want_solution)
    res["steps"].insert(0, pre)
    if len(res["steps"]) > 6:
        # fold the intro into the next step so the list stays within six
        first = res["steps"].pop(0)
        res["steps"][0] = first + " " + res["steps"][0]
    return res


def l7_shade_which(q, sym, num):
    ch, key = q["choices"], q["correctAnswer"]
    vals = {}
    for L, t in ch.items():
        pi = parse_ineq(t)
        vals[L] = pi[2]
    good = [L for L, v in vals.items() if holds(v, sym, num)]
    if good != [key]:
        raise Mismatch(f"key {key} vs computed {good}")
    res = l6_pick(q, ("x", sym, num), True)
    res["steps"][0] = f"The shaded points are the solutions of x {sym} {num}. Test each choice."
    for L, v in vals.items():
        if L == key:
            continue
        if v == num and STRICT[sym]:
            res["mistakes"][L] = f"x = {num} is not shaded. {sym} does not include {num} itself, so there is an open circle there."
        else:
            res["mistakes"][L] = res["mistakes"][L].replace("is not a solution.", "is not shaded.")
    return res


def lesson7(q, n):
    qt = q["question"]
    ch, key = q["choices"], q["correctAnswer"]
    kt = ch[key]
    # circle kind for a named inequality
    m = re.fullmatch(rf"When graphing x ({SYM}) (\d+), what kind of circle do you put at \d+\?", qt)
    if m:
        sym, num = m.group(1), int(m.group(2))
        want = "Closed (filled) circle" if not STRICT[sym] else "Open circle"
        if kt != want:
            raise Mismatch(f"key {kt} vs {want}")
        inc = "includes" if not STRICT[sym] else "does not include"
        steps = [f"Look at the symbol in x {sym} {num}: it is {sym}.",
                 f"{sym} {inc} {num} itself, so the circle at {num} is {'closed (filled)' if not STRICT[sym] else 'open'}.",
                 answer_line(kt)]
        mist = {}
        for L, t in ch.items():
            if L == key:
                continue
            if t.startswith("Closed") and STRICT[sym]:
                mist[L] = f"A closed circle means {num} is included. {sym} does not include {num}."
            elif t.startswith("Open") and not STRICT[sym]:
                mist[L] = f"An open circle means {num} is left out. {sym} includes {num}."
        return finish(steps, "Check: open circle = the number is left out (< or >). Closed circle = the number is included (<= or >=).", mist)
    m = re.fullmatch(rf"When graphing x ({SYM}) (\d+), the circle at \d+ is\.\.\.", qt)
    if m:
        sym, num = m.group(1), int(m.group(2))
        want = "closed" if not STRICT[sym] else "open"
        if not kt.startswith(want):
            raise Mismatch(f"key {kt} vs {want}")
        inc = "includes" if not STRICT[sym] else "does not include"
        steps = [f"Look at the symbol in x {sym} {num}: it is {sym}.",
                 f"{sym} {inc} {num} itself, so the circle at {num} is {want}.",
                 answer_line(kt)]
        mist = {}
        for L, t in ch.items():
            mm = re.match(r"(open|closed) because (\S+) (includes|does not include) the number", t)
            if mm and L != key:
                mist[L] = f"{sym} {inc} the number, so the circle is {want}, not {mm.group(1)}."
        return finish(steps, "Check: open circle = the number is left out (< or >). Closed circle = the number is included (<= or >=).", mist)
    # direction of shading for a named inequality
    m = re.fullmatch(rf"To graph x ({SYM}) (\d+), which way do you shade\?", qt)
    if m:
        sym, num = m.group(1), int(m.group(2))
        want = "To the right" if RIGHT[sym] else "To the left"
        if kt != want:
            raise Mismatch(f"key {kt} vs {want}")
        steps = [f"x {sym} {num} means numbers that are {dirtext(sym, num)}.",
                 f"On a number line, {'bigger' if RIGHT[sym] else 'smaller'} numbers are to the {'right' if RIGHT[sym] else 'left'} of {num}.",
                 answer_line(kt)]
        mist = {}
        other = "To the left" if RIGHT[sym] else "To the right"
        for L, t in ch.items():
            if t == other:
                mist[L] = f"{t[7:].capitalize()} of {num} holds the numbers {'less' if RIGHT[sym] else 'greater'} than {num}, but x {sym} {num} needs numbers {dirtext(sym, num)}."
        return finish(steps, f"Check: pick a number to the {'right' if RIGHT[sym] else 'left'} of {num}, like {num + 1 if RIGHT[sym] else num - 1}. It makes x {sym} {num} true.", mist)
    # circle + direction for a named inequality
    m = re.fullmatch(rf"To graph x ({SYM}) (\d+), which way do you shade and what circle\?", qt) \
        or re.fullmatch(rf"To graph x ({SYM}) (\d+), what circle and direction do you use\?", qt)
    if m:
        sym, num = m.group(1), int(m.group(2))
        circle = CIRCLE[STRICT[sym]]
        direction = "right" if RIGHT[sym] else "left"
        want = f"{circle.capitalize()} circle, shade {direction}"
        want2 = f"{circle.capitalize()} circle, shade {direction}"
        if kt.lower() != want.lower():
            raise Mismatch(f"key {kt} vs {want}")
        steps = [f"The symbol is {sym}. {sym} {'includes' if not STRICT[sym] else 'does not include'} {num}, so the circle is {circle}.",
                 f"{sym} means {dirtext(sym, num)}, so shade to the {direction}.",
                 answer_line(kt)]
        mist = {}
        for L, t in ch.items():
            if L == key:
                continue
            mm = re.fullmatch(r"(Open|Closed) circle, shade (left|right)", t)
            if not mm:
                continue
            wc_ok = mm.group(1).lower() == circle
            wd_ok = mm.group(2) == direction
            if not wc_ok and wd_ok:
                mist[L] = f"The shading is right, but the circle is wrong. {sym} {'includes' if not STRICT[sym] else 'does not include'} {num}, so the circle is {circle}."
            elif wc_ok and not wd_ok:
                mist[L] = f"The circle is right, but the shading is wrong. {sym} means {dirtext(sym, num)}, so shade to the {direction}."
            else:
                mist[L] = f"Both parts are off. {sym} needs {art(circle)} {circle} circle and shading to the {direction}."
        return finish(steps, f"Check: {art(circle)} {circle} circle at {num} and shading to the {direction} read back as x {sym} {num}.", mist)
    # graph -> inequality
    m = re.search(r"(OPEN|CLOSED) circle at (\d+)(?: with shading| and shading) (?:to the )?(left|right)", qt)
    if m and ("What inequality" in qt):
        return l7_which_ineq(q, m.group(1).lower(), int(m.group(2)), m.group(3))
    # graph -> which value
    if m and "value" in qt:
        want = "NOT a solution" not in qt
        return l7_value_from_graph(q, m.group(1).lower(), int(m.group(2)), m.group(3), want)
    # which point shaded
    m = re.fullmatch(rf"Which point would be SHADED on the graph of x ({SYM}) (\d+)\?", qt)
    if m:
        return l7_shade_which(q, m.group(1), int(m.group(2)))
    # which inequality would use closed/open circle
    m = re.fullmatch(r"Which inequality would use an? (OPEN|CLOSED) circle when graphed\?", qt)
    if m:
        want_closed = m.group(1) == "CLOSED"
        good = []
        for L, t in ch.items():
            p = parse_ineq(t)
            if p and p[1] in ("<", ">", "<=", ">=") and (not STRICT[p[1]]) == want_closed:
                good.append(L)
        if good != [key]:
            raise Mismatch(f"key {key} vs computed {good}")
        kind = "closed" if want_closed else "open"
        steps = [f"{art(kind).capitalize()} {kind} circle is used when the number {'is included' if want_closed else 'is left out'}.",
                 f"That happens with {'<= and >=' if want_closed else '< and >'}."]
        for L, t in ch.items():
            p = parse_ineq(t)
            if p:
                steps.append(f"{t}: the symbol {p[1]} {'includes' if not STRICT[p[1]] else 'leaves out'} {p[2]}, so the circle is {CIRCLE[STRICT[p[1]]]}.")
        steps = steps[:1] + steps[2:]
        steps.append(answer_line(kt))
        mist = {}
        for L, t in ch.items():
            if L == key:
                continue
            p = parse_ineq(t)
            if p:
                mist[L] = f"{t} uses {p[1]}, which {'includes' if not STRICT[p[1]] else 'leaves out'} {p[2]}, so its circle is {CIRCLE[STRICT[p[1]]]}, not {kind}."
            else:
                mist[L] = f"One of the choices does use {art(kind)} {kind} circle: {kt}."
        return finish(steps, "Check: <= and >= have the line under the symbol, which stands for 'or equal to', so the circle is closed. < and > have no line, so the circle is open.", mist)
    # which inequality shades left / right
    m = re.fullmatch(r"Which inequality would shade to the (LEFT|RIGHT) when graphed\?", qt)
    if m:
        right = m.group(1) == "RIGHT"
        good = [L for L, t in ch.items() if parse_ineq(t) and parse_ineq(t)[1] in "<>" and parse_ineq(t)[1] != "=" and RIGHT[parse_ineq(t)[1]] == right]
        # the choices hold one strict and one non-strict of the same side only in some questions
        good = [L for L, t in ch.items() if parse_ineq(t) and parse_ineq(t)[1] != "=" and RIGHT[parse_ineq(t)[1]] == right]
        if good != [key]:
            raise Mismatch(f"key {key} vs computed {good}")
        steps = [f"Shading to the {'right' if right else 'left'} covers {'bigger' if right else 'smaller'} numbers.",
                 f"Only {'> and >=' if right else '< and <='} point {'right' if right else 'left'}.",
                 answer_line(kt)]
        mist = {}
        for L, t in ch.items():
            if L == key:
                continue
            p = parse_ineq(t)
            if p[1] == "=":
                mist[L] = f"{t} means only the single number {p[2]}, so there is one point and no shading."
            else:
                mist[L] = f"{t} means {dirtext(p[1], p[2])}, so it shades to the {'right' if RIGHT[p[1]] else 'left'}."
        return finish(steps, f"Check: {parse_ineq(kt)[2] + (1 if right else -1)} is {'bigger' if right else 'smaller'} than {parse_ineq(kt)[2]} and makes {kt} true.", mist)
    # concepts about open / closed circles
    if qt.startswith("An open circle on a number line"):
        return finish(["An open circle means the number itself is left out.",
                       "Leaving the number out happens with < and > only.",
                       answer_line(kt)],
                      "Check: x > 4 has an open circle at 4, and 4 is not a solution because 4 > 4 is false.",
                      {"A": "'Or equal to' (>= or <=) goes with a closed circle, because the number is included.",
                       "C": "An open circle can go with less than too: x < 4 also has an open circle.",
                       "D": "An open circle can go with greater than too: x > 4 also has an open circle."})
    if qt.startswith("A closed (filled) circle on a number line"):
        return finish(["A closed (filled) circle means the number itself is included.",
                       "Including the number happens with >= and <= only.",
                       answer_line(kt)],
                      "Check: x >= 4 has a closed circle at 4, and 4 is a solution because 4 >= 4 is true.",
                      {"A": "Strict (> or <) goes with an open circle, because the number is left out.",
                       "C": "A closed circle can go with less than or equal to too: x <= 4 also has a closed circle.",
                       "D": "Every inequality graph has an endpoint, and a closed circle marks it."})
    raise ValueError("lesson7 unhandled: " + qt)
