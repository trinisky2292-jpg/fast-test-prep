"""Verify t4.json after steps_t4_run.py. Prints counts and any problem; exit 1 on a failure."""
import json
import random
import re
import subprocess
from fractions import Fraction

PATH = "/Users/serviceprobot/Desktop/fast-test-prep/data/books/math-practice/t4.json"
REPO = "/Users/serviceprobot/Desktop/fast-test-prep"
d = json.load(open(PATH))
head = json.loads(subprocess.check_output(["git", "show", "HEAD:data/books/math-practice/t4.json"], cwd=REPO))
bad = []
NEW = {"steps", "check", "mistakes"}

# 1. structure and untouched fields
assert list(d) == list(head)
for lid in head:
    assert len(d[lid]["questions"]) == 40, lid
    assert d[lid]["learn"] == head[lid]["learn"]
    assert set(d[lid]) == set(head[lid])
    for a, b in zip(d[lid]["questions"], head[lid]["questions"]):
        for k in b:
            if a[k] != b[k]:
                bad.append(("CHANGED FIELD", a["id"], k))
        extra = set(a) - set(b)
        if extra != NEW:
            bad.append(("FIELDS", a["id"], sorted(extra)))

# 2. counts and shape
for lid in d:
    qs = d[lid]["questions"]
    ns = sum(1 for q in qs if q.get("steps"))
    nc = sum(1 for q in qs if q.get("check"))
    nm = sum(1 for q in qs if q.get("mistakes"))
    print(lid, "steps", ns, "check", nc, "with-mistakes", nm, "total mistake notes", sum(len(q["mistakes"]) for q in qs))
    for q in qs:
        st, ck, mi = q["steps"], q["check"], q["mistakes"]
        if not 2 <= len(st) <= 6:
            bad.append(("STEPCOUNT", q["id"]))
        if any(not s.strip() for s in st):
            bad.append(("EMPTY", q["id"]))
        if not ck.startswith("Check"):
            bad.append(("CHECK", q["id"]))
        if q["correctAnswer"] in mi:
            bad.append(("KEYNOTE", q["id"]))
        if any(k not in q["choices"] for k in mi):
            bad.append(("LETTER", q["id"]))
        kt = q["choices"][q["correctAnswer"]]
        last = st[-1]
        if kt.lower() not in last.lower():
            bad.append(("LAST STEP LACKS KEY", q["id"], last, kt))
        for s in st + [ck] + list(mi.values()):
            if re.search(r"(\w) = \1\b", s) and re.search(r"\b(\d+/\d+) = \1\b", s):
                bad.append(("DO-NOTHING", q["id"], s))
            if re.search(r"(?<![.?!:'\"]) (Add|Subtract|Multiply|Divide|Yes|No|Open|Closed|They)\b(?! circle)", s) and not re.search(r"answer is (Yes|No)\.", s):
                bad.append(("MIDCAP", q["id"], s))
        # a wrong choice with the same value as the key
        # (reported, not fixed)

# 3. independent re-check of every arithmetic statement "a op b = c" in steps, checks and notes
PAT = re.compile(r"(?<![\w./])(-?\d+(?:\.\d+)?(?:/\d+)?) ([+\-x/]) (-?\d+(?:\.\d+)?(?:/\d+)?) = (-?\d+(?:\.\d+)?(?:/\d+)?)(?![\d./]*\w)")


def num(t):
    return Fraction(t)


checked = 0
for lid in d:
    for q in d[lid]["questions"]:
        for s in q["steps"] + [q["check"]] + list(q["mistakes"].values()):
            for m in PAT.finditer(s):
                a, op, b, c = m.groups()
                if re.search(r"[+\-x/] $", s[:m.start()]) or re.match(r" [+\-x/] ", s[m.end():]):
                    continue  # part of a longer chain such as 3 x 3 + 1 = 9 + 1 = 10, checked as its own links
                try:
                    a_, b_, c_ = num(a), num(b), num(c)
                except Exception:
                    continue
                if op == "/" and b_ == 0:
                    continue
                r = {"+": a_ + b_, "-": a_ - b_, "x": a_ * b_, "/": (a_ / b_ if b_ else None)}[op]
                checked += 1
                if r != c_ and not (op == "/" and abs(float(r) - float(c_)) < 0.006):
                    bad.append(("SUM", q["id"], m.group(0)))
print("sums re-checked", checked)

# 4. wrong choice with same value as key (parsed numbers)
def val(t):
    m = re.fullmatch(r"[a-z] = (-?\d+(?:\.\d+)?(?:/\d+)?)", t)
    return Fraction(m.group(1)) if m else None


for lid in d:
    for q in d[lid]["questions"]:
        kv = val(q["choices"][q["correctAnswer"]])
        if kv is not None:
            for L, t in q["choices"].items():
                if L != q["correctAnswer"] and val(t) == kv:
                    print("NOTE same value as key:", q["id"], L, t)

# 5. independent random re-solve of 30 linear-equation questions from the question text
random.seed(4)
qs = [q for lid in ("4-3", "4-4", "4-5") for q in d[lid]["questions"] if re.match(r"Solve ([a-z]) ([+\-]) (\d+) = (\d+)\.?$", q["question"]) or re.match(r"Solve (\d+)([a-z]) = (\d+)\.?$", q["question"])]
sample = random.sample(qs, min(30, len(qs)))
ok = 0
for q in sample:
    m = re.match(r"Solve ([a-z]) ([+\-]) (\d+) = (\d+)\.?$", q["question"])
    if m:
        c, r = int(m.group(3)), int(m.group(4))
        ans = r - c if m.group(2) == "+" else r + c
    else:
        m = re.match(r"Solve (\d+)([a-z]) = (\d+)\.?$", q["question"])
        ans = Fraction(int(m.group(3)), int(m.group(1)))
    kt = q["choices"][q["correctAnswer"]]
    if val(kt) == ans and re.search(rf"= {re.escape(kt.split('= ')[1])}\.?$", q["steps"][-1].rstrip('.')+'.' ) or kt in q["steps"][-1]:
        ok += 1
    else:
        bad.append(("RESOLVE", q["id"], kt, str(ans)))
print("independent re-solve", ok, "of", len(sample))

print("PROBLEMS", len(bad))
for b in bad[:60]:
    print(b)
raise SystemExit(1 if bad else 0)
