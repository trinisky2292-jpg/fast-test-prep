"""Independent checks for the t3 worked answers.
Run: python3 tools/steps_t3_verify.py
Checks: file parses and shapes; no pre-existing field changed (against git HEAD); per-lesson counts;
every sum written in steps / checks / notes re-done by a separate regex pass; wording rules;
30 random questions re-solved from the question text by a second, separate solver."""
import json
import os
import random
import re
import subprocess
import sys
from fractions import Fraction
from math import gcd
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
REL = "data/books/math-practice/t3.json"
PATH = os.path.join(HERE, "..", REL)
ROOT = os.path.join(HERE, "..")

problems = []
unknown = []


def bad(msg):
    problems.append(msg)


# ------------------------------------------------------------------ tiny evaluators (written separately from the generator)
NUM = r"\d+(?:\.\d+)?"
ATOM = r"\(*-?" + NUM + r"(?:\^" + NUM + r")?\)*"
OPR = r"[x÷+\-]"
EXPR = ATOM + r"(?: " + OPR + " " + ATOM + r")*"


def fnum(s):
    return Fraction(Decimal(s))


def py_eval_numeric(s):
    """Numeric expression with x, ÷, ^ (ascii) -> Fraction, or None if it does not parse."""
    t = s.replace(" x ", " * ").replace("÷", "/").replace("^", "**")
    t = re.sub(r"(\d+(?:\.\d+)?)", r"F('\1')", t)
    try:
        return eval(t, {"__builtins__": {}}, {"F": lambda a: Fraction(Decimal(a))})  # own data only
    except Exception:
        return None


def balance(m_text, left_side):
    """Trim parentheses that are text punctuation, not part of the expression."""
    s = m_text
    if left_side:
        while s.startswith("(") and s.count("(") > s.count(")"):
            s = s[1:]
    else:
        while s.endswith(")") and s.count(")") > s.count("("):
            s = s[:-1]
    return s


def check_equalities(text, where, stats):
    pieces = text.split(" = ")
    for i in range(len(pieces) - 1):
        L, R = pieces[i], pieces[i + 1]
        ml = None
        for m in re.finditer(EXPR + r"$", L):
            ml = m
            break
        mr = re.match(EXPR, R)
        if not ml or not mr:
            continue
        ltxt = balance(ml.group(0), True)
        start = ml.end() - len(ltxt)
        before_raw = L[:start]
        if before_raw and (before_raw[-1].isalnum() or before_raw[-1] in ".^"):
            stats["ambiguous"] += 1
            continue
        b = before_raw.rstrip()
        if b and b[-1] in "+-x÷^":
            stats["ambiguous"] += 1
            continue
        rtxt = balance(mr.group(0), False)
        after = R[len(rtxt):].lstrip()
        if after[:1] in ("+", "-", "x", "÷", "^") and not after.startswith("- "[:0]):
            stats["ambiguous"] += 1
            continue
        if R[len(rtxt):][:1].isalpha():
            stats["ambiguous"] += 1
            continue
        if re.fullmatch(NUM, ltxt) and ltxt == rtxt:
            bad(f"{where}: do-nothing sum '{ltxt} = {rtxt}'")
            continue
        lv, rv = py_eval_numeric(ltxt), py_eval_numeric(rtxt)
        if lv is None or rv is None:
            stats["unparsed"] += 1
            continue
        stats["checked"] += 1
        if lv != rv:
            bad(f"{where}: '{ltxt} = {rtxt}' is false ({lv} vs {rv})")


def alg_eval(s, env):
    t = s.replace("÷", "/").replace("^", "**")
    t = re.sub(r"(?<=\d)(?=[a-z(])", "*", t)
    t = re.sub(r"(?<=[a-z])(?=[a-z(])", "*", t)
    t = re.sub(r"(?<=\))(?=[\da-z(])", "*", t)
    t = re.sub(r"(\d+(?:\.\d+)?)", r"F('\1')", t)
    env = dict(env)
    env["F"] = lambda a: Fraction(Decimal(a))
    return eval(t, {"__builtins__": {}}, env)  # own data only


def check_special(text, where, stats):
    m = re.fullmatch(r"Check: with ((?:[a-z] = \d+)(?: and [a-z] = \d+)*): (.+?) = (-?\d+) and (.+?) = (-?\d+)\.", text)
    if m:
        env = {a: Fraction(int(b)) for a, b in re.findall(r"([a-z]) = (\d+)", m[1])}
        try:
            v1, v2 = alg_eval(m[2], env), alg_eval(m[4], env)
        except Exception as e:
            bad(f"{where}: cannot evaluate {text!r}: {e}")
            return
        stats["special"] += 1
        if v1 != int(m[3]) or v2 != int(m[5]):
            bad(f"{where}: with-check wrong: {text}")
    m = re.match(r"Check: try ([a-z]) = (\d+): (.+?) = (.+?) = (\d+)", text)
    if m:
        env = {m[1]: Fraction(int(m[2]))}
        try:
            v1 = alg_eval(m[3], env)
        except Exception as e:
            bad(f"{where}: cannot evaluate {text!r}: {e}")
            return
        stats["special"] += 1
        if v1 != int(m[5]):
            bad(f"{where}: try-check wrong: {text}")


# ------------------------------------------------------------------ independent solver
def indep_answer(q):
    """Return (kind, value) computed from the question text only, or None when not mechanical."""
    t = q["question"].replace("−", "-")
    lesson = q["id"].split("-q")[0]
    if lesson in ("3-1", "3-3"):
        m = re.search(r"(?:Evaluate:? )(.+?)\.?$", t)
        if m:
            s = m[1].replace("×", "*").replace("÷", "/").replace("^", "**")
            s = re.sub(r"(\d+)", r"Fraction(\1)", s)
            return "num", eval(s, {"__builtins__": {}}, {"Fraction": Fraction})
        m = re.fullmatch(r"What (?:is|does) (?:the value of )?(\d+)\^(\d+)(?: equal)?\?", t)
        if m:
            return "num", Fraction(int(m[1]) ** int(m[2]))
        m = re.fullmatch(r"A number (squared|cubed) equals (\d+)\. What is the number\?", t)
        if m:
            k = 2 if m[1] == "squared" else 3
            for n in range(1, 100):
                if n ** k == int(m[2]):
                    return "num", Fraction(n)
        return None
    if lesson == "3-2":
        nums = [int(x) for x in re.findall(r"\d+", t)]
        if "GCF" in t:
            nums = nums[-3:] if t.count(",") >= 2 and "and" in t else nums
            if "Using prime" in t:
                nums = nums[-2:]
        else:
            nums = nums[:2]
        g = 0
        for n in nums:
            g = gcd(g, n)
        return "num", Fraction(g)
    if lesson == "3-5":
        m = re.fullmatch(r"Evaluate (.+?) when (.+)\.", t)
        if m:
            env = {a: Fraction(int(b)) for a, b in re.findall(r"([a-z]) = (\d+)", m[2])}
            expr = m[1].replace("×", "*")
            return "num", alg_eval(expr, env)
        return None
    if lesson == "3-6":
        m = re.fullmatch(r"Use the distributive property: (.+)", t)
        if m:
            return "expr", m[1]
        m = re.fullmatch(r"Which is the same as (.+?) written in factored form.*\?", t)
        if m:
            return "expr", m[1]
        return None
    if lesson == "3-7":
        m = re.fullmatch(r"Simplify: (.+)", t)
        if m:
            return "expr", m[1]
        return None
    return None


def choice_value(text):
    m = re.fullmatch(r"\$?(-?\d+(?:\.\d+)?)(?: [A-Za-z ]+)?", text.strip())
    return Fraction(Decimal(m[1])) if m else None


def same_formula(a, b):
    letters = sorted(set(re.findall(r"[a-z]", a + b)))
    for k in range(6):
        env = {v: Fraction(3 + 2 * k + 5 * i) for i, v in enumerate(letters)}
        if alg_eval(a, env) != alg_eval(b, env):
            return False
    return True


def say(s):
    return s.replace("×", "x").lower()


def main():
    data = json.load(open(PATH, encoding="utf-8"))
    head = json.loads(subprocess.run(["git", "show", f"HEAD:{REL}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)

    # structure and untouched fields
    if list(data) != list(head):
        bad("lesson keys differ from HEAD")
    for L in head:
        if data[L].get("learn") != head[L].get("learn"):
            bad(f"{L}: learn text changed")
        if set(data[L]) != set(head[L]):
            bad(f"{L}: lesson fields changed")
        if len(data[L]["questions"]) != 40:
            bad(f"{L}: {len(data[L]['questions'])} questions, expected 40")
        if len(data[L]["questions"]) != len(head[L]["questions"]):
            bad(f"{L}: question count differs from HEAD")
        for qn, qo in zip(data[L]["questions"], head[L]["questions"]):
            for k, v in qo.items():
                if qn.get(k) != v:
                    bad(f"{qn['id']}: existing field {k} changed")
            extra = set(qn) - set(qo)
            if not extra <= {"steps", "check", "mistakes"}:
                bad(f"{qn['id']}: unexpected new fields {extra - {'steps', 'check', 'mistakes'}}")
            if list(qn)[: len(qo)] != list(qo):
                bad(f"{qn['id']}: field order of existing fields changed")

    # counts
    print("lesson  questions  steps  check  mistakes(>=1)  total_notes")
    for L, v in data.items():
        qs = v["questions"]
        ns = sum(1 for q in qs if q.get("steps"))
        nc = sum(1 for q in qs if q.get("check"))
        nm = sum(1 for q in qs if q.get("mistakes"))
        nt = sum(len(q.get("mistakes", {})) for q in qs)
        print(f"{L}     {len(qs):>4}      {ns:>4}   {nc:>4}   {nm:>6}        {nt:>5}")

    # per-field rules
    stats = dict(checked=0, ambiguous=0, unparsed=0, special=0)
    banned = re.compile(r"claude|sonnet|opus|haiku|anthropic|gpt|gemini|openai|\bai\b", re.I)
    for L, v in data.items():
        for q in v["questions"]:
            qid = q["id"]
            if "steps" not in q:
                bad(f"{qid}: no steps (skipped?)")
                continue
            st = q["steps"]
            if not (isinstance(st, list) and 2 <= len(st) <= 6 and all(isinstance(s, str) and s.strip() for s in st)):
                bad(f"{qid}: steps shape")
            if len(set(st)) != len(st):
                bad(f"{qid}: repeated step")
            if not (isinstance(q.get("check"), str) and q["check"].startswith("Check")):
                bad(f"{qid}: check shape")
            mk = q.get("mistakes", {})
            for k, s in mk.items():
                if k == q["correctAnswer"] or k not in q["choices"]:
                    bad(f"{qid}: mistake on letter {k}")
                if not isinstance(s, str) or not s.strip():
                    bad(f"{qid}: empty mistake")
            texts = [("step", s) for s in st] + [("check", q["check"])] + [(f"note {k}", s) for k, s in mk.items()]
            for label, s in texts:
                where = f"{qid} {label}"
                check_equalities(s, where, stats)
                if label == "check":
                    check_special(s, where, stats)
                if banned.search(s):
                    bad(f"{where}: banned word in {s!r}")
                if re.search(r"[*#`_]|—|–", s):
                    bad(f"{where}: markdown or dash char in {s!r}")
                if re.search(r"[^\x00-\x7f÷]", s):
                    bad(f"{where}: unexpected non-ascii char in {s!r}")
                if re.search(r"(?:multiply|times|x) 1\b(?! x)", s) and re.search(r"(?:multiply|multiplies) .* by 1\b", s):
                    bad(f"{where}: multiply by 1 in {s!r}")
                for m in re.finditer(r"(?<=[a-z,;] )([A-Z][a-z]{2,})\b", s):
                    if m[1] not in ("Maria", "Sara", "Jamal", "Lena", "Tom"):
                        bad(f"{where}: capital mid-sentence {m[1]!r} in {s!r}")
    print(f"sums re-done by regex: {stats['checked']} equalities checked, {stats['special']} substitution checks, "
          f"{stats['ambiguous']} skipped as ambiguous (letters involved), {stats['unparsed']} unparsed")

    # independent re-solve
    rnd = random.Random(20261210)
    pool = [q for v in data.values() for q in v["questions"]]
    mech = []
    for q in pool:
        try:
            r = indep_answer(q)
        except Exception:
            r = None
        if r:
            mech.append((q, r))
    sample = rnd.sample(mech, 30)
    lessons_in_sample = sorted({q["id"].split("-q")[0] for q, _ in sample})
    ok = 0
    for q, (kind, val) in sample:
        key = q["choices"][q["correctAnswer"]]
        if kind == "num":
            cv = choice_value(key)
            match = cv is not None and cv == val
            others = [L for L, c in q["choices"].items() if choice_value(c) == val]
            if not (match and others == [q["correctAnswer"]]):
                bad(f"{q['id']}: independent answer {val} vs key {key!r} (matching choices {others})")
                continue
        else:
            match = same_formula(val, key)
            if not match:
                bad(f"{q['id']}: independent expression {val!r} not equal to key {key!r}")
                continue
        last = say(q["steps"][-1])
        kk = say(key).lstrip("$")
        if re.fullmatch(r"-?\d+(?:\.\d+)?", kk):
            if not re.search(r"(?<![\d.])\$?" + re.escape(kk) + r"(?![\d])", last):
                bad(f"{q['id']}: last step does not state {key!r}: {q['steps'][-1]!r}")
                continue
        elif kk not in last.replace("÷", "÷"):
            bad(f"{q['id']}: last step does not state {key!r}: {q['steps'][-1]!r}")
            continue
        ok += 1
    print(f"independent re-solve: {ok}/30 agree (sampled lessons {lessons_in_sample}); mechanical pool {len(mech)} of {len(pool)}")
    manual = [q["id"] for q in pool if q["id"].startswith("3-4-")]
    print(f"not machine re-solved (words to expressions, read by hand): {len(manual)} in 3-4, plus word problems elsewhere")

    # every wrong-choice note re-derived: the quoted value must be the choice text
    bad_notes = 0
    for q in pool:
        for k, s in q.get("mistakes", {}).items():
            ct = q["choices"][k]
            cv = choice_value(ct)
            head_tok = s.split(" ")[0].lstrip("$")
            if cv is not None and re.fullmatch(r"-?\d+(?:\.\d+)?", head_tok) and " comes from " in s:
                if fnum(head_tok) != cv:
                    bad_notes += 1
                    bad(f"{q['id']} note {k}: starts with {head_tok} but the choice is {ct}")
    print("notes that name a different value than their choice:", bad_notes)

    print()
    if problems:
        print(f"PROBLEMS: {len(problems)}")
        for p in problems[:60]:
            print(" -", p)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
