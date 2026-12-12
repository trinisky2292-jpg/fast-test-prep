"""Independent verifier for t6.json worked answers. Does not import the generators.
Usage: python3 tools/steps_t6_verify.py [seed]"""
import json
import os
import random
import re
import subprocess
import sys
from fractions import Fraction as F

ROOT = os.path.join(os.path.dirname(__file__), "..")
PATH = "data/books/math-practice/t6.json"
new = json.load(open(os.path.join(ROOT, PATH)))
old = json.loads(subprocess.check_output(["git", "show", "HEAD:" + PATH], cwd=ROOT))
problems = []

# 1. nothing pre-existing changed
assert list(new) == list(old)
for k in old:
    assert set(new[k]) == set(old[k]), k
    assert new[k]["learn"] == old[k]["learn"], k
    assert len(new[k]["questions"]) == len(old[k]["questions"]) == 40, k
    for qo, qn in zip(old[k]["questions"], new[k]["questions"]):
        for f, v in qo.items():
            assert qn[f] == v, (qo["id"], f)
        assert list(qn)[: len(qo)] == list(qo), qo["id"]
        extra = set(qn) - set(qo)
        assert extra <= {"steps", "check", "mistakes"}, (qo["id"], extra)
print("file parses, 40 per lesson, no pre-existing field changed: OK")

# 2. counts
print("lesson  n  steps check mistakes")
for k, v in new.items():
    qs = v["questions"]
    print(k, len(qs), sum("steps" in q for q in qs), sum("check" in q for q in qs),
          sum(bool(q.get("mistakes")) for q in qs))

# 3. every sum / equality chain written in steps, checks and notes
NUM = r"\$?\d[\d,]*(?:\.\d+)?%?"
TERM = NUM + r"(?:(?: [x+\-] |/| / )" + NUM + r")*"
CHAIN = re.compile(r"(?<![\d/.,])" + TERM + r"(?: = " + TERM + r")+(?!\d|\.\d|/\d)")


def ev(term):
    e = term.replace(",", "").replace("$", "")
    e = re.sub(r"(\d[\d.]*)(%?)", lambda m: f"(F('{m.group(1)}')/100)" if m.group(2) else f"F('{m.group(1)}')", e)
    e = e.replace(" x ", "*")
    # safe: e contains only F(...) calls, digits, dots, * / + - ( ) after the substitutions above
    return eval(e, {"F": F, "__builtins__": {}})


n_chains = 0
for k, v in new.items():
    for q in v["questions"]:
        texts = q.get("steps", []) + [q.get("check", "")] + list((q.get("mistakes") or {}).values())
        for tx in texts:
            for m in CHAIN.finditer(tx):
                terms = m.group(0).split(" = ")
                n_chains += 1
                vals = [ev(t) for t in terms]
                if any(x != vals[0] for x in vals):
                    problems.append((q["id"], "chain wrong", m.group(0), [str(x) for x in vals]))
print("sums/equalities re-done:", n_chains)

# 4. style and keyed-answer checks
def norm(s):
    return s.replace(",", "").replace("$", "").lower()


for k, v in new.items():
    for q in v["questions"]:
        st = q["steps"]
        if not (2 <= len(st) <= 6) or any(not s.strip() for s in st):
            problems.append((q["id"], "steps length/empty"))
        if not q["check"].strip():
            problems.append((q["id"], "empty check"))
        ans_txt = norm(q["choices"][q["correctAnswer"]])
        if ans_txt not in norm(st[-1]):
            problems.append((q["id"], "last step lacks keyed answer", st[-1], ans_txt))
        for s in st:
            if re.fullmatch(r".*?\b(\d+(?:\.\d+)?)\b = \1\b.*", s.split(": ")[-1]) and " x " not in s:
                problems.append((q["id"], "possible empty step", s))
            if re.search(r"(?<=[a-z] )[A-Z][a-z]+", re.sub(r"(Percent|Half|Check|First|Add|Divide|Multiply)", "", s)):
                problems.append((q["id"], "mid-sentence capital", s))
        for L, note in (q.get("mistakes") or {}).items():
            if L == q["correctAnswer"] or L not in q["choices"]:
                problems.append((q["id"], "bad mistake letter", L))
                continue
            head = norm(q["choices"][L])
            if head.endswith(" times"):
                head = head[:-6]
            if not note.lower().startswith(("this ", "per ", "it ")) and head.split(" ")[0] not in norm(note)[:60]:
                problems.append((q["id"], "note does not mention its choice", L, note[:60]))
            if re.search(r"[a-z] (The|A|An) [a-z]+ (is|means)", note) and False:
                pass

# 5. independent re-solve of random questions
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 6
random.seed(seed)
allq = [q for v in new.values() for q in v["questions"]]


def solve(t):
    """Return a Fraction (value of the answer) or None if I cannot solve it by formula."""
    m = re.match(r"What is (\d+)% of (\d+)", t)
    if m:
        return F(int(m.group(1)) * int(m.group(2)), 100)
    m = re.match(r"(\d+) is (\d+)% of what number", t)
    if m:
        return F(int(m.group(1)) * 100, int(m.group(2)))
    m = re.match(r"Write ([\d.]+)% as a decimal", t)
    if m:
        return F(m.group(1)) / 100
    m = re.match(r"Write ([\d.]+) as a percent", t)
    if m:
        return F(m.group(1)) * 100
    m = re.match(r"Write (\d+)/(\d+) as a percent", t)
    if m:
        return F(int(m.group(1)), int(m.group(2))) * 100
    m = re.match(r"Write (\d+)/100 as a percent", t)
    if m:
        return F(m.group(1))
    m = re.match(r"If 10% of (\d+) is (\d+), what is (\d+)% of", t)
    if m:
        return F(int(m.group(2)) * int(m.group(3)), 10)
    m = re.match(r"Estimate a (\d+)% tip on a \$(\d+)", t)
    if m:
        return F(int(m.group(1)) * int(m.group(2)), 100)
    return None


def choice_val(c):
    c = c.replace(",", "").replace("$", "")
    m = re.fullmatch(r"([\d.]+)%?", c)
    return F(m.group(1)) if m else None


hand = []
auto = 0
sample = random.sample(allq, 30)
for q in sample:
    r = solve(q["question"])
    if r is None:
        hand.append(q)
        continue
    cv = choice_val(q["choices"][q["correctAnswer"]])
    if cv != r:
        problems.append((q["id"], "independent solve disagrees", str(r), cv))
        continue
    last = q["steps"][-1].replace(",", "").replace("$", "")
    nums = re.findall(r"\d+(?:\.\d+)?", last)
    if not any(F(x) == r for x in nums):
        problems.append((q["id"], "last step lacks solved value", str(r), last))
    auto += 1
print(f"random 30: {auto} re-solved by formula from the question text, {len(hand)} left to read by hand")
for q in hand:
    print("  HAND", q["id"], q["question"], "| key", q["choices"][q["correctAnswer"]])
    print("       last:", q["steps"][-1])

# also solve EVERY formula-solvable question, not only the sample
tot = dis = 0
for q in allq:
    r = solve(q["question"])
    if r is None:
        continue
    tot += 1
    if choice_val(q["choices"][q["correctAnswer"]]) != r:
        dis += 1
        problems.append((q["id"], "formula disagrees with key", str(r)))
print(f"all questions solvable by independent formula: {tot}, disagreeing with key: {dis}")

print("PROBLEMS:", len(problems))
for p in problems:
    print(" ", p)
