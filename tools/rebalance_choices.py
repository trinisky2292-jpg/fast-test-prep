"""Spread the right answer evenly over A, B, C and D in the math practice files.

Why: the right answer sat in slot B far too often and almost never in D, and in
Topic 6 it was drawn first on screen. A child could learn to guess by position.

What it does, per question: moves the right answer to the letter used least so far
in that lesson, keeps the other three choices in their old order, and re-points
everything that names a letter (the key, the wrong-answer notes, and letters
written inside steps, checks, notes and explanations).

Questions are left alone when the letters mean something else: the question itself
labels things B, C or D, or a choice refers to another choice ("both B and C").

Usage: python3 tools/rebalance_choices.py [--out DIR]   (default writes in place)
"""
import json, re, sys, os, hashlib, collections

SRC = 'data/books/math-practice'
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else SRC
LABEL = re.compile(r'(?<![\w.])[B-D](?![\w.]|\))|\b(?:Deal|Class|Hose|Worker|Store|Brand|Plan|Car|Team|Point|Box|Runner|Machine|Group|Fish|Bag|Train|Tank|Pump|Printer|Shop|Recipe|Set|Line|Player|Student|Figure|Shape) A\b')
POSITION = re.compile(r'\b(?:both|all of the above|none of the above|neither|either|above|choices?)\b', re.I)
# a choice letter inside running text: any standalone capital A-D
TOKEN = re.compile(r"(?<![\w.'])[A-D](?![\w'])")
A_AFTER = re.compile(r"(?::|,|\)|\.(?:\s|$)|\s+(?:and|or|is|are|would|gives?|has|have|reverses?|both|all|keeps?|uses?|shows?|says?|does|adds?|counts?|leaves?|swaps?|only|also|equals?|asks?|fits?|matches|works?|comes|makes?|cannot|can|will|must)\b)")
A_BEFORE = re.compile(r"(?:[Cc]hoices?|[Oo]nly|and|or|,)\s$")
LISTY = re.compile(r"\b[Cc]hoices?\b|^[A-D]: |\b[Oo]nly [A-D]\b|(?<![\w.'])[B-D](?![\w'])")

def stable(s): return int(hashlib.md5(s.encode()).hexdigest(), 16)

def remap_text(t, m, log, qid, listy=True):
    t2 = re.sub(r'(answer is) [A-D]: ', r'\1 ', t)
    if not listy:
        return t2
    def f(mo):
        L = mo.group(0)
        if L == 'A' and not (A_AFTER.match(t2, mo.end()) or A_BEFORE.search(t2[:mo.start()])):
            return L  # the word "A", not a choice letter
        return m[L]
    t3 = TOKEN.sub(f, t2)
    if t3 != t2: log.append((qid, t2[:90], t3[:90]))
    return t3

def run():
    os.makedirs(OUT, exist_ok=True)
    report = collections.Counter(); log = []; residual = []
    for n in range(1, 9):
        raw = open(f'{SRC}/t{n}.json').read()
        d = json.loads(raw)
        for L, les in d.items():
            used = collections.Counter()
            for q in les['questions']:
                ch = q['choices']; key = q['correctAnswer']
                letters = sorted(ch)
                texts = ' | '.join(str(v) for v in ch.values())
                frozen = bool(LABEL.search(q['question']) or LABEL.search(texts) or POSITION.search(texts))
                if frozen:
                    # still store in A-D order so the screen never draws the key first by accident
                    q['choices'] = {k: ch[k] for k in letters}
                    used[key] += 1; report['left alone'] += 1
                    for fld in ('steps',):
                        if q.get(fld): q[fld] = [re.sub(r'(answer is) [A-D]: ', r'\1 ', s) for s in q[fld]]
                    continue
                low = min(used[k] for k in letters)
                cands = [k for k in letters if used[k] == low]
                new_key = cands[stable(q['id']) % len(cands)]
                others_old = [k for k in letters if k != key]
                others_new = [k for k in letters if k != new_key]
                m = {key: new_key}; m.update(dict(zip(others_old, others_new)))
                q['choices'] = {nk: ch[ok] for nk, ok in sorted((m[o], o) for o in letters)}
                q['correctAnswer'] = new_key
                blob0 = ' | '.join(q.get('steps', []) + [q.get('check', ''), q.get('explanation', '')] + list(q.get('mistakes', {}).values()))
                ly = bool(LISTY.search(re.sub(r'(answer is) [A-D]: ', r'\1 ', blob0)))
                rt = lambda s: remap_text(s, m, log, q['id'], ly)
                if 'mistakes' in q:
                    q['mistakes'] = {m[k]: rt(v) for k, v in sorted(q['mistakes'].items(), key=lambda kv: m[kv[0]])}
                if q.get('steps'): q['steps'] = [rt(s) for s in q['steps']]
                for fld in ('check', 'explanation'):
                    if q.get(fld): q[fld] = rt(q[fld])
                used[new_key] += 1; report['moved' if new_key != key else 'same letter'] += 1
                blob = ' | '.join(q.get('steps', []) + [q.get('check', ''), q.get('explanation', '')] + list(q.get('mistakes', {}).values()))
                for mo in re.finditer(r"(?<![\w.'])[B-D](?![\w.'])", blob):
                    residual.append((q['id'], blob[max(0, mo.start() - 40):mo.end() + 30]))
        indent = 2 if raw.startswith('{\n  "') and '\n      "questions": [\n        {\n' in raw else None
        with open(f'{OUT}/t{n}.json', 'w') as f:
            if '\n        {\n' in raw or '\n      {\n' in raw:
                json.dump(d, f, indent=2, ensure_ascii=False)
            else:
                f.write(raw_like(d, raw))
    return report, log, residual

def raw_like(d, raw):
    # files kept as one compact line per question
    out = ['{']
    Ls = list(d.items())
    for i, (L, les) in enumerate(Ls):
        out.append(f'  {json.dumps(L)}: {{')
        keys = [k for k in les if k != 'questions']
        for k in keys:
            out.append(f'    {json.dumps(k)}: {json.dumps(les[k], ensure_ascii=False)},')
        out.append('    "questions": [')
        qs = les['questions']
        for j, q in enumerate(qs):
            out.append('      ' + json.dumps(q, ensure_ascii=False) + (',' if j < len(qs) - 1 else ''))
        out.append('    ]')
        out.append('  }' + (',' if i < len(Ls) - 1 else ''))
    out.append('}')
    return '\n'.join(out) + ('\n' if raw.endswith('\n') else '')

if __name__ == '__main__':
    rep, log, residual = run()
    print(dict(rep)); print('letter references re-pointed:', len(log)); print('letters left in text to read by eye:', len(residual))
    json.dump({'log': log, 'residual': residual}, open(os.environ.get('REBAL_LOG', '/tmp/rebalance-log.json'), 'w'), indent=0)
