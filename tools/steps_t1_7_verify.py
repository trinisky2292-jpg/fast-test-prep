"""Independent verifier for lesson 1-7 of t1.json. Does not import the generator.
Usage: python3 tools/steps_t1_7_verify.py [seed]"""
import json
import os
import random
import re
import subprocess
import sys
from fractions import Fraction as F

ROOT = os.path.join(os.path.dirname(__file__), "..")
PATH = "data/books/math-practice/t1.json"
new = json.load(open(os.path.join(ROOT, PATH)))
old = json.loads(subprocess.check_output(["git", "show", "HEAD:" + PATH], cwd=ROOT))
LES = "1-7"
problems = []

# 1. nothing pre-existing changed. Lessons 1-1..1-6 compared in full (incl. their steps).
assert list(new) == list(old)
for k in old:
    if k != LES:
        assert new[k] == old[k], "lesson %s differs" % k
for f in old[LES]:
    if f != "questions":
        assert new[LES][f] == old[LES][f], f
assert len(new[LES]["questions"]) == len(old[LES]["questions"]) == 40
for qo, qn in zip(old[LES]["questions"], new[LES]["questions"]):
    for f, v in qo.items():
        assert qn[f] == v, (qo["id"], f)
    assert set(qn) - set(qo) <= {"steps", "check", "mistakes"}, qo["id"]
print("lessons 1-1..1-6 identical; 1-7 pre-existing fields identical: OK")

qs = new[LES]["questions"]
print("1-7: n=%d steps=%d check=%d mistakes=%d" % (
    len(qs), sum("steps" in q for q in qs), sum("check" in q for q in qs), sum(bool(q.get("mistakes")) for q in qs)))

# 2. independent answers, written from the question text (not the generator's tables)
X = {
    1: F(3, 4) / F(1, 8), 2: F("1.25") * 4, 3: F(20) - F("7.45"), 4: F(1, 2) * F(2, 3),
    5: F("2.5") * 6, 6: (4 + F(1, 2)) / F(3, 4), 7: F("8.40") / 3, 8: F("3.5") * 2,
    9: F(5, 6) - F(1, 3), 10: F("0.75") * 8, 11: 2 / F(1, 8), 12: F("0.85") * 5,
    13: F(50) - F("18.75"), 14: F(3, 4) * 2, 15: F("1.2") * 5, 16: 6 / F(3, 4),
    17: F("26") / 4, 18: F("2.5") * 4, 19: F(7, 8) - F(1, 4), 20: F("0.2") * 15,
    21: F("3.25") * 8, 22: (2 + F(1, 2)) / F(1, 2), 23: F("12.5") * 3, 24: (F("0.6") + F("0.6")) * 5,
    25: F(3, 4) / 3, 26: F("3.2") + F("4.8"), 27: (1 + F(1, 2)) * 4, 28: (5 + F(1, 4)) / F(3, 4),
    29: 10 - F("1.5") * F("2.5"), 30: F(2, 3) * 24, 31: "division", 32: F("45.6") / 4,
    33: F("0.25") * 6, 34: (4 + F(1, 2)) - (1 + F(3, 4)), 35: F("0.15") * 20, 36: F(2, 3) * F(3, 4),
    37: F("2.25") - F("1.5"), 38: F("4.5") + F("3.25") + F("2.75"), 39: (2 + F(1, 4)) / F(3, 8), 40: F("13.5") * 6,
}


def cval(t):
    t = t.replace("$", "")
    m = re.match(r"\s*(\d+) (\d+)/(\d+)", t)
    if m:
        return int(m[1]) + F(int(m[2]), int(m[3]))
    m = re.match(r"\s*(\d+/\d+)", t)
    if m:
        return F(m[1])
    m = re.match(r"\s*(\d+(?:\.\d+)?)", t)
    return F(m[1]) if m else None


def shown(t):
    """The number text of a choice, e.g. '$5.00' -> '5.00', '1 1/2 cups' -> '1 1/2'."""
    m = re.match(r"\s*\$?(\d+ \d+/\d+|\d+/\d+|\d+(?:\.\d+)?)", t)
    return m[1] if m else None


for q in qs:
    n = int(q["id"].split("q")[-1])
    key = q["choices"][q["correctAnswer"]]
    if X[n] == "division":
        assert key.lower() == "division"
        assert "division" in q["steps"][-1].lower()
    else:
        if cval(key) != X[n]:
            problems.append((q["id"], "key disagrees", key, X[n]))
        num = shown(key)
        if num not in q["steps"][-1]:
            problems.append((q["id"], "last step lacks keyed answer", num, q["steps"][-1]))
    assert 2 <= len(q["steps"]) <= 6 or len(q["steps"]) == 3, q["id"]
    assert q["check"].strip()
    for letter in q.get("mistakes", {}):
        if letter == q["correctAnswer"] or letter not in q["choices"]:
            problems.append((q["id"], "bad mistake letter", letter))
print("keys and last steps re-checked for all 40")

# 3. re-do every sum written in steps, checks and notes
N_ = r"\d+(?:\.\d+)?(?:/\d+)?"
EX = re.compile(N_ + r"(?: [-+x/] " + N_ + r")+ = (" + N_ + r")(?![\d/])")


def calc(expr):
    p = expr.split(" ")
    r = F(p[0])
    for i in range(1, len(p), 2):
        t = F(p[i + 1])
        r = r + t if p[i] == "+" else r - t if p[i] == "-" else r * t if p[i] == "x" else r / t
    return r


n_sums = 0
for q in qs:
    for tx in q["steps"] + [q["check"]] + list(q.get("mistakes", {}).values()):
        assert "  " not in tx and tx == tx.strip() and tx
        for m in EX.finditer(tx):
            n_sums += 1
            left = m[0].rsplit(" = ", 1)[0]
            if calc(left) != F(m[1]):
                problems.append((q["id"], "sum wrong", m[0]))
        if re.search(r"[☀-➿\U0001F300-\U0001FAFF*#]", tx):
            problems.append((q["id"], "emoji/markdown", tx))
        if re.search(r"(?i)\b(claude|gpt|openai|anthropic)\b", tx):
            problems.append((q["id"], "model name", tx))
print("sums re-done:", n_sums)

# 4. mistake notes: each letter's value must be a real wrong value distinct from the key
for q in qs:
    for letter in q.get("mistakes", {}):
        if cval(q["choices"][letter]) == cval(q["choices"][q["correctAnswer"]]):
            print("NOTE: %s %s has same value as key (see report)" % (q["id"], letter))

# 5. random re-check of 30
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7
random.seed(seed)
pick = random.sample(qs, 30)
bad = 0
for q in pick:
    n = int(q["id"].split("q")[-1])
    key = q["choices"][q["correctAnswer"]]
    if X[n] != "division" and (cval(key) != X[n] or shown(key) not in q["steps"][-1]):
        bad += 1
print("random 30 (seed %d): %d bad" % (seed, bad))
print("PROBLEMS:", problems if problems else "none")
