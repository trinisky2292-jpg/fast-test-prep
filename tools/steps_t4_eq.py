"""Topic 4, lessons 4-1 to 4-5: equations. A program parses each question, writes the steps,
and asserts that its own answer equals the keyed choice."""
import re
from fractions import Fraction as F
from math import gcd

from steps_t4_common import (answer_line, Mismatch, tokval, places, fmt, fmt_free, fmt_frac, close_to_tok, ev,
                             finish)

NUM = r"[\d./]+"
VERB = {"add": "adding", "subtract": "subtracting", "multiply": "multiplying", "divide": "dividing"}
INV = {"add": "subtract", "subtract": "add", "multiply": "divide", "divide": "multiply"}


# ------------------------------------------------------------------ parsing equations

def parse_side(s):
    s = s.strip()
    m = re.fullmatch(r"([a-z]) \+ ([a-z])", s)
    if m and m.group(1) == m.group(2):
        return {"kind": "xx", "var": m.group(1)}
    m = re.fullmatch(r"(\d+)([a-z]) ([+-]) (\d+)", s)
    if m:
        return {"kind": "two", "var": m.group(2), "atok": m.group(1), "sign": m.group(3), "btok": m.group(4)}
    m = re.fullmatch(rf"([a-z]) \+ ({NUM})", s)
    if m:
        return {"kind": "add", "var": m.group(1), "ctok": m.group(2)}
    m = re.fullmatch(rf"([a-z]) - ({NUM})", s)
    if m:
        return {"kind": "sub", "var": m.group(1), "ctok": m.group(2)}
    m = re.fullmatch(rf"({NUM}) - ([a-z])", s)
    if m:
        return {"kind": "rsub", "var": m.group(2), "ctok": m.group(1)}
    m = re.fullmatch(r"([a-z]) / (\d+)", s)
    if m:
        return {"kind": "div", "var": m.group(1), "ctok": m.group(2)}
    m = re.fullmatch(r"\((\d+/\d+)\)([a-z])", s)
    if m:
        return {"kind": "mul", "var": m.group(2), "atok": m.group(1)}
    m = re.fullmatch(r"(\d[\d.]*)([a-z])", s)
    if m:
        return {"kind": "mul", "var": m.group(2), "atok": m.group(1)}
    return None


def parse_eq(text):
    left, right = [t.strip() for t in text.split(" = ")]
    side, num = (left, right) if re.search(r"[a-z]", left) else (right, left)
    if re.search(r"[a-z]", num):
        raise ValueError("variable on both sides: " + text)
    d = parse_side(side)
    if d is None:
        raise ValueError("cannot parse " + text)
    d["rtok"] = num
    d["text"] = text
    d["rv"] = tokval(num)
    for k in ("atok", "ctok", "btok"):
        if k in d:
            d[k[0] + "v"] = tokval(d[k])
    return d


def solution(e):
    k, r = e["kind"], e["rv"]
    if k == "add":
        return r - e["cv"]
    if k == "sub":
        return r + e["cv"]
    if k == "mul":
        return r / e["av"]
    if k == "div":
        return r * e["cv"]
    if k == "rsub":
        return e["cv"] - r
    if k == "xx":
        return r / 2
    if k == "two":
        b = e["bv"] if e["sign"] == "+" else -e["bv"]
        return (r - b) / e["av"]
    raise ValueError(k)


def lhs_value(e, v):
    k = e["kind"]
    if k == "add":
        return v + e["cv"]
    if k == "sub":
        return v - e["cv"]
    if k == "mul":
        return e["av"] * v
    if k == "div":
        return v / e["cv"]
    if k == "rsub":
        return e["cv"] - v
    if k == "xx":
        return v + v
    b = e["bv"] if e["sign"] == "+" else -e["bv"]
    return e["av"] * v + b


def keytok(text):
    m = re.search(r"=\s*(-?[\d./]+)\s*$", text)
    return m.group(1) if m else None


class Fmt:
    """Prints results in the same style as the question's own numbers."""

    def __init__(self, tokens, key):
        self.key = key
        self.kv = tokval(key) if key else None
        self.frac = any("/" in t for t in tokens)
        self.p = max([places(t) for t in tokens] + [places(key or "")])

    def __call__(self, v):
        v = F(v)
        if self.key and v == self.kv:
            return self.key
        if self.frac:
            return fmt_frac(v)
        if self.p:
            s = fmt_free(v, self.p) if (v * 10 ** self.p).denominator == 1 else fmt_free(v, 3)
            if s is not None and places(s) < self.p and (v * 10 ** self.p).denominator == 1:
                s = fmt(v, self.p)
            return s if s is not None else str(round(float(v), 2))
        s = fmt_free(v, 3)
        return s if s is not None else str(round(float(v), 2))


def val_of_choice(text):
    t = keytok(text)
    return t


# ------------------------------------------------------------------ wrong-answer models

def wrong_models(e, R):
    """Return list of (candidate value, sentence template with {t}) for the typical slips."""
    k = e["kind"]
    r = e["rv"]
    out = []
    v = e["var"]
    if k == "add":
        c, ct, rt = e["cv"], e["ctok"], e["rtok"]
        out += [(r + c, f"{{t}} comes from adding {rt} + {ct}. The equation adds {ct} to {v}, so undo it by subtracting."),
                (c, f"{{t}} is just the {ct} from the equation. Subtract {ct} from {rt} to find {v}."),
                (r, f"{{t}} is the number on the right side. Subtract {ct} from it to find {v}."),
                (r * c, f"{{t}} comes from multiplying {rt} x {ct}. Subtract {ct} instead.")]
    elif k == "sub":
        c, ct, rt = e["cv"], e["ctok"], e["rtok"]
        out += [(r - c, f"{{t}} comes from subtracting {rt} - {ct}. The equation subtracts {ct} from {v}, so undo it by adding."),
                (abs(r - c), f"{{t}} comes from subtracting the numbers {ct} and {rt} instead of adding them. Undo the subtraction by adding {ct}."),
                (c, f"{{t}} is just the {ct} from the equation. Add {ct} to {rt} to find {v}."),
                (r, f"{{t}} is the number on the right side. Add {ct} to it to find {v}."),
                (r * c, f"{{t}} comes from multiplying {rt} x {ct}. Add {ct} instead.")]
    elif k == "mul":
        a, at, rt = e["av"], e["atok"], e["rtok"]
        if "/" in at:
            p, q = a.numerator, a.denominator
            flip = f"{q}/{p}" if p > 1 else f"{q}"
            out += [(r * a, f"{{t}} comes from multiplying {rt} x {at}. To undo multiplying by {at}, multiply by {flip}."),
                    (r + a, f"{{t}} comes from adding {rt} + {at}. Undo multiplying by {at} by multiplying by {flip}."),
                    (r + q, f"{{t}} comes from adding {rt} + {q}. Undo multiplying by {at} by multiplying by {flip}, not by adding."),
                    (r * p, f"{{t}} comes from multiplying {rt} x {p}, the top number only. Multiply by {flip}."),
                    (r * q, f"{{t}} comes from multiplying {rt} x {q} but forgetting to divide by {p}. Multiply by {flip}.")]
        else:
            out += [(r - a, f"{{t}} comes from subtracting {rt} - {at}. The equation multiplies {v} by {at}, so undo it by dividing."),
                    (r + a, f"{{t}} comes from adding {rt} + {at}. The equation multiplies {v} by {at}, so undo it by dividing."),
                    (r * a, f"{{t}} comes from multiplying {rt} x {at}. Undo multiplying by dividing instead."),
                    (a / r, f"{{t}} comes from dividing {at} / {rt}, the wrong way round. Divide {rt} by {at}.")]
    elif k == "div":
        c, ct, rt = e["cv"], e["ctok"], e["rtok"]
        out += [(r + c, f"{{t}} comes from adding {rt} + {ct}. The equation divides {v} by {ct}, so undo it by multiplying."),
                (r - c, f"{{t}} comes from subtracting {rt} - {ct}. The equation divides {v} by {ct}, so undo it by multiplying."),
                (r / c, f"{{t}} comes from dividing {rt} / {ct}. Undo dividing by multiplying instead."),
                (c / r if r else None, f"{{t}} comes from dividing {ct} / {rt}. To undo dividing by {ct}, multiply {rt} x {ct}.")]
    elif k == "rsub":
        c, ct, rt = e["cv"], e["ctok"], e["rtok"]
        out += [(c + r, f"{{t}} comes from adding {ct} + {rt}. Take the leftover away from the whole: {ct} - {rt}.")]
    elif k == "two":
        a, b, at, bt, rt = e["av"], e["bv"], e["atok"], e["btok"], e["rtok"]
        plus = e["sign"] == "+"
        first = r - b if plus else r + b
        wrong_first = r + b if plus else r - b
        w1, w2 = ("subtracting", "adding") if plus else ("adding", "subtracting")
        out += [(first, f"{{t}} stops after {w1} {bt}. {v} is still multiplied by {at}, so divide {first} by {at} as well."),
                (wrong_first / a, f"{{t}} comes from {w2} {bt} instead of {w1} it, then dividing by {at}. Undo the {'+' if plus else '-'} {bt} first."),
                (wrong_first, f"{{t}} comes from {w2} {bt} instead of {w1} it. Undo the {'+' if plus else '-'} {bt}, then divide by {at}."),
                (r / a, f"{{t}} comes from dividing {rt} by {at} and ignoring the {'+' if plus else '-'} {bt}. Undo the {'+' if plus else '-'} {bt} first."),
                (first * a, f"{{t}} comes from multiplying by {at} instead of dividing. Divide {first} by {at}.")]
    return [(c_, s) for c_, s in out if c_ is not None]


def notes_for(q, e, R, skip_equal_to=None):
    """mistakes dict for a 'x = value' style question."""
    mist = {}
    models = wrong_models(e, R)
    for L, text in q["choices"].items():
        if L == q["correctAnswer"]:
            continue
        t = keytok(text)
        if t is None:
            continue
        for cand, tmpl in models:
            if close_to_tok(cand, t):
                mist[L] = tmpl.format(t=t) if t != text else tmpl.format(t=t)
                break
    return mist


# ------------------------------------------------------------------ solving steps

def frac_parts(tok):
    n, d = tok.split("/")
    return int(n), int(d)


def solve_steps(e, key, R):
    """Return (steps, check, answer value)."""
    k, v = e["kind"], e["var"]
    ans = solution(e)
    rt = e["rtok"]
    steps = []
    if k in ("add", "sub"):
        ct = e["ctok"]
        op_first = "subtract" if k == "add" else "add"
        if k == "add":
            steps.append(f"{ct} is added to {v}. To undo it, subtract {ct} from both sides.")
        else:
            steps.append(f"{ct} is taken away from {v}. To undo it, add {ct} to both sides.")
        sym = "-" if k == "add" else "+"
        calc_r = rt
        if "/" in ct:
            n, d = frac_parts(ct)
            if "/" not in rt:  # whole number on the right
                rn = int(rt) * d
                steps.append(f"Write {rt} as {rn}/{d} so the bottoms match.")
                calc_r = f"{rn}/{d}"
            rn, rd = frac_parts(calc_r)
            assert rd == d, (calc_r, ct)
            num = rn - n if sym == "-" else rn + n
            line = f"{calc_r} {sym} {ct} = {num}/{d}"
            red = F(num, d)
            unred = f"{num}/{d}"
            if key == unred:
                pass
            elif key == fmt_frac(red) and red != 0 and gcd(num, d) > 1:
                line += f", and {num}/{d} = {key}"
            elif key == fmt_frac(red):
                pass
            else:
                raise Mismatch(f"fraction form {unred} vs key {key}")
            steps.append(line + ".")
        else:
            pc, pr = places(ct), places(rt)
            if pc > pr:
                padded = fmt(e["rv"], pc)
                steps.append(f"Write {rt} as {padded} so the decimal places line up.")
                calc_r = padded
            steps.append(f"{calc_r} {sym} {ct} = {R(ans)}.")
        steps.append(f"So {v} = {R(ans)}.")
        sign_back = "+" if k == "add" else "-"
        check = f"Check: put {R(ans)} back in. {R(ans)} {sign_back} {ct} = {rt}, which matches the equation."
    elif k == "mul":
        at = e["atok"]
        a = e["av"]
        if "/" in at:
            p, q = a.numerator, a.denominator
            if p == 1:
                steps.append(f"{v} is multiplied by {at}, which is the same as dividing by {q}. To undo it, multiply both sides by {q}.")
                steps.append(f"{rt} x {q} = {R(ans)}.")
            else:
                steps.append(f"{v} is multiplied by {at}. To undo it, multiply both sides by the flip of {at}, which is {q}/{p}.")
                top = int(rt) * q
                steps.append(f"{rt} x {q}/{p} = {top}/{p} = {R(ans)}.")
            steps.append(f"So {v} = {R(ans)}.")
            check = f"Check: put {R(ans)} back in. {at} of {R(ans)} is {rt}, which matches the equation."
            assert a * ans == e["rv"]
        else:
            steps.append(f"{v} is multiplied by {at}. To undo it, divide both sides by {at}.")
            if places(at):
                pw = places(at)
                big_r = fmt(e["rv"] * 10 ** pw)
                big_a = fmt(a * 10 ** pw)
                steps.append(f"Think of {rt} / {at} as {big_r} / {big_a}, which is easier. {big_r} / {big_a} = {R(ans)}.")
            else:
                steps.append(f"{rt} / {at} = {R(ans)}.")
            steps.append(f"So {v} = {R(ans)}.")
            check = f"Check: put {R(ans)} back in. {at} x {R(ans)} = {rt}, which matches the equation."
            assert a * ans == e["rv"]
    elif k == "div":
        ct = e["ctok"]
        steps.append(f"{v} is divided by {ct}. To undo it, multiply both sides by {ct}.")
        steps.append(f"{rt} x {ct} = {R(ans)}.")
        steps.append(f"So {v} = {R(ans)}.")
        check = f"Check: put {R(ans)} back in. {R(ans)} / {ct} = {rt}, which matches the equation."
    elif k == "rsub":
        ct = e["ctok"]
        steps.append(f"{ct} take away {v} leaves {rt}, so {v} is the part that was taken away.")
        steps.append(f"Subtract the part that is left from the whole: {v} = {ct} - {rt}.")
        steps.append(f"{ct} - {rt} = {R(ans)}.")
        steps.append(f"So {v} = {R(ans)}.")
        check = f"Check: put {R(ans)} back in. {ct} - {R(ans)} = {rt}, which matches the equation."
    else:
        raise ValueError(k)
    assert lhs_value(e, ans) == e["rv"]
    return steps, check, ans


def solve_question(q, eqtext, final_sentence=None):
    e = parse_eq(eqtext)
    kt = keytok(q["choices"][q["correctAnswer"]])
    ans = solution(e)
    if kt is None or tokval(kt) != ans:
        raise Mismatch(f"key {q['choices'][q['correctAnswer']]} vs computed {ans}")
    toks = [e.get("atok", ""), e.get("ctok", ""), e["rtok"]]
    R = Fmt([t for t in toks if t], kt)
    steps, check, _ = solve_steps(e, kt, R)
    if final_sentence:
        steps[-1] = steps[-1] + " " + final_sentence.format(a=R(ans))
    mist = notes_for(q, e, R)
    return finish(steps, check, mist), e, R


def extract_solve(q):
    m = re.search(r"Solve (.+?)(?: for | using | \(|$)", q["question"])
    if not m:
        return None
    return m.group(1).rstrip(".")


# ------------------------------------------------------------------ lesson 4-1

def sub_text(e, val, vt):
    """('2 x 4 + 3', value) text with the number in place of the variable."""
    k = e["kind"]
    if k == "add":
        return f"{vt} + {e['ctok']}"
    if k == "sub":
        return f"{vt} - {e['ctok']}"
    if k == "mul":
        return f"{e['atok']} x {vt}" if "/" not in e["atok"] else f"{e['atok']} x {vt}"
    if k == "div":
        return f"{vt} / {e['ctok']}"
    if k == "rsub":
        return f"{e['ctok']} - {vt}"
    if k == "xx":
        return f"{vt} + {vt}"
    return f"{e['atok']} x {vt} {e['sign']} {e['btok']}"


def trial_lines(e, vt):
    """Lines showing the value put into the equation. Returns (line, value)."""
    val = tokval(vt)
    expr = sub_text(e, val, vt)
    res = lhs_value(e, val)
    rs = fmt_free(res, 2)
    if rs is None:
        rs = "about " + str(round(float(res), 2))
    if e["kind"] == "two":
        prod = e["av"] * val
        mid = f"{e['atok']} x {vt} = {fmt_free(prod)}"
        line = f"{expr} = {fmt_free(prod)} {e['sign']} {e['btok']} = {rs}"
    else:
        line = f"{expr} = {rs}"
    return line, res


def lesson1(q, n):
    qt = q["question"]
    ch = q["choices"]
    key = q["correctAnswer"]
    kt = ch[key]
    # --- concept questions by hand
    if n in (1, 11, 18):
        want_eq = "NOT" not in qt
        rows = []
        for L, t in ch.items():
            has = "=" in t
            rows.append((L, t, has))
        correct = [t for L, t, h in rows if h == want_eq]
        assert len(correct) == 1 and correct[0] == kt, (qt, correct)
        steps = ["An equation says two things are equal, so it must have an equals sign (=).",
                 "A thing with no equals sign is only an expression."]
        for L, t, h in rows:
            steps.append(f"{t}: " + ("has an equals sign." if h else "has no equals sign."))
        if want_eq:
            steps = steps[:2] + [f"Only {kt} has an equals sign, so it is the equation."]
        else:
            steps = steps[:2] + [f"Only {kt} has no equals sign, so it is not an equation."]
        steps.append(answer_line(kt))
        mist = {}
        for L, t, h in rows:
            if L == key:
                continue
            if want_eq:
                mist[L] = f"{t} has no equals sign, so it is an expression, not an equation."
            else:
                mist[L] = f"{t} has an equals sign, so it IS an equation."
        return finish(steps, "Check: look for the = sign. An equation always has one.", mist)
    if n == 15:
        return finish(["An equation says two things are equal.", "The symbol that says 'equal' is the equals sign (=).",
                       "So the answer is an equals sign =."],
                      "Check: 2 + 3 = 5 is an equation, and it has an equals sign.",
                      {"A": "A plus sign adds numbers. An equation does not need one: 5x = 20 has no plus sign.",
                       "C": "An equation can have no variable letter, like 3 = 3, so a letter is not required.",
                       "D": "A minus sign is not required. 2x = 8 is an equation with no minus sign."})
    if n == 7:
        return finish(["A solution is a value you put in for the variable.",
                       "When you put it in, the left side and the right side must be equal.",
                       "So a solution makes both sides equal."],
                      "Check: x = 4 is a solution of x + 1 = 5 because 4 + 1 = 5, so both sides are equal.",
                      {"A": "If one side is bigger, the two sides are not equal, so the value is not a solution.",
                       "D": "A solution can be a fraction or a decimal. Whole numbers are not required."})
    if n == 30:
        return finish(["A solution is a value that is put in place of the variable.",
                       "After putting it in, the equation must be a true statement.",
                       "A true equation has the same value on both sides.",
                       answer_line(kt)],
                      "Check: x = 3 in x + 2 = 5 gives 3 + 2 = 5, which is true, so 3 is a solution.",
                      {"A": "A solution is a value for the variable, so the variable is still in the equation.",
                       "C": "A true equation has equal sides. A larger left side would make it false."})
    if n == 39:
        e = parse_eq("x + 3 = 10")
        assert solution(e) == 7
        return finish(["Find the value that works: subtract 3 from both sides, 10 - 3 = 7.",
                       "Test x = 7: 7 + 3 = 10. That is true, so x = 7 is a solution.",
                       "Test x = 13: 13 + 3 = 16, not 10. Test x = 3: 3 + 3 = 6, not 10.",
                       "So the true statement is: x = 7 makes it true."],
                      "Check: 7 + 3 = 10, so x = 7 makes the equation true.",
                      {"A": "The equation does have a solution: x = 7 works because 7 + 3 = 10.",
                       "B": "13 comes from adding 10 + 3. Check it: 13 + 3 = 16, not 10.",
                       "C": "3 is just the number in the equation. Check it: 3 + 3 = 6, not 10."})
    # --- is x = v a solution?  (also 'Marcus says ...')
    m = re.search(r"([a-z]) = (-?[\d.]+) (?:is )?a solution to ([^?]+?)[?.]", qt)
    if m and re.match(r"(Is|\w+ says)", qt):
        var, vt, eqtext = m.group(1), m.group(2), m.group(3)
        if qt.startswith("Is "):
            pass
        e = parse_eq(eqtext)
        val = tokval(vt)
        res = lhs_value(e, val)
        ok = res == e["rv"]
        verdict = "Yes" if ok else "No"
        if not kt.startswith(verdict):
            raise Mismatch(f"key {kt} vs computed {verdict}")
        line, _ = trial_lines(e, vt)
        steps = [f"Put {vt} in place of {var} in {eqtext}.", line + "."]
        rtxt = fmt_free(res, 2)
        if ok:
            steps.append(f"The left side is {rtxt} and the right side is {e['rtok']}. They are equal.")
        else:
            steps.append(f"The left side is {rtxt} but the right side is {e['rtok']}. They are not equal.")
        steps.append(answer_line(kt))
        right_expr = sub_text(e, val, vt)
        mist = {}
        for L, t in ch.items():
            if L == key:
                continue
            mm = re.fullmatch(r"(Yes|No), because (.+) = (-?[\d.]+)", t)
            if not mm:
                continue
            vd, ex, cl = mm.groups()
            try:
                act = ev(ex)
            except Exception:
                continue
            if act != tokval(cl):
                mist[L] = f"{ex} is {fmt_free(act, 2)}, not {cl}. Work that out again."
            elif ex != right_expr and act != res:
                mist[L] = f"{ex} is not the left side of the equation. Put {vt} where {var} is: {right_expr}."
            elif ex == right_expr and vd != verdict:
                mist[L] = f"The sum {ex} = {cl} is right, but compare {cl} with {e['rtok']}: they are " + ("equal." if ok else "not equal.")
        chk = (f"Check: {line}, and the right side is {e['rtok']}, so the two sides match." if ok
               else f"Check: {line}, but the right side is {e['rtok']}, so the two sides do not match.")
        return finish(steps, chk, mist)
    # --- which equation has x = v as solution
    m = re.search(r"Which equation has ([a-z]) = (-?\d+) as (?:its|a) solution", qt)
    if m:
        var, vt = m.groups()
        val = tokval(vt)
        steps = [f"Put {vt} in place of {var} in each equation and see which is true."]
        good = None
        for L, t in ch.items():
            e = parse_eq(t)
            line, res = trial_lines(e, vt)
            tr = res == e["rv"]
            steps.append(f"{t}: {line}. " + ("True." if tr else f"Not {e['rtok']}, so false."))
            if tr:
                assert good is None, "two equations work"
                good = L
        if good != key:
            raise Mismatch(f"key {key} vs computed {good}")
        steps = steps[:1] + steps[1:]
        steps.append(answer_line(kt))
        return finish(steps, f"Check: put {vt} into {kt} again and see that both sides match.", {})
    # --- which value is NOT a solution
    m = re.search(r"Which value of ([a-z]) is NOT a solution to (.+?)\?", qt)
    if m:
        var, eqtext = m.groups()
        e = parse_eq(eqtext)
        sol = solution(e)
        vt = keytok(kt)
        if lhs_value(e, tokval(vt)) == e["rv"]:
            raise Mismatch("keyed value is a solution")
        line, res = trial_lines(e, vt)
        fop, back = ("-", "+") if e["kind"] == "add" else ("+", "-")
        steps = [f"Find the value that works: {e['rtok']} {fop} {e['ctok']} = {fmt_free(sol)}, so {var} = {fmt_free(sol)} is the only solution.",
                 f"Test {var} = {vt}: {line}.",
                 f"{fmt_free(res, 2)} is not {e['rtok']}, so {var} = {vt} is NOT a solution.",
                 answer_line(kt)]
        mist = {}
        for L, t in ch.items():
            tv = keytok(t) if L != key else None
            if tv is not None and tokval(tv) == sol:
                mist[L] = f"{var} = {tv} makes the equation true, so it IS a solution. The question asks for the value that is NOT a solution."
        return finish(steps, f"Check: {fmt_free(sol)} {back} {e['ctok']} = {e['rtok']}, so {var} = {fmt_free(sol)} is the only solution.", mist)
    # --- x + x = 12
    if "x + x = 12" in qt:
        steps = ["x + x means 2 x x, so the equation is 2x = 12.",
                 "Divide both sides by 2: 12 / 2 = 6.",
                 "Test x = 6: 6 + 6 = 12, which is true.",
                 answer_line(kt)]
        assert tokval(keytok(kt)) == 6
        return finish(steps, "Check: 6 + 6 = 12, so both sides match.",
                      {"A": "12 is the number on the right side. 12 + 12 = 24, not 12.",
                       "B": "24 comes from adding 12 + 12. Test it: 24 + 24 = 48, not 12."})
    # --- which value makes E true / solution to E
    m = re.search(r"(?:makes|solution to) (?:the equation )?(.+?)(?: true)?[?.]$", qt)
    if m:
        eqtext = m.group(1)
        e = parse_eq(eqtext)
        kv = keytok(kt)
        var = e["var"]
        if kv is None or lhs_value(e, tokval(kv)) != e["rv"]:
            raise Mismatch(f"key {kt} does not satisfy {eqtext}")
        sols = [L for L, t in ch.items() if keytok(t) and lhs_value(e, tokval(keytok(t))) == e["rv"]]
        if sols != [key]:
            raise Mismatch(f"more than one choice works: {sols}")
        line, res = trial_lines(e, kv)
        wrong = [keytok(t) for L, t in ch.items() if L != key and keytok(t)]
        nice = [w for w in wrong if fmt_free(lhs_value(e, tokval(w)), 2) is not None]
        wt = (nice or wrong)[0]
        wline, wres = trial_lines(e, wt)
        steps = [f"A solution makes both sides equal. Put a value in for {var} and check.",
                 f"Test {var} = {kv}: {line}.",
                 f"{fmt_free(res, 2)} = {e['rtok']}, so {var} = {kv} works.",
                 f"Test another choice, {var} = {wt}: {wline}. That is not {e['rtok']}, so it fails.",
                 answer_line(kt)]
        mist = notes_for(q, e, None)
        return finish(steps, f"Check: put {kv} in for {var} once more: {line}.", mist)
    raise ValueError("lesson1 unhandled: " + qt)


# ------------------------------------------------------------------ lesson 4-2

def op_parse(text):
    m = re.fullmatch(r"(?i)(add|adding|subtract|subtracting|multiply|multiplying|divide|dividing)(?: by)? (\d+)", text.strip())
    if not m:
        return None
    w = m.group(1).lower()
    base = {"adding": "add", "subtracting": "subtract", "multiplying": "multiply", "dividing": "divide"}.get(w, w)
    return base, int(m.group(2))


def eq_op(e):
    return {"add": ("add", e.get("cv")), "sub": ("subtract", e.get("cv")), "mul": ("multiply", e.get("av")),
            "div": ("divide", e.get("cv"))}[e["kind"]]


def ingp(op, n):
    """'adding 8', 'multiplying by 9' ..."""
    return {"add": f"adding {n}", "subtract": f"subtracting {n}", "multiply": f"multiplying by {n}",
            "divide": f"dividing by {n}"}[op]


def both(op, n):
    return {"add": f"add {n} to both sides", "subtract": f"subtract {n} from both sides",
            "multiply": f"multiply both sides by {n}", "divide": f"divide both sides by {n}"}[op]


def back_text(e, sol):
    k = e["kind"]
    sv, r = fmt_free(sol), e["rtok"]
    if k == "add":
        return f"{sv} + {e['ctok']} = {r}"
    if k == "sub":
        return f"{sv} - {e['ctok']} = {r}"
    if k == "mul":
        return f"{e['atok']} x {sv} = {r}"
    return f"{sv} / {e['ctok']} = {r}"


def op_question(q, e, qt):
    """Which operation (both sides) undoes the one in e?"""
    ch, key = q["choices"], q["correctAnswer"]
    eop, ec = eq_op(e)
    inv = INV[eop]
    ec_i = int(ec)
    kp = op_parse(ch[key])
    if kp != (inv, ec_i):
        raise Mismatch(f"key {ch[key]} vs computed {inv} {ec_i}")
    var = e["var"]
    sol = solution(e)
    if eop == "add":
        s1 = f"In {e['text']}, {ec_i} is added to {var}."
    elif eop == "subtract":
        s1 = f"In {e['text']}, {ec_i} is taken away from {var}."
    elif eop == "multiply":
        s1 = f"In {e['text']}, {var} is multiplied by {ec_i}."
    else:
        s1 = f"In {e['text']}, {var} is divided by {ec_i}."
    sym = {"add": "+", "subtract": "-", "multiply": "x", "divide": "/"}[inv]
    steps = [s1, f"The opposite of {VERB[eop]} is {VERB[inv]}. So {both(inv, ec_i)}.",
             f"Right side: {fmt_free(e['rv'])} {sym} {ec_i} = {fmt_free(sol)}, so {var} = {fmt_free(sol)}.",
             answer_line(ch[key])]
    mist = {}
    for L, t in ch.items():
        if L == key:
            continue
        p = op_parse(t)
        if not p:
            continue
        w, num = p
        if num == ec_i and w == eop:
            mist[L] = f"{cap_first(t)} again does not undo it. The opposite of {VERB[eop]} is {VERB[inv]}."
        elif num == ec_i:
            mist[L] = f"{cap_first(t)} does not undo {ingp(eop, ec_i)}. The opposite of {VERB[eop]} is {VERB[inv]}."
        elif w == inv:
            mist[L] = f"The operation is right, but the number to undo is {ec_i}, not {num}."
        else:
            mist[L] = f"{cap_first(t)} does not undo {ingp(eop, ec_i)}. The opposite of {VERB[eop]} is {VERB[inv]}, and the number to use is {ec_i}."
    check = f"Check: {both(inv, ec_i)} gives {var} = {fmt_free(sol)}. Put it back: {back_text(e, sol)}."
    return finish(steps, check, mist)


def cap_first(s):
    return s[0].upper() + s[1:]


def lesson2(q, n):
    qt = q["question"]
    ch, key = q["choices"], q["correctAnswer"]
    kt = ch[key]
    if n == 1 or n == 15:
        steps = ["An equation says the two sides are equal, like a balanced scale.",
                 "If you change only one side, the scale tips and the sides are no longer equal.",
                 "So whatever you do to one side, do the same to the other side.",
                 answer_line(kt)]
        mist = {}
        for L, t in ch.items():
            if L == key:
                continue
            if "only" in t or "variable" in t:
                mist[L] = "Changing only one part of the equation tips the balance. The same change must go on the other side too."
            elif "equals sign" in t:
                mist[L] = "The equals sign is only the symbol that says the sides are equal. You do not do anything to it."
            elif t == "nothing else":
                mist[L] = "If you change one side and nothing else, the two sides stop being equal."
        return finish(steps, "Check: x + 2 = 5. Take 2 from both sides: x = 3. Now 3 + 2 = 5 is still true.", mist)
    if n == 30:
        return finish(["An equation is true when both sides are equal.",
                       "If you change only one side, the sides stop being equal.",
                       "Doing the same operation to both sides keeps them equal.",
                       answer_line(kt)],
                      "Check: 2 + 3 = 5. Add 4 to both sides: 2 + 3 + 4 = 9 and 5 + 4 = 9, so the sides are still equal.",
                      {"A": "Making numbers bigger is not the goal. The goal is to keep both sides equal.",
                       "C": "Doing the same thing to both sides does not remove the variable by itself. It keeps the sides equal while you undo the operation.",
                       "D": "You do not add an equals sign. The equation already has one."})
    # which step keeps it balanced
    m = re.search(r"Which step correctly keeps (.+?) balanced\?", qt)
    if m:
        e = parse_eq(m.group(1).replace("the equation ", ""))
        c = int(e["cv"])
        inv = INV[eq_op(e)[0]]
        sol = solution(e)
        steps = [f"{e['text']} has {c} added to {e['var']}.", f"To undo adding {c}, subtract {c}, and do it to BOTH sides.",
                 f"Right side: {fmt_free(e['rv'])} - {c} = {fmt_free(sol)}, so {e['var']} = {fmt_free(sol)}.",
                 answer_line(kt)]
        assert kt == f"Subtract {c} from both sides"
        mist = {}
        for L, t in ch.items():
            if L == key:
                continue
            if t == f"Subtract {c} from the left side only":
                mist[L] = "Changing only the left side tips the balance. The same change must go on the right side."
            elif t == f"Add {c} to both sides":
                mist[L] = f"Adding {c} again makes the left side {e['var']} + {2*c}, so {e['var']} is not alone."
            elif t == f"Divide the left side by {c}":
                mist[L] = f"Dividing by {c} does not undo adding {c}, and it is done to only one side."
        return finish(steps, f"Check: put {fmt_free(sol)} back in. {fmt_free(sol)} + {c} = {fmt_free(e['rv'])}, which matches.", mist)
    # a student ... What is wrong?
    m = re.search(r"A student solves (.+?) by (\w+) (\d+)", qt)
    if m and "What is wrong" in qt:
        e = parse_eq(m.group(1))
        eop, ec = eq_op(e)
        inv = INV[eop]
        ec = int(ec)
        sol = solution(e)
        ger, snum = m.group(2), int(m.group(3))
        past = {"subtracting": "subtracted", "adding": "added"}[ger]
        sop = {"subtracting": "subtract", "adding": "add"}[ger]
        if eop == "subtract":
            steps = [f"In {e['text']}, {ec} is taken away from {e['var']}."]
        elif eop == "add":
            steps = [f"In {e['text']}, {ec} is added to {e['var']}."]
        else:
            steps = [f"In {e['text']}, {e['var']} is multiplied by {ec}."]
        sym = {"add": "+", "subtract": "-", "multiply": "x", "divide": "/"}[inv]
        steps.append(f"To undo {ingp(eop, ec)}, {both(inv, ec)}.")
        steps.append(f"The student {past} {snum} on both sides, which is not the opposite move.")
        steps.append(f"The right move gives {e['var']} = {fmt_free(e['rv'])} {sym} {ec} = {fmt_free(sol)}.")
        if not (inv in kt.lower() and re.search(rf"\b{ec}\b", kt)):
            raise Mismatch(f"key {kt} vs computed {inv} {ec}")
        steps.append(answer_line(kt))
        mist = {}
        for L, t in ch.items():
            if L == key:
                continue
            if t.startswith("Nothing"):
                if sop == eop and eop in ("add", "subtract"):
                    sg = "-" if eop == "subtract" else "+"
                    mist[L] = f"It is not correct. {cap_first(ger)} {snum} again gives {e['var']} {sg} {2 * snum} on the left, so {e['var']} is not alone."
                elif eop == "multiply":
                    mist[L] = f"It is not correct. {cap_first(ger)} {snum} from {ec}{e['var']} leaves {ec}{e['var']} - {snum}, so {e['var']} is not alone."
            mm = re.match(r"They should (\w+) (?:by )?(\d+)", t)
            if mm:
                w, num = mm.group(1).lower(), int(mm.group(2))
                if num == ec:
                    mist[L] = f"{cap_first(ingp(w, num))} does not undo {ingp(eop, ec)}. The opposite of {VERB[eop]} is {VERB[inv]}."
                else:
                    mist[L] = f"{num} is the number on the right side. The number to undo is {ec}."
        back = back_text(e, sol)
        return finish(steps, f"Check: {back}, so {e['var']} = {fmt_free(sol)} is right.", mist)
    # which operation / what to do to both sides
    m = (re.search(r"To solve (.+?), what", qt) or re.search(r"isolate \w in (.+?), which", qt)
         or re.search(r"undoes .+? in the equation (.+?)\?", qt) or re.search(r"in (.+? = .+?)\?$", qt))
    if m and ("what should you do" in qt or "operation" in qt):
        return op_question(q, parse_eq(m.group(1)), qt)
    # Solve ...
    eqtext = extract_solve(q)
    if eqtext:
        res, _, _ = solve_question(q, eqtext)
        return res
    raise ValueError("lesson2 unhandled: " + qt)


# ------------------------------------------------------------------ lesson 4-3 and 4-4

WORD_FINAL = {
    "3-q9": "The book has {a} pages.",
    "3-q30": "Last game's score was {a}.",
    "3-q32": "The wallet started with ${a}.",
    "3-q39": "The empty backpack weighs {a} pounds.",
    "4-q8": "There were {a} pencils in all.",
    "4-q10": "The pizza had {a} slices.",
    "4-q20": "There were {a} cards in all.",
    "4-q30": "There were {a} students.",
    "4-q32": "The rope was {a} ft long.",
    "5-q9": "The piece cut off was {a} m long.",
    "5-q29": "The bottle held {a} L.",
    "5-q39": "The piece cut off was {a} ft long.",
}

TRANS = [
    (r"a number plus (\d+) equals (\d+)", "add", "'plus {c}' means + {c}, and 'equals {r}' means = {r}."),
    (r"a number minus (\d+) equals (\d+)", "sub", "'minus {c}' means - {c}, and 'equals {r}' means = {r}."),
    (r"the sum of a number and (\d+) is (\d+)", "add", "'The sum of a number and {c}' means the number plus {c}, so x + {c}. 'Is {r}' means = {r}."),
    (r"(\d+) less than a number is (\d+)", "sub", "'{c} less than a number' means take {c} away from the number, so x - {c}. 'Is {r}' means = {r}."),
    (r"(\d+) times a number (?:is|equals) (\d+)", "mul", "'{c} times a number' means {c}x. 'Is {r}' means = {r}."),
    (r"a number divided by (\d+) is (\d+)", "div", "'A number divided by {c}' means x / {c}. 'Is {r}' means = {r}."),
]
STORY_KW = {"3-q7": "spent", "3-q18": "earned", "3-q26": "lost"}
STORY = {
    "3-q7": ("sub", 7, 15, "Tom started with x dollars and spent $7, so the money went down: x - 7.", "He had $15 left, so it equals 15."),
    "3-q18": ("add", 9, 23, "Lily had x dollars before and earned $9, so the money went up: x + 9.", "She now has $23, so it equals 23."),
    "3-q26": ("sub", 13, 27, "The jar started with x marbles and lost 13, so the number went down: x - 13.", "It now has 27, so it equals 27."),
}


def eq_string(kind, c, r):
    c, r = fmt_free(c), fmt_free(r)
    return {"add": f"x + {c} = {r}", "sub": f"x - {c} = {r}", "mul": f"{c}x = {r}", "div": f"x / {c} = {r}",
            "rsub": f"{c} - x = {r}"}[kind]


def sig(text):
    try:
        e = parse_eq(text)
    except Exception:
        return None
    if e["kind"] == "mul":
        return ("mul", e["av"], e["rv"])
    if e["kind"] in ("add", "sub", "div", "rsub"):
        return (e["kind"], e["cv"], e["rv"])
    return None


OPWORD = {"add": ("adds", "add"), "sub": ("subtracts", "subtract"), "mul": ("multiplies", "multiply"), "div": ("divides", "divide")}


KEYWORD = {"add": "add", "sub": "subtract", "mul": "multiply", "div": "divide"}


def translate_question(q, kind, c, r, why1, why2, key_word=None):
    ch, key = q["choices"], q["correctAnswer"]
    want = eq_string(kind, c, r)
    if ch[key] != want:
        raise Mismatch(f"key {ch[key]} vs built {want}")
    e = parse_eq(want)
    a = solution(e)
    steps = ["Let x stand for the unknown number.", why1, why2, f"So the equation is {want}."]
    check = f"Check: solving gives x = {fmt_free(a)}, and {fmt_free(a)} fits the words."
    if kind == "add":
        check = f"Check: solving gives x = {fmt_free(a)}. {fmt_free(a)} + {fmt_free(c)} = {fmt_free(r)}, so it fits the words."
    elif kind == "sub":
        check = f"Check: solving gives x = {fmt_free(a)}. {fmt_free(a)} - {fmt_free(c)} = {fmt_free(r)}, so it fits the words."
    elif kind == "mul":
        check = f"Check: solving gives x = {fmt_free(a)}. {fmt_free(c)} x {fmt_free(a)} = {fmt_free(r)}, so it fits the words."
    elif kind == "div":
        check = f"Check: solving gives x = {fmt_free(a)}. {fmt_free(a)} / {fmt_free(c)} = {fmt_free(r)}, so it fits the words."
    mist = {}
    verbs = {"add": "adding", "sub": "subtracting", "mul": "multiplying", "div": "dividing", "rsub": "subtracting from"}
    for L, t in ch.items():
        if L == key:
            continue
        s = sig(t)
        if not s:
            continue
        k2, c2, r2 = s
        if (c2, r2) == (F(c), F(r)) and k2 != kind:
            if kind == "sub" and k2 == "rsub":
                mist[L] = f"{t} starts with {fmt_free(c)} and takes x away from it. {key_word} means take {fmt_free(c)} away from the number, so x comes first: x - {fmt_free(c)}."
            else:
                wr = {"add": "adds", "sub": "subtracts", "mul": "multiplies by", "div": "divides by"}[k2]
                mist[L] = f"{t} {wr} {fmt_free(c)}, but {key_word} means {KEYWORD[kind]}."
        elif k2 == kind and (c2, r2) == (F(r), F(c)):
            mist[L] = f"{t} has {fmt_free(c)} and {fmt_free(r)} in the wrong places. {fmt_free(r)} is the total, so it goes after the equals sign."
    return finish(steps, check, mist)


def lesson_trans(q, n, lid):
    qt = q["question"]
    sid = f"{lid}-q{n}"
    if sid in STORY:
        kind, c, r, w1, w2 = STORY[sid]
        return translate_question(q, kind, c, r, w1, w2, "'" + STORY_KW[sid] + "'")
    low = qt.lower()
    for pat, kind, tmpl in TRANS:
        m = re.search(pat, low)
        if m and ("matches" in low or "equation" in low):
            c, r = m.group(1), m.group(2)
            why = tmpl.format(c=c, r=r)
            a, b = why.split("', ", 1) if False else (None, None)
            parts = re.split(r"(?<=\.) ", why, maxsplit=1)
            w1 = parts[0]
            w2 = parts[1] if len(parts) > 1 else f"The total, {r}, goes after the equals sign."
            kw = {"add": "plus" if "plus" in low else "'the sum of'", "sub": "minus" if "minus" in low else "less than",
                  "mul": "times", "div": "divided by"}[kind]
            return translate_question(q, kind, int(c), int(r), w1, w2, "'" + kw.strip("'") + "'")
    return None


def lesson3(q, n):
    qt = q["question"]
    sid = f"3-q{n}"
    t = lesson_trans(q, n, "3")
    if t:
        return t
    eqtext = extract_solve(q)
    if eqtext:
        res, _, _ = solve_question(q, eqtext, WORD_FINAL.get(sid))
        return res
    raise ValueError("lesson3 unhandled: " + qt)


def lesson4(q, n):
    qt = q["question"]
    sid = f"4-q{n}"
    t = lesson_trans(q, n, "4")
    if t:
        return t
    if "A student solves 4x = 24" in qt:
        return lesson2_wrong4(q)
    m = (re.search(r"To solve (.+?), what", qt) or re.search(r"Which operation undoes .+? in (.+?)\?", qt))
    if m and "operation" in qt:
        return op_question(q, parse_eq(m.group(1)), qt)
    eqtext = extract_solve(q)
    if eqtext:
        res, _, _ = solve_question(q, eqtext, WORD_FINAL.get(sid))
        return res
    raise ValueError("lesson4 unhandled: " + qt)


def lesson2_wrong4(q):
    ch, key = q["choices"], q["correctAnswer"]
    kt = ch[key]
    assert kt.startswith("Divide both sides by 4")
    steps = ["In 4x = 24, x is multiplied by 4.",
             "To undo multiplying by 4, divide both sides by 4.",
             "24 / 4 = 6, so x = 6.",
             "Subtracting 4 does not undo multiplying, so the student's step was not the opposite move.",
             answer_line(kt)]
    return finish(steps, "Check: 4 x 6 = 24, so x = 6 is right.",
                  {"A": "It is not correct. Subtracting 4 from 4x leaves 4x - 4, so x is not alone.",
                   "C": "Adding 4 does not undo multiplying by 4. The opposite of multiplying is dividing.",
                   "D": "Multiplying by 4 again would make 16x, which moves away from x. Divide instead."})


# ------------------------------------------------------------------ lesson 4-5

def lesson5(q, n):
    qt = q["question"]
    sid = f"5-q{n}"
    ch, key = q["choices"], q["correctAnswer"]
    if n == 17:
        e = parse_eq("x - 3/8 = 1/8")
        steps = ["3/8 is taken away from x. To undo it, add 3/8 to both sides.",
                 "1/8 + 3/8 = 4/8, so x = 4/8.",
                 "Simplify: 4/8 = 1/2 (divide the top and bottom by 4).",
                 "4/8 and 1/2 are the same value, so both answers are right.",
                 answer_line(ch[key])]
        assert F(4, 8) == F(1, 2) and solution(e) == F(1, 2)
        return finish(steps, "Check: 1/2 - 3/8 = 4/8 - 3/8 = 1/8, which matches.",
                      {"A": "2/8 comes from subtracting 3/8 - 1/8. To undo subtracting 3/8, add it to 1/8 instead."})
    if n == 34:
        res, _, _ = solve_question(q, "x - 4.5 = 4.5")
        res["mistakes"].pop("C", None)
        return res
    eqtext = extract_solve(q)
    if eqtext:
        res, _, _ = solve_question(q, eqtext, WORD_FINAL.get(sid))
        return res
    raise ValueError("lesson5 unhandled: " + qt)
