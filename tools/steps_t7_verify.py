"""Verify data/books/math-practice/t7.json after steps_t7_run.py.
1. file parses, 40 questions per lesson, nothing that existed at HEAD changed;
2. counts per lesson;
3. every equation written inside steps / checks / notes is re-done by a separate regex evaluator;
4. 30 random questions are recomputed independently from the question text (computational ones) and
   printed in full (the rest) so they can be read.
Run: python3 tools/steps_t7_verify.py"""
import json
import os
import random
import re
import subprocess
import sys
from fractions import Fraction as F

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REL = "data/books/math-practice/t7.json"
cur = json.load(open(os.path.join(ROOT, REL), encoding="utf8"))
head = json.loads(subprocess.run(["git", "show", "HEAD:" + REL], cwd=ROOT, capture_output=True, text=True).stdout)
problems = []

# ---- 1. nothing pre-existing changed ----
assert list(cur) == list(head), "lesson list changed"
ADDED = {"steps", "check", "mistakes"}
for lid in head:
    assert {k: v for k, v in cur[lid].items() if k != "questions"} == {k: v for k, v in head[lid].items() if k != "questions"}, lid
    assert len(cur[lid]["questions"]) == len(head[lid]["questions"]) == 40, lid
    for qc, qh in zip(cur[lid]["questions"], head[lid]["questions"]):
        for k, v in qh.items():
            assert qc[k] == v, (qc["id"], k)
        extra = set(qc) - set(qh)
        assert extra <= ADDED, (qc["id"], extra)
        assert list(qc)[: len(qh)] == list(qh), ("key order", qc["id"])
print("1. parses; 8 lessons x 40; no existing field changed: OK")

# ---- 2. counts ----
print("2. lesson: steps / check / >=1 mistake note / total notes")
for lid, v in cur.items():
    qs = v["questions"]
    s = sum("steps" in q for q in qs)
    c = sum("check" in q for q in qs)
    m = sum(bool(q.get("mistakes")) for q in qs)
    n = sum(len(q.get("mistakes", {})) for q in qs)
    print(f"   {lid}: {s} / {c} / {m} / {n}")
    for q in qs:
        assert 2 <= len(q["steps"]) <= 6 and all(x.strip() for x in q["steps"]), q["id"]
        assert q["check"].startswith("Check") and q["check"].strip(), q["id"]
        for L in q.get("mistakes", {}):
            assert L in q["choices"] and L != q["correctAnswer"], q["id"]

# ---- 3. equations ----
SEG = re.compile(r"(?<![\w.])-?[\d(][\d\s.()+\-x/=]*[\d)]")


def ev(expr):
    e = expr.strip().replace("x", "*")
    if not e or re.search(r"[^\d\s.()+\-*/]", e):
        return None
    e = re.sub(r"(\d+(?:\.\d+)?)", r'F("\1")', e)
    try:
        # safe: the text was checked above to hold only digits, spaces, dots, + - * / and brackets
        return eval(e, {"F": F, "__builtins__": {}})
    except Exception:
        return None


texts = []
for lid, v in cur.items():
    for q in v["questions"]:
        for i, s in enumerate(q["steps"]):
            texts.append((q["id"], f"step{i + 1}", s))
        texts.append((q["id"], "check", q["check"]))
        for L, s in q.get("mistakes", {}).items():
            texts.append((q["id"], f"note{L}", s))
n_eq = n_bad = n_unparsed = 0
for qid, where, s in texts:
    for seg in SEG.findall(re.sub(r"\.(\s|$)", r" | \1", s)):
        if "=" not in seg:
            continue
        parts = [p for p in seg.split("=")]
        vals = [ev(p) for p in parts]
        if any(x is None for x in vals):
            n_unparsed += 1
            problems.append(("UNPARSED", qid, where, seg))
            continue
        n_eq += 1
        if len(set(vals)) != 1:
            n_bad += 1
            problems.append(("WRONG SUM", qid, where, seg, [str(x) for x in vals]))
print(f"3. equations re-done: {n_eq}, wrong: {n_bad}, could not parse: {n_unparsed}")

# ---- 4. independent recompute ----
def num(s):
    return F(s.replace("½", "1/2"))


def indep(lid, q):
    """Recompute the answer from the question text with separate logic. Returns a number or None."""
    t = q["question"].replace("½", "1/2")
    nums = [num(x) for x in re.findall(r"-?\d+(?:\.\d+)?(?:/\d+)?", t)]
    if lid == "7-3":
        if "an area of" in t:
            A = num(re.search(r"an area of (\d+)", t).group(1))
            other = nums[1]
            return 2 * A / other
        if t.startswith("What is the area") or "area" in t and "base" in t and "height" in t:
            b = num(re.search(r"base (?:of )?([\d.]+)", t).group(1))
            h = num(re.search(r"height (?:of )?([\d.]+)", t).group(1))
            return b * h / 2
    if lid == "7-8":
        m = re.findall(r"(\d+(?:\.\d+)?(?:/\d+)?) ?(?:in|ft|cm)?(?: by |, | long, | wide, and )", t)
        dims = re.findall(r"(\d+(?:\.\d+)?(?:/\d+)?)", t)
        if "by" in t and len(dims) == 3:
            p = F(1)
            for d in dims:
                p *= num(d)
            return p
        if "storage bin" in t and len(dims) == 3:
            p = F(1)
            for d in dims:
                p *= num(d)
            return p
    if lid == "7-6" and "surface area of a rectangular prism" in t and len(nums) == 3:
        a, b, c = nums
        return 2 * (a * b + a * c + b * c)
    if lid == "7-6" and "surface area of a cube" in t:
        return 6 * nums[0] ** 2
    if lid == "7-2" and t.startswith("What is the distance between"):
        (x1, y1, x2, y2) = nums[:4]
        return abs(x1 - x2) + abs(y1 - y2)
    if lid == "7-7" and "square pyramid has a base that is" in t and "total" not in t and "sloped" not in t:
        s = nums[0]
        f = nums[-1] if "area" in t else None
        mm = re.search(r"area (\d+)", t)
        return s * s + 4 * num(mm.group(1))
    if lid == "7-4" and "cut out" in t:
        a, b, c, d = nums[:4]
        return a * b - c * d
    return None


random.seed(20261210)
pool = [(lid, q) for lid, v in cur.items() for q in v["questions"]]
sample = random.sample(pool, 30)
auto = manual = 0
print("4. independent re-check of 30 random questions")
for lid, q in sample:
    key = q["choices"][q["correctAnswer"]]
    r = indep(lid, q)
    last = q["steps"][-1]
    if r is not None:
        kn = re.match(r"-?\d+(?:\.\d+)?(?:/\d+)?", key.replace("½", "1/2")).group(0)
        ok = num(kn) == r and kn in last
        auto += 1
        print(f"   [auto] {q['id']}: key {key!r}, recomputed {r}, last step has key: {'OK' if ok else 'FAIL'}")
        if not ok:
            problems.append(("INDEP", q["id"], key, str(r)))
    else:
        manual += 1
        print(f"   [read] {q['id']}: {q['question']}\n          key {q['correctAnswer']}: {key}\n          steps: {q['steps']}\n          check: {q['check']}\n          notes: {q.get('mistakes')}")

print(f"   auto {auto}, to read by hand {manual}")
print("PROBLEMS:", len(problems))
for p in problems[:40]:
    print("  ", p)
sys.exit(1 if problems else 0)
