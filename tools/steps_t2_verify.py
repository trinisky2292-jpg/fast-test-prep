"""Independent verifier for t2.json worked answers. Does not import the generators.
Usage: python3 tools/steps_t2_verify.py [seed]"""
import json
import os
import random
import re
import subprocess
import sys
from fractions import Fraction

ROOT = os.path.join(os.path.dirname(__file__), "..")
PATH = "data/books/math-practice/t2.json"
new = json.load(open(os.path.join(ROOT, PATH)))
old = json.loads(subprocess.check_output(["git", "show", "HEAD:" + PATH], cwd=ROOT))

problems = []

# 1. nothing pre-existing changed, same shape
assert list(new) == list(old), "lesson keys changed"
for k in old:
    for f in old[k]:
        if f != "questions":
            assert new[k][f] == old[k][f], (k, f)
    assert len(new[k]["questions"]) == len(old[k]["questions"]), k
    for qo, qn in zip(old[k]["questions"], new[k]["questions"]):
        for f, v in qo.items():
            assert qn[f] == v, (qo["id"], f)
        extra = set(qn) - set(qo)
        assert extra <= {"steps", "check", "mistakes"}, (qo["id"], extra)
print("no pre-existing field changed: OK")

# 2. counts
print("lesson  n  steps check mistakes")
for k, v in new.items():
    qs = v["questions"]
    print(k, len(qs), sum("steps" in q for q in qs), sum("check" in q for q in qs), sum(bool(q.get("mistakes")) for q in qs))

# 3. re-do every sum written inside the steps
N_ = r"\d+(?:\.\d+)?(?:/\d+)?"
OP = r"(?:\(-?" + N_ + r"\)|-?" + N_ + r")"
EX = re.compile(OP + r"(?: [-+x/] " + OP + r")+ = (-?" + N_ + r")(?![\d/])")
EXP = re.compile(OP + r"(?: [-+x/] " + OP + r")+")


def val(tok):
    return Fraction(tok.strip("()"))


def calc(expr):
    parts = expr.split(" ")
    r = val(parts[0])
    for i in range(1, len(parts), 2):
        o, t = parts[i], val(parts[i + 1])
        r = r + t if o == "+" else r - t if o == "-" else r * t if o == "x" else r / t
    return r


n_sums = 0
for k, v in new.items():
    for q in v["questions"]:
        texts = q.get("steps", []) + [q.get("check", "")] + list((q.get("mistakes") or {}).values())
        for tx in texts:
            for m in EX.finditer(tx):
                full = m.group(0)
                left = full.rsplit(" = ", 1)[0]
                n_sums += 1
                if calc(left) != Fraction(m.group(1)):
                    problems.append((q["id"], "sum wrong", full))
print("sums re-done:", n_sums)

# 4. last step states the keyed answer; mistakes letters are wrong choices
for k, v in new.items():
    for q in v["questions"]:
        kt = q["choices"][q["correctAnswer"]]
        last = q["steps"][-1]
        numeric = not any(w in kt for w in (" is ", " and ", " > ", " < ", " or ", ", ")) and re.match(r"[-+]?\d", kt)
        if numeric:
            num = re.match(r"[-+]?\d+(?:\.\d+)?(?:/\d+)?", kt).group(0).lstrip("+")
            if num not in last:
                problems.append((q["id"], "last step lacks key number", kt, last))
        elif kt.lower() not in last.lower():
            problems.append((q["id"], "last step lacks key text", kt, last))
        for l, msg in (q.get("mistakes") or {}).items():
            assert l in q["choices"] and l != q["correctAnswer"]
            assert msg.strip().endswith((".", "?")), (q["id"], msg)

# 5. banned content
blob = json.dumps(new)
for bad in ["Claude", "GPT", "Anthropic", "OpenAI", "—"]:
    if bad in json.dumps({q["id"]: [q.get("steps"), q.get("check"), q.get("mistakes")] for v in new.values() for q in v["questions"]}):
        problems.append(("banned text", bad))

# 6. independent recompute of 30 random questions (expression questions via eval)
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7
rnd = random.Random(seed)
allq = [q for v in new.values() for q in v["questions"]]
sample = rnd.sample(allq, 30)
ok = 0
unchecked = []
for q in sample:
    t = q["question"]
    m = EXP.search(t) if not t.startswith("Which") else None
    kt = q["choices"][q["correctAnswer"]]
    kv = re.search(r"-?\d+(?:\.\d+)?(?:/\d+)?", kt)
    if m and kv:
        got = calc(m.group(0))
        size = "take the size" in t
        got = abs(got) if size else got
        if got == Fraction(kv.group(0)):
            ok += 1
        else:
            problems.append((q["id"], "recompute differs", t, kt, str(got)))
    else:
        unchecked.append(q["id"])
print("random 30: expression recomputed OK =", ok, " not expression-type (read by eye):", unchecked)
for q in sample:
    if q["id"] in unchecked:
        print("\n", q["id"], q["question"], q["choices"], "KEY", q["correctAnswer"])
        for s in q["steps"]:
            print("   -", s)
        print("   check:", q["check"])
        print("   mistakes:", q.get("mistakes"))

print("\nPROBLEMS:", len(problems))
for p in problems:
    print(p)
