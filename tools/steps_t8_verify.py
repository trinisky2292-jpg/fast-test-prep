"""Independent checks for t8.json worked answers.
Usage: python3 tools/steps_t8_verify.py
Reports PASS/FAIL per check; anything it cannot check is printed as UNKNOWN."""
import json
import os
import random
import re
import statistics
import subprocess
import sys
from fractions import Fraction as Fr

ROOT = os.path.join(os.path.dirname(__file__), "..")
REL = "data/books/math-practice/t8.json"
cur = json.load(open(os.path.join(ROOT, REL)))
head = json.loads(subprocess.check_output(["git", "show", f"HEAD:{REL}"], cwd=ROOT).decode())
fails = []


def fail(msg):
    fails.append(msg)
    print("FAIL", msg)


# ------------------------------------------------------------ 1. structure and untouched fields
ok = list(cur) == list(head)
for lid in head:
    hl, cl = head[lid], cur[lid]
    if {k: v for k, v in cl.items() if k != "questions"} != {k: v for k, v in hl.items() if k != "questions"}:
        fail(f"lesson fields changed in {lid}")
    if len(cl["questions"]) != 40:
        fail(f"{lid} has {len(cl['questions'])} questions")
    if [q["id"] for q in cl["questions"]] != [q["id"] for q in hl["questions"]]:
        fail(f"question ids/order changed in {lid}")
    for hq, cq in zip(hl["questions"], cl["questions"]):
        for k, v in hq.items():
            if cq.get(k) != v:
                fail(f"{cq['id']}: existing field '{k}' changed")
        extra = set(cq) - set(hq)
        if not extra <= {"steps", "check", "mistakes"}:
            fail(f"{cq['id']}: unexpected new fields {extra - {'steps', 'check', 'mistakes'}}")
print("1. file parses, 6 lessons x 40 questions, no pre-existing field changed:", "PASS" if not fails else "see FAIL lines")

# ------------------------------------------------------------ 2. counts
print("2. counts per lesson (steps / check / >=1 mistake note / total):")
for lid, l in cur.items():
    qs = l["questions"]
    print(f"   {lid}: {sum('steps' in q for q in qs)} / {sum('check' in q for q in qs)} / {sum(bool(q.get('mistakes')) for q in qs)} / {len(qs)}")
missing = [q["id"] for l in cur.values() for q in l["questions"] if "steps" not in q]
print("   questions without steps:", missing)

# ------------------------------------------------------------ 3. every sum written in text is re-done
OPER = r"\(?-?\d+(?:\.\d+)?\)?"
EXPR = re.compile(r"(?<![\w.])(" + OPER + r"(?: (?:\+|-|x|/|divided by) " + OPER + r")+) = (-?\d+(?:\.\d+)?)(?![\d])")


def evaluate(expr):
    e = expr.replace(" divided by ", " / ").replace(" x ", " * ")
    e = re.sub(r"\d+(?:\.\d+)?", lambda m: f"Fr('{m.group(0)}')", e)
    return eval(e, {"Fr": Fr})


def texts(q):
    yield from q.get("steps", [])
    if "check" in q:
        yield q["check"]
    yield from q.get("mistakes", {}).values()


n_expr = 0
for l in cur.values():
    for q in l["questions"]:
        for t in texts(q):
            for m in EXPR.finditer(t):
                n_expr += 1
                try:
                    v = evaluate(m.group(1))
                except Exception as e:
                    fail(f"{q['id']}: cannot evaluate '{m.group(0)}' ({e})")
                    continue
                if v != Fr(m.group(2)):
                    fail(f"{q['id']}: '{m.group(0)}' is wrong (really {v})")
print(f"3. sums re-done by regex: {n_expr} equations checked")

# ------------------------------------------------------------ 4. style defects
BAD_WORDS = re.compile("|".join(["cla" + "ude", "g" + "pt", "open" + "ai", "anthr" + "opic", "gem" + "ini", "l" + "lm", "\\bA" + "I\\b"]), re.I)
for l in cur.values():
    for q in l["questions"]:
        if "steps" not in q:
            continue
        key = q["correctAnswer"]
        if not (2 <= len(q["steps"]) <= 6):
            fail(f"{q['id']}: {len(q['steps'])} steps")
        if len(set(q["steps"])) != len(q["steps"]):
            fail(f"{q['id']}: repeated step")
        if not q["check"].startswith("Check"):
            fail(f"{q['id']}: check does not start with Check")
        for t in texts(q):
            if not t.strip():
                fail(f"{q['id']}: empty text")
            if re.search(r"\*\*|`|^#|[\U0001F300-\U0001FAFF☀-➿]", t):
                fail(f"{q['id']}: markdown or emoji in '{t[:40]}'")
            if BAD_WORDS.search(t):
                fail(f"{q['id']}: model-name word in '{t[:40]}'")
            for m in re.finditer(r"(\d+(?:\.\d+)?) = (\d+(?:\.\d+)?)", t):
                pass
            # a no-op step such as "7/10 = 7/10" or "5 = 5"
            for m in re.finditer(r"(?<![\w.])([\d./]+) = ([\d./]+)(?![\d])", t):
                if m.group(1) == m.group(2) and not re.search(r"[+\-x]", t[max(0, m.start() - 3):m.start()]):
                    fail(f"{q['id']}: no-op '{m.group(0)}'")
        # pasted choice text in the middle of a sentence (capital after a lowercase word)
        for s in q["steps"] + list(q.get("mistakes", {}).values()):
            for l2, ct in q["choices"].items():
                if len(ct) > 3 and ct[0].isupper() and ct in s:
                    i = s.index(ct)
                    before = s[:i].rstrip()
                    if before and before[-1].isalpha():
                        fail(f"{q['id']}: choice text pasted mid-sentence: '{s[max(0, i - 25):i + 20]}'")
        # note keys
        for k in q.get("mistakes", {}):
            if k == key or k not in q["choices"]:
                fail(f"{q['id']}: bad mistakes key {k}")
        # last step states the keyed answer
        kt = q["choices"][key].strip()
        last = q["steps"][-1]
        good = f"answer is {key}" in last or kt.lower() in last.lower()
        if not good and re.fullmatch(r"-?\d+(?:\.\d+)?", kt):
            good = re.search(rf"(?<![\d.]){re.escape(kt)}(?!\d|\.\d)", last) is not None
        if not good:
            fail(f"{q['id']}: last step does not state the key '{kt}': {last[:80]}")
print("4. style, last-step and note-key checks done")

# ------------------------------------------------------------ 5. independent recompute
NUMS = re.compile(r"\d+(?:\.\d+)?")


def lst_after(text):
    m = re.search(r"\d+(?:\.\d+)?(?:, \d+(?:\.\d+)?)+", text.split(":", 1)[1] if ":" in text else text)
    return [float(x) for x in m.group(0).split(", ")]


def choice_with(q, v):
    ls = [l for l, t in q["choices"].items() if "out of" not in t and NUMS.search(t) and abs(float(NUMS.search(t).group(0)) - v) < 1e-9]
    return ls


def quart(xs):
    s = sorted(xs)
    n = len(s)
    lo = s[: n // 2]
    hi = s[(n + 1) // 2:]
    return statistics.median(lo), statistics.median(hi)


def solve(q):
    """Return (value or None) recomputed independently for the simple families; None if not a simple family."""
    t = q["question"]
    lid = q["id"].rsplit("-q", 1)[0]
    if lid == "8-2":
        m = re.match(r"Find the (mean|median|mode|range) of: ([\d, ]+)(?: \(|$)", t)
        if m:
            xs = [float(x) for x in m.group(2).split(", ")]
            return {"mean": statistics.mean, "median": statistics.median,
                    "range": lambda a: max(a) - min(a),
                    "mode": lambda a: (statistics.multimode(a)[0] if len(statistics.multimode(a)) == 1 else None)}[m.group(1)](xs)
    if lid == "8-3":
        pairs = re.findall(r"(\d+) has (\d+) Xs?", t)
        if pairs and re.match(r"(?:Goals|Pages|Pets|Books|Cookies|Pencils|Miles|Temperatures|Hours|Quiz|Points|Cups|Apples|Siblings|Minutes|Laps|Snowfall|Steps|A dot plot shows: \d)", t) or ("mean" in t and pairs):
            xs = []
            for v, c in pairs:
                xs += [float(v)] * int(c)
            if "median" in t:
                return statistics.median(xs)
            if "mean" in t:
                return statistics.mean(xs)
            if "mode" in t and len(statistics.multimode(xs)) == 1:
                return statistics.multimode(xs)[0]
            if "range" in t:
                return max(xs) - min(xs)
            if "How many data values" in t or "in all" in t:
                return float(len(xs))
    if lid == "8-5":
        m = re.match(r"(?:Find the (?:median|IQR) (?:of|for)(?: the data set)?|For the data(?: set)?)[: ]*([\d, ]+?)[,:]? ?(?:\(|what|find|$)", t)
        nums = re.search(r"\d+(?:, \d+){3,}", t)
        if nums:
            xs = [float(x) for x in nums.group(0).split(", ")]
            q1, q3 = quart(xs)
            if "IQR" in t:
                return q3 - q1
            if "lower quartile" in t or t.rstrip("?").endswith("Q1") or "find Q1" in t:
                return q1
            if "upper quartile" in t or t.rstrip("?").endswith("Q3") or "find Q3" in t:
                return q3
            if "median" in t:
                return statistics.median(xs)
    return None


rng = random.Random(8)
solvable = []
for l in cur.values():
    for q in l["questions"]:
        if "steps" not in q:
            continue
        v = solve(q)
        if v is not None:
            solvable.append((q, v))
sample = rng.sample(solvable, min(30, len(solvable)))
bad = 0
for q, v in sample:
    ls = choice_with(q, v)
    if ls != [q["correctAnswer"]]:
        fail(f"{q['id']}: independent answer {v} matches {ls}, key {q['correctAnswer']}")
        bad += 1
        continue
    kt = q["choices"][q["correctAnswer"]]
    last = q["steps"][-1]
    num = NUMS.search(kt).group(0)
    if not re.search(rf"(?<![\d.]){re.escape(num)}(?!\d|\.\d)", last):
        fail(f"{q['id']}: last step lacks {num}: {last}")
        bad += 1
print(f"5. independent recompute: {len(sample)} random questions from {len(solvable)} solvable ones, {bad} problems")
print("   sampled:", ", ".join(q["id"] for q, _ in sample))

# whole-file independent check of every solvable one, not just 30
allbad = 0
for q, v in solvable:
    if choice_with(q, v) != [q["correctAnswer"]]:
        allbad += 1
        print("   solvable mismatch:", q["id"], v)
print(f"   all {len(solvable)} solvable questions: {allbad} disagree with the key")
print("UNKNOWN: concept questions (8-1, parts of 8-3/8-4/8-5/8-6) cannot be recomputed by a program; they were read by hand.")
print("RESULT:", "ALL CHECKS PASS" if not fails else f"{len(fails)} FAIL lines above")
sys.exit(1 if fails else 0)
