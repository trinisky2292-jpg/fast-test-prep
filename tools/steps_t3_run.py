"""Add steps / check / mistakes to every question of data/books/math-practice/t3.json.
Usage: python3 tools/steps_t3_run.py [--dry] [--show 3-1-q7,3-4-q9]
Never changes an existing field.  A question whose computed answer disagrees with the key is
skipped and reported (the key is never touched)."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from steps_t3_common import Mismatch, check_key, match_candidates, norm
import steps_t3_num as N
import steps_t3_alg as A

PATH = os.path.join(os.path.dirname(__file__), "..", "data", "books", "math-practice", "t3.json")

HANDLERS = {
    "3-1": N.t3_1, "3-2": N.t3_2, "3-3": N.t3_3, "3-4": A.t3_4,
    "3-5": N.t3_5, "3-6": A.t3_6, "3-7": A.t3_7,
}


def say(s):
    return norm(s).replace("÷", "/").strip().lower()


def states_answer(last, key_text):
    k = say(key_text)
    last_n = say(last)
    if re.fullmatch(r"\$?-?\d+(?:\.\d+)?", k):
        num = k.lstrip("$")
        return re.search(r"(?<![\d.])\$?" + re.escape(num) + r"(?![\d])", last_n) is not None
    return k in last_n


def build(lesson, q):
    res = HANDLERS[lesson](q)
    if res is None:
        raise Mismatch("no handler matched this question")
    check_key(q["choices"], q["correctAnswer"], res["kind"], res["target"])
    notes = match_candidates(res["cands"], q["choices"], q["correctAnswer"], res["kind"])
    steps = res["steps"]
    kt = q["choices"][q["correctAnswer"]]
    if not states_answer(steps[-1], kt):
        raise Mismatch(f"last step does not state the keyed answer {kt!r}: {steps[-1]!r}")
    assert 2 <= len(steps) <= 6, (q["id"], len(steps))
    check = res["check"]
    if not check.startswith("Check"):
        check = "Check: " + check[0].lower() + check[1:]
    return steps, check, {k: notes[k] for k in sorted(notes)}


def main():
    dry = "--dry" in sys.argv
    show = set()
    if "--show" in sys.argv:
        show = set(sys.argv[sys.argv.index("--show") + 1].split(","))
    data = json.load(open(PATH))
    skipped = []
    done = 0
    for lesson, v in data.items():
        for q in v["questions"]:
            try:
                steps, check, notes = build(lesson, q)
            except Mismatch as e:
                skipped.append((lesson, q["id"], q["choices"][q["correctAnswer"]], str(e)))
                continue
            q["steps"] = steps
            q["check"] = check
            if notes:
                q["mistakes"] = notes
            else:
                q.pop("mistakes", None)
            done += 1
            if q["id"] in show:
                print(q["id"], q["question"], q["choices"], q["correctAnswer"])
                for s in steps:
                    print("   -", s)
                print("   C:", check)
                for k, s in notes.items():
                    print("   M", k, s)
    print("written" if not dry else "dry run", done, "skipped", len(skipped))
    for s in skipped:
        print("SKIP", s)
    if not dry:
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")


if __name__ == "__main__":
    main()
