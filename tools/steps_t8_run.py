"""Add steps / check / mistakes to every question of data/books/math-practice/t8.json.
Usage: python3 tools/steps_t8_run.py [--dry]
Never changes an existing field. A question whose computed answer disagrees with the key (or that has more than
one defensible answer) is skipped and reported."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from steps_t8_common import Mismatch
import steps_t8_io as IO
import steps_t8_l1 as L1
import steps_t8_l2 as L2
import steps_t8_l3 as L3
import steps_t8_l4 as L4
import steps_t8_l5 as L5
import steps_t8_l6 as L6

PATH = os.path.join(os.path.dirname(__file__), "..", "data", "books", "math-practice", "t8.json")

HANDLERS = {"8-1": L1.lesson_81, "8-2": L2.handler, "8-3": L3.handler, "8-4": L4.handler,
            "8-5": L5.handler, "8-6": L6.handler}


def key_in(text, kt):
    m = re.match(r"-?\d+(?:\.\d+)?", kt.strip())
    if m and re.fullmatch(r"-?\d+(?:\.\d+)?", kt.strip()):
        num = re.escape(m.group(0))
        return re.search(rf"(?<![\d.]){num}(?!\d|\.\d)", text) is not None
    return kt.lower().strip() in text.lower()


def ensure_answer_line(q, res):
    kt = q["choices"][q["correctAnswer"]]
    last = res["steps"][-1]
    if key_in(last, kt) or f"answer is {q['correctAnswer']}" in last:
        return
    line = f"So the answer is {q['correctAnswer']}: {kt}"
    if len(res["steps"]) < 6:
        res["steps"].append(line)
    else:
        res["steps"][-1] = last + " " + line


def main():
    data = json.load(open(PATH))
    skipped = []
    done = 0
    for lesson, v in data.items():
        for q in v["questions"]:
            if "steps" in q and "check" in q:
                continue
            try:
                res = HANDLERS[lesson](q)
            except Mismatch as e:
                skipped.append((lesson, q["id"], str(e)))
                continue
            ensure_answer_line(q, res)
            assert 2 <= len(res["steps"]) <= 6, (q["id"], len(res["steps"]))
            assert res["check"].startswith("Check")
            assert all(s.strip() for s in res["steps"]), q["id"]
            q["steps"] = res["steps"]
            q["check"] = res["check"]
            m = {k: x for k, x in res["mistakes"].items() if x}
            assert all(k in q["choices"] and k != q["correctAnswer"] for k in m), q["id"]
            if m:
                q["mistakes"] = m
            done += 1
    print("filled", done, "skipped", len(skipped))
    for s in skipped:
        print("SKIP", s)
    if "--dry" not in sys.argv:
        with open(PATH, "w") as f:
            f.write(IO.dumps(data))


if __name__ == "__main__":
    main()
