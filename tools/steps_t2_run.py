"""Add steps / check / mistakes to every question of data/books/math-practice/t2.json.
Usage: python3 tools/steps_t2_run.py [--dry]
Never changes an existing field. A question whose computed answer disagrees with the key is skipped and reported."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from steps_t2_common import Mismatch
import steps_t2_arith as A
import steps_t2_abs as B
import steps_t2_ints as I

PATH = os.path.join(os.path.dirname(__file__), "..", "data", "books", "math-practice", "t2.json")

HANDLERS = {
    "2-1": I.lesson_21,
    "2-2": I.lesson_22,
    "2-3": B.abs_question,
    "2-4": A.add_question,
    "2-5": A.sub_question,
    "2-8": I.lesson_28,
}


def handler(lesson, q):
    n = int(q["id"].split("-q")[1])
    if lesson == "2-6":
        return B.mult_concept(q, n) if n in (28, 36) else A.mult_question(q)
    if lesson == "2-7":
        return B.div_concept(q, n) if n in (26, 36) else A.div_question(q)
    return HANDLERS[lesson](q)


def numeric_key(kt):
    if any(w in kt for w in (" is ", " and ", " > ", " < ", " or ", ", ")):
        return False
    return re.match(r"[-+]?\d", kt) is not None


def ensure_answer_line(q, res):
    """The last step must state the keyed answer so the child sees where the work lands."""
    kt = q["choices"][q["correctAnswer"]]
    last = res["steps"][-1]
    if numeric_key(kt):
        num = re.match(r"[-+]?\d+(?:\.\d+)?(?:/\d+)?", kt).group(0).lstrip("+")
        if num in last:
            return
    elif kt.lower() in last.lower():
        return
    line = f"So the answer is {q['correctAnswer']}: {kt}."
    tail = f"the answer is {q['correctAnswer']}."
    if last.endswith(tail):
        res["steps"][-1] = last[: -len(tail)] + f"the answer is {q['correctAnswer']}: {kt}."
        return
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
                res = handler(lesson, q)
            except Mismatch as e:
                skipped.append((lesson, q["id"], str(e)))
                continue
            ensure_answer_line(q, res)
            assert 2 <= len(res["steps"]) <= 6, (q["id"], len(res["steps"]))
            assert res["check"].startswith("Check")
            q["steps"] = res["steps"]
            q["check"] = res["check"]
            m = {k: v for k, v in res["mistakes"].items() if v}
            assert all(k in q["choices"] and k != q["correctAnswer"] for k in m), q["id"]
            if m:
                q["mistakes"] = m
            done += 1
    print("filled", done, "skipped", len(skipped))
    for s in skipped:
        print("SKIP", s)
    if "--dry" not in sys.argv:
        with open(PATH, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")


if __name__ == "__main__":
    main()
