"""Add steps / check / mistakes to data/books/math-practice/t6.json.
Run from the repo root: python3 tools/steps_t6_run.py [--dry]"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from steps_t6_common import build_mistakes, find_letter  # noqa: E402
from steps_t6_gen import GENS, order_cands  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
PATH = "data/books/math-practice/t6.json"
# always start from the committed file so a re-run never stacks on earlier output
orig_text = subprocess.check_output(["git", "show", "HEAD:" + PATH], cwd=ROOT, text=True)
data = json.loads(orig_text)

skipped = []
stats = {}
for lid, lesson in data.items():
    gen = GENS[lid]
    st = {"n": 0, "steps": 0, "mist": 0}
    for q in lesson["questions"]:
        st["n"] += 1
        try:
            steps, check, cands, ak = gen(q)
        except Exception as e:  # report, never guess
            skipped.append((lid, q["id"], q["correctAnswer"], "generator error: %r" % (e,)))
            continue
        if isinstance(cands, tuple) and cands and cands[0] == "ORDER":
            cands = order_cands(q, cands[1], cands[2])
        hits = find_letter(q, ak)
        if hits != [q["correctAnswer"]]:
            skipped.append((lid, q["id"], q["correctAnswer"],
                            "computed %r matches %r" % (ak, hits)))
            continue
        assert steps and all(s.strip() for s in steps) and 2 <= len(steps) <= 6, (q["id"], steps)
        mist = build_mistakes(q, cands)
        q["steps"] = steps
        q["check"] = check
        if mist:
            q["mistakes"] = mist
            st["mist"] += 1
        st["steps"] += 1
    stats[lid] = st

print(stats)
print("skipped:", len(skipped))
for s in skipped:
    print(" ", s)
if "--dry" not in sys.argv:
    out = os.path.join(ROOT, PATH)
    with open(out, "w") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False))
    print("written", out)
