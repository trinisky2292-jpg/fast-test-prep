"""Add steps / check / mistakes to every question in t4.json. Usage: python3 steps_t4_run.py [--dry]"""
import json
import sys

import steps_t4_eq as E
import steps_t4_ineq as I
from steps_t4_common import Mismatch, answer_line

PATH = "/Users/serviceprobot/Desktop/fast-test-prep/data/books/math-practice/t4.json"
H = {"4-1": E.lesson1, "4-2": E.lesson2, "4-3": E.lesson3, "4-4": E.lesson4, "4-5": E.lesson5,
     "4-6": I.lesson6, "4-7": I.lesson7}


def main(dry):
    raw = open(PATH).read()
    d = json.loads(raw)
    skipped, done = [], 0
    for lid, f in H.items():
        for q in d[lid]["questions"]:
            if "steps" in q and "check" in q:
                continue
            n = int(q["id"].split("-q")[1])
            try:
                r = f(q, n)
            except Mismatch as e:
                skipped.append((lid, q["id"], q["correctAnswer"], str(e)))
                continue
            st, ck, mi = r["steps"], r["check"], r["mistakes"]
            assert 2 <= len(st) <= 6, (q["id"], len(st))
            assert all(s.strip() for s in st), q["id"]
            assert ck.startswith("Check"), q["id"]
            assert q["correctAnswer"] not in mi, q["id"]
            assert all(k in q["choices"] for k in mi), q["id"]
            q["steps"], q["check"], q["mistakes"] = st, ck, mi
            done += 1
    print("added", done, "skipped", skipped)
    if not dry:
        open(PATH, "w").write(json.dumps(d, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main("--dry" in sys.argv)
