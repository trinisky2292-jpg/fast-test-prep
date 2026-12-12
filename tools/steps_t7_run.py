"""Fill steps / check / mistakes for every question of data/books/math-practice/t7.json.
Run: python3 tools/steps_t7_run.py [--dry]"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from steps_t7_common import Mismatch, dump_t7, norm, parse_num  # noqa: E402
from steps_t7_l12 import h71, h72  # noqa: E402
from steps_t7_l34 import h73, h74  # noqa: E402
from steps_t7_l5 import h75  # noqa: E402
from steps_t7_l678 import h76, h77, h78  # noqa: E402

PATH = os.path.join(os.path.dirname(__file__), "..", "data", "books", "math-practice", "t7.json")
HANDLERS = {"7-1": h71, "7-2": h72, "7-3": h73, "7-4": h74, "7-5": h75, "7-6": h76, "7-7": h77, "7-8": h78}


def last_step_states_answer(q, last):
    kt = q["choices"][q["correctAnswer"]]
    n = parse_num(kt)
    if n is not None and re.match(r"\s*-?\d", kt):
        m = re.match(r"-?\d+(?:\.\d+)?(?:/\d+)?", kt.strip().replace("½", "1/2")).group(0)
        return m in last
    kk = kt.lower().replace("\u00d7", "x").replace("\u00bd", "1/2").rstrip(".")
    return kk in last.lower().replace("\u00d7", "x")


def main():
    data = json.load(open(PATH, encoding="utf8"))
    skipped, weak = [], []
    done = 0
    for lesson, v in data.items():
        for q in v["questions"]:
            if "steps" in q:
                continue
            try:
                res = HANDLERS[lesson](q)
            except Mismatch as e:
                skipped.append((lesson, q["id"], str(e)))
                continue
            assert 2 <= len(res["steps"]) <= 6, (q["id"], len(res["steps"]))
            assert res["check"].startswith("Check"), q["id"]
            if not last_step_states_answer(q, res["steps"][-1]):
                weak.append((q["id"], res["steps"][-1], q["choices"][q["correctAnswer"]]))
            m = {k: s for k, s in res["mistakes"].items() if s}
            assert all(k in q["choices"] and k != q["correctAnswer"] for k in m), q["id"]
            q["steps"] = res["steps"]
            q["check"] = res["check"]
            if m:
                q["mistakes"] = m
            done += 1
    print("filled", done, "skipped", len(skipped), "last-step-weak", len(weak))
    for s in skipped:
        print("SKIP", s)
    for w in weak:
        print("WEAK", w)
    if "--dry" not in sys.argv:
        with open(PATH, "w", encoding="utf8") as f:
            f.write(dump_t7(data))


if __name__ == "__main__":
    main()
