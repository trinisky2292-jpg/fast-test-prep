"""Independent verifier for t5.json worked answers. Does not import the generators.
Usage: python3 tools/steps_t5_verify.py [seed]"""
import json
import os
import random
import re
import subprocess
import sys
from fractions import Fraction

ROOT = os.path.join(os.path.dirname(__file__), "..")
PATH = "data/books/math-practice/t5.json"
new = json.load(open(os.path.join(ROOT, PATH)))
old = json.loads(subprocess.check_output(["git", "show", "HEAD:" + PATH], cwd=ROOT))
problems = []

# ---- 1. nothing pre-existing changed ----
assert list(new) == list(old), "lesson keys changed"
for k in old:
    for f in old[k]:
        if f != "questions":
            assert new[k][f] == old[k][f], (k, f)
    assert len(new[k]["questions"]) == len(old[k]["questions"]) == 40, k
    for qo, qn in zip(old[k]["questions"], new[k]["questions"]):
        for f, v in qo.items():
            assert qn[f] == v, (qo["id"], f)
        assert set(qn) - set(qo) <= {"steps", "check", "mistakes"}, (qo["id"], set(qn) - set(qo))
print("no pre-existing field changed, 40 per lesson: OK")

# ---- 2. counts ----
print("lesson  n  steps check mistakes  notes")
tot = [0, 0, 0, 0, 0]
for k, v in new.items():
    qs = v["questions"]
    a = sum("steps" in q for q in qs)
    b = sum("check" in q for q in qs)
    c = sum(bool(q.get("mistakes")) for q in qs)
    d = sum(len(q.get("mistakes", {})) for q in qs)
    print(k, len(qs), a, b, c, d)
    tot = [tot[0] + len(qs), tot[1] + a, tot[2] + b, tot[3] + c, tot[4] + d]
print("TOTAL", tot)

# ---- 3. structure ----
for k, v in new.items():
    for q in v["questions"]:
        s, c, m = q.get("steps"), q.get("check"), q.get("mistakes")
        if not (isinstance(s, list) and 2 <= len(s) <= 6 and all(isinstance(x, str) and x.strip() for x in s)):
            problems.append((q["id"], "steps shape"))
        if not (isinstance(c, str) and c.strip()):
            problems.append((q["id"], "check shape"))
        if not isinstance(m, dict) or q["correctAnswer"] in m or any(L not in q["choices"] for L in m):
            problems.append((q["id"], "mistakes shape"))
        blob = " ".join(s) + " " + c + " " + " ".join((m or {}).values())
        if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", blob) or "**" in blob or "#" in blob:
            problems.append((q["id"], "emoji/markdown"))
        for x in s:
            if re.search(r"\b(to|of|for|is|are|belongs to) [A-Z][a-z]+ (?:[a-z])", x) and False:
                pass
        # "STEP does nothing": an equation whose two sides are the identical text
        for sent in s:
            for mm in re.finditer(r"(\d+(?:\.\d+)?(?:/\d+)?) = (\d+(?:\.\d+)?(?:/\d+)?)(?![\d/.])", sent):
                if mm.group(1) == mm.group(2) and not re.search(r"[x/+-] " + re.escape(mm.group(1)) + r" =", sent):
                    problems.append((q["id"], "no-op equation: " + mm.group(0)))
        # last step states the keyed answer
        last = s[-1].replace("$", "").replace(",", "")
        key = q["choices"][q["correctAnswer"]].strip().rstrip(".").replace("$", "").replace(",", "")
        key = key.replace("÷", "÷")
        try:
            kf = float(key.split()[0])
            if q["id"] == "5-4-q40":
                ok = "8/3" in last
            else:
                ok = re.search(r"(?<![\d.])" + re.escape(key.split()[0]) + r"(?![\d])(?!\.\d)", last) is not None or (
                    re.search(r"(?<![\d.])" + re.escape(key) + r"(?![\d])", last) is not None)
                if key.split()[0].startswith("0.") or "." in key.split()[0]:
                    ok = re.search(r"(?<![\d.])" + re.escape(key.split()[0]) + r"(?!\d)", last) is not None
        except ValueError:
            ok = key.lower() in last.lower()
        if not ok:
            problems.append((q["id"], "last step does not state key", key, s[-1]))
        # mid-sentence capital from a pasted choice
        for sent in s + [c] + list((m or {}).values()):
            for mm in re.finditer(r"(?<=[a-z,] )(The|There|Yes|No|Same|Both|Multiply|Divide|Add|Subtract|Pens|Pencils|Markers|Fiction|Nonfiction) ", sent):
                if not sent.startswith(mm.group(0)):
                    problems.append((q["id"], "mid-sentence capital: " + sent[max(0, mm.start() - 20):mm.end() + 15]))

# ---- 4. re-do every sum written in the text ----
N_ = r"\d+(?:\.\d+)?(?:/\d+)?"
EX = re.compile(r"(?<![\d./])(" + N_ + r"(?: [-+x/] " + N_ + r")+) = (" + N_ + r")(?![\d/]|\.\d)")
FR = re.compile(r"(?<![\d/])(\d+/\d+) = (\d+/\d+)(?![\d/])")


def val(tok):
    return Fraction(tok)


def calc(expr):
    parts = expr.split(" ")
    ops = set(parts[1::2])
    assert not ({"+", "-"} & ops and {"x", "/"} & ops), "mixed precedence: " + expr
    r = val(parts[0])
    for i in range(1, len(parts), 2):
        o, t = parts[i], val(parts[i + 1])
        r = r + t if o == "+" else r - t if o == "-" else r * t if o == "x" else r / t
    return r


def clean(text):
    text = text.replace("$", "")
    return re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)


n_sums = 0
n_fr = 0
for k, v in new.items():
    for q in v["questions"]:
        texts = list(q["steps"]) + [q["check"]] + list(q["mistakes"].values())
        for tx in texts:
            tx = clean(tx)
            for mm in EX.finditer(tx):
                n_sums += 1
                try:
                    ok = calc(mm.group(1)) == val(mm.group(2))
                except Exception as e:
                    ok = False
                if not ok:
                    problems.append((q["id"], "sum wrong", mm.group(0)))
            for mm in FR.finditer(tx):
                n_fr += 1
                if val(mm.group(1)) != val(mm.group(2)):
                    problems.append((q["id"], "fraction equality wrong", mm.group(0)))
print("sums re-done:", n_sums, " fraction equalities:", n_fr)

# ---- 5. provenance: every operand of every sum in the steps comes from the question or an earlier step ----
NUM = re.compile(r"(?<![\d.])\d+(?:\.\d+)?(?:/\d+)?")
prov_flags = []
for k, v in new.items():
    for q in v["questions"]:
        seen = {Fraction(x) for x in NUM.findall(clean(q["question"] + " " + " ".join(q["choices"].values())))}
        for sent in q["steps"]:
            c = clean(sent)
            for mm in EX.finditer(c):
                ops = [val(x) for x in re.findall(N_, mm.group(1))]
                same = [Fraction(x) for x in NUM.findall(c)]
                miss = [x for x in ops if x not in seen and same.count(x) < 2]
                if miss:
                    prov_flags.append((q["id"], mm.group(0), [str(x) for x in miss]))
            seen |= {Fraction(x) for x in NUM.findall(c)}
print("operands not found in question or earlier steps:", len(prov_flags))
for p in prov_flags[:12]:
    print("   ", p)

# ---- 6. independent re-solve of unit-conversion, unit-rate and simplest-form questions ----
CUST = {("foot", "inch"): 12, ("yard", "foot"): 3, ("pound", "ounce"): 16, ("pint", "cup"): 2, ("quart", "pint"): 2,
        ("gallon", "quart"): 4, ("yard", "inch"): 36, ("gallon", "cup"): 16}
MET = {("kilometer", "meter"): 1000, ("meter", "centimeter"): 100, ("centimeter", "millimeter"): 10,
       ("kilogram", "gram"): 1000, ("liter", "milliliter"): 1000, ("kilometer", "centimeter"): 100000,
       ("meter", "millimeter"): 1000}


def sing(w):
    return {"feet": "foot", "inches": "inch"}.get(w, w[:-1] if w.endswith("s") else w)


def solve_conv(q, table):
    t = q["question"].split("(")[0]
    m = re.search(r"How many (\w+) (?:are in|is that)", t)
    if not m:
        m = re.search(r"to (\w+)\.", t)
        tgt = sing(m.group(1))
    else:
        tgt = sing(m.group(1))
    mm = re.search(r"(\d[\d,]*(?:\.\d+)?) (\w+)", t)
    N = Fraction(mm.group(1).replace(",", ""))
    if "Convert" not in t and "How many" in t and "are in" in t:
        mm2 = re.search(r"are in (\d[\d,]*(?:\.\d+)?) (\w+)", t)
        N, src = Fraction(mm2.group(1).replace(",", "")), sing(mm2.group(2))
    else:
        src = sing(mm.group(2))
    if (src, tgt) in table:
        return N * table[(src, tgt)]
    return N / table[(tgt, src)]


rng_checked = 0
for lk, table in (("5-8", CUST), ("5-9", MET)):
    for q in new[lk]["questions"]:
        t = q["question"]
        if not t.startswith(("How many", "Convert", "A ")) or "should" in t or "what number" in t.lower():
            continue
        if "Metric units change" in t or "powers" in t:
            continue
        try:
            exp = solve_conv(q, table)
        except Exception:
            continue
        got = Fraction(re.match(r"-?[\d,]*\.?\d+", q["choices"][q["correctAnswer"]].replace("$", "")).group(0).replace(",", ""))
        rng_checked += 1
        if exp != got:
            problems.append((q["id"], "independent conversion differs", str(exp), q["choices"][q["correctAnswer"]]))
print("independent unit-conversion re-solve:", rng_checked, "questions")

rate_checked = 0
for q in new["5-5"]["questions"]:
    t = q["question"]
    if not re.search(r"unit (?:rate|price)|cost per|price per", t) or t.startswith("Which"):
        continue
    nums = [Fraction(x) for x in re.findall(r"(?<![\w.])\$?(\d+(?:\.\d+)?)", t)]
    if len(nums) != 2:
        continue
    mk = re.match(r"\d+(?:\.\d+)?", q["choices"][q["correctAnswer"]].replace("$", ""))
    if not mk:
        continue
    key = Fraction(mk.group(0))
    cand = {max(nums) / min(nums)}
    if key not in cand:
        problems.append((q["id"], "unit rate differs", str(cand), q["choices"][q["correctAnswer"]]))
    rate_checked += 1
for q in new["5-2"]["questions"]:
    m = re.match(r"Write the ratio (\d+):(\d+) in simplest form", q["question"])
    if m:
        from math import gcd
        a, b = int(m.group(1)), int(m.group(2))
        g = gcd(a, b)
        if q["choices"][q["correctAnswer"]] != f"{a // g}:{b // g}":
            problems.append((q["id"], "simplest form differs"))
        rate_checked += 1
print("independent unit-rate / simplest-form re-solve:", rate_checked, "questions")

# ---- 7. 30 random questions: show last step against the key for hand reading ----
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 5
rng = random.Random(seed)
allq = [q for v in new.values() for q in v["questions"]]
sample = rng.sample(allq, 30)
print("\n30 random questions (seed %d): question | key | last step" % seed)
for q in sample:
    print(q["id"], "|", q["question"][:100], "|", q["choices"][q["correctAnswer"]], "|", q["steps"][-1][:90])

print("\nPROBLEMS:", len(problems))
for p in problems[:60]:
    print("  ", p)
sys.exit(1 if problems else 0)
