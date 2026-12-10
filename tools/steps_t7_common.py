"""Shared helpers for Topic 7 (geometry) step writers. Independent of other topics."""
import re
from decimal import Decimal
from fractions import Fraction as F


class Mismatch(Exception):
    pass


def parse_num(s):
    s = s.strip().replace("½", "1/2")
    m = re.match(r"-?\d+(?:\.\d+)?(?:/\d+)?", s)
    if not m:
        return None
    return F(m.group(0))


def norm(s):
    return re.sub(r"\s+", "", s).lower()


def fmt(x):
    """Whole number, terminating decimal, else a fraction."""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    d = x.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d == 1:
        s = format(Decimal(x.numerator) / Decimal(x.denominator), "f")
        return s.rstrip("0").rstrip(".") if "." in s else s
    return f"{x.numerator}/{x.denominator}"


def fmt_frac(x):
    """Whole number or a fraction n/d (never a decimal)."""
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def unit_of(q):
    """Unit words of the correct choice, e.g. 'square cm' or 'units'."""
    t = q["choices"][q["correctAnswer"]]
    return re.sub(r"^\s*-?[\d./]+\s*", "", t).strip()


def sub_text(hi, lo):
    """Text of hi - lo, handling a negative lo."""
    d = hi - lo
    if lo >= 0:
        return f"{hi} - {lo} = {d}"
    return f"{hi} - ({lo}) = {hi} + {-lo} = {d}"


def build(q, kind, ans, steps, check, cand=()):
    """Assert the computed answer equals the key, then attach notes for wrong choices
    whose value equals a candidate error value. kind: 'num' or 'text'."""
    keyf = parse_num if kind == "num" else norm
    if kind == "text" and not isinstance(ans, str):
        raise TypeError("text answers must be strings")
    ck = {L: keyf(t) for L, t in q["choices"].items()}
    right = q["correctAnswer"]
    ans_key = F(ans) if kind == "num" else norm(ans)
    if ck[right] != ans_key:
        raise Mismatch(f"key {right}: {q['choices'][right]} but computed {ans}")
    mist = {}
    for L, k in ck.items():
        if L == right or k == ans_key:
            continue
        for ckey, sent in cand:
            if ckey is None:
                continue
            ckey2 = F(ckey) if kind == "num" else norm(ckey)
            if ckey2 == k:
                mist[L] = sent
                break
    return {"steps": steps, "check": check, "mistakes": mist}


def dump_t7(data):
    """Write the file in the same layout it was loaded in: one compact line per question."""
    import json
    out = ["{"]
    lids = list(data)
    for i, lid in enumerate(lids):
        out.append(f'  {json.dumps(lid)}: {{')
        keys = list(data[lid])
        for j, k in enumerate(keys):
            comma = "," if j < len(keys) - 1 else ""
            if k == "questions":
                out.append('    "questions": [')
                qs = data[lid][k]
                for n, qq in enumerate(qs):
                    out.append("      " + json.dumps(qq, separators=(",", ":"), ensure_ascii=False) + ("," if n < len(qs) - 1 else ""))
                out.append("    ]" + comma)
            else:
                out.append(f"    {json.dumps(k)}: {json.dumps(data[lid][k], ensure_ascii=False)}{comma}")
        out.append("  }" + ("," if i < len(lids) - 1 else ""))
    out.append("}")
    return "\n".join(out)
