"""Adds steps / check / mistakes to every question of data/books/math-practice/t5.json.
Usage: python3 tools/steps_t5_run.py [--dry] [lesson ...]
A question whose computed answer disagrees with the key is skipped and listed (key never changed)."""
import json
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(__file__))
from steps_t5_ratios import l51, l52, l53  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
PATH = os.path.join(ROOT, "data/books/math-practice/t5.json")

GEN = {"5-1": l51, "5-2": l52, "5-3": l53}
try:
    from steps_t5_graph import l54  # noqa: E402
    GEN["5-4"] = l54
except ImportError:
    pass
try:
    from steps_t5_rates import l55, l56, l57  # noqa: E402
    GEN.update({"5-5": l55, "5-6": l56, "5-7": l57})
except ImportError:
    pass
try:
    from steps_t5_units import l58, l59  # noqa: E402
    GEN.update({"5-8": l58, "5-9": l59})
except ImportError:
    pass


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    data = json.load(open(PATH))
    skipped = []
    done = 0
    for lk, fn in GEN.items():
        if args and lk not in args:
            continue
        for q in data[lk]["questions"]:
            n = int(q["id"].split("-q")[1])
            try:
                steps, check, mist = fn(n, q)
            except AssertionError as e:
                skipped.append((lk, q["id"], "key mismatch: " + str(e)[:160]))
                continue
            except Exception as e:  # a generator bug must be loud
                print("ERROR", q["id"], repr(e))
                traceback.print_exc()
                sys.exit(1)
            assert 2 <= len(steps) <= 6, (q["id"], len(steps))
            q["steps"] = steps
            q["check"] = check
            q["mistakes"] = mist
            done += 1
    print("generated:", done, "skipped:", len(skipped))
    for s in skipped:
        print("SKIP", s)
    if not dry:
        with open(PATH, "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("written")


if __name__ == "__main__":
    main()
