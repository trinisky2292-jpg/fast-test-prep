"""Writes full worked steps for lessons 1-3, 1-5 and 1-6 (multiply and divide fractions
and mixed numbers). Every number is computed here and checked against the answer key."""
import json, re, sys
from fractions import Fraction as F
from math import gcd

def parse(s):
    s = s.strip()
    m = re.fullmatch(r'(\d+) (\d+)/(\d+)', s)
    if m: return ('mixed', int(m[1]), int(m[2]), int(m[3]))
    m = re.fullmatch(r'(\d+)/(\d+)', s)
    if m: return ('frac', 0, int(m[1]), int(m[2]))
    m = re.fullmatch(r'(\d+)', s)
    if m: return ('whole', int(m[1]), 0, 1)
    raise ValueError(s)
def val(s):
    k, w, n, d = parse(s); return F(w * d + n, d)

def to_improper(s, steps):
    """returns (top, bottom) as written, adding a step when a change is needed"""
    k, w, n, d = parse(s)
    if k == 'mixed':
        steps.append('Change %s to an improper fraction: %d x %d = %d, then %d + %d = %d. So %s = %d/%d.' % (s, w, d, w * d, w * d, n, w * d + n, s, w * d + n, d))
        return w * d + n, d
    if k == 'whole':
        steps.append('Write the whole number %d as a fraction: %d/1.' % (w, w))
        return w, 1
    return n, d

def finish(p, q, key, steps):
    steps.append('Multiply the tops: %d x %d = %d.' % p)
    steps.append('Multiply the bottoms: %d x %d = %d.' % q)
    P, Q = p[2], q[2]
    steps.append('That gives %d/%d.' % (P, Q))
    g = gcd(P, Q); a, b = P // g, Q // g
    if b == 1:
        steps.append('%d ÷ %d = %d, so the answer is %d.' % (P, Q, a, a)); shown = str(a)
    else:
        if g > 1: steps.append('Simplify: divide the top and the bottom by %d. %d ÷ %d = %d and %d ÷ %d = %d. That is %d/%d.' % (g, P, g, a, Q, g, b, a, b))
        else: steps.append('%d/%d is already in simplest form.' % (a, b))
        shown = '%d/%d' % (a, b)
        if ' ' in key and a > b:
            w, r = divmod(a, b)
            steps.append('Write it as a mixed number: %d ÷ %d = %d with %d left over, so %d %d/%d.' % (a, b, w, r, w, r, b)); shown = '%d %d/%d' % (w, r, b)
    return F(P, Q), shown

def do_mul(x, y, key, of=False):
    steps = []
    if of: steps.append('"Of" means multiply, so this is %s x %s.' % (x, y))
    a = to_improper(x, steps); b = to_improper(y, steps)
    ans, shown = finish((a[0], b[0], a[0] * b[0]), (a[1], b[1], a[1] * b[1]), key, steps)
    return steps, ans, 'Check: %s of %s should be smaller than %s. %s fits.' % (x, y, y, shown) if val(x) < 1 else ''

def do_div(x, y, key):
    steps = []
    a = to_improper(x, steps); b = to_improper(y, steps)
    steps.append('Keep the first fraction, change ÷ to x, and flip the second fraction: %d/%d x %d/%d.' % (a[0], a[1], b[1], b[0]))
    ans, shown = finish((a[0], b[1], a[0] * b[1]), (a[1], b[0], a[1] * b[0]), key, steps)
    return steps, ans, 'Check by multiplying back: %s x %s = %s.' % (shown, y, x)

def notes(q, kind, x, y, ans):
    out = {}
    for L, c in q['choices'].items():
        if L == q['correctAnswer']: continue
        try: v = val(c)
        except ValueError: continue
        if kind == 'div':
            if v == val(x) * val(y): out[L] = 'This is what you get by multiplying without flipping the second fraction first.'
            elif v == 1 / ans: out[L] = 'The wrong fraction was flipped. Flip only the second one.'
        else:
            if v == val(x) + val(y): out[L] = 'This is what you get by adding. The question asks you to multiply.'
            elif v == val(x) / val(y): out[L] = 'This is what you get by dividing. The question asks you to multiply.'
    return out

HAND = {
 'When multiplying two fractions, what do you do?': ['Multiply the two top numbers to get the new top.', 'Multiply the two bottom numbers to get the new bottom.', 'Simplify the answer if you can.', 'Example: 2/3 x 3/4. Tops: 2 x 3 = 6. Bottoms: 3 x 4 = 12. 6/12 simplifies to 1/2.'],
 'In Keep-Change-Flip, what do you flip?': ['Keep the first fraction exactly as it is.', 'Change the division sign to a multiplication sign.', 'Flip the second fraction, so its top and bottom trade places.', 'Example: 1/2 ÷ 1/4 becomes 1/2 x 4/1.'],
 'What is the first step when dividing two mixed numbers?': ['A mixed number has a whole part and a fraction part, such as 2 1/2.', 'You cannot flip a mixed number, so first change each one to an improper fraction.', 'Example: 2 1/2 becomes 5/2, because 2 x 2 = 4 and 4 + 1 = 5.', 'Then keep, change and flip as usual.'],
}
def run(code, data):
    done = kept = 0
    for q in data[code]['questions']:
        t = q['question']; key = q['choices'][q['correctAnswer']]
        if t in HAND: q['steps'] = HAND[t]; done += 1; continue
        m = re.fullmatch(r'(?:First, w|W)rite (\d+ \d+/\d+) as an improper fraction\.', t)
        if m:
            s = []; a = to_improper(m[1], s); assert val(key) == F(*a) and key == '%d/%d' % a, q['id']
            k, w, n, d = parse(m[1])
            q['steps'] = ['Multiply the whole number by the bottom number: %d x %d = %d.' % (w, d, w * d), 'Add the top number: %d + %d = %d.' % (w * d, n, w * d + n), 'Put that over the same bottom number: %d/%d.' % a]
            done += 1; continue
        m = re.fullmatch(r'Multiply: (.+) x (.+)', t); kind = 'mul'; of = False
        if not m: m = re.fullmatch(r'What is (\d+/\d+) of (\d+)\?', t); of = bool(m)
        if not m: m = re.fullmatch(r'Divide: (.+) / (.+)', t); kind = 'div' if m else None
        if not m: kept += 1; print('  kept old explanation:', q['id'], t); continue
        x, y = m[1].strip(), m[2].strip()
        if kind == 'div':
            # "1/2 / 1/4": the pattern splits on the middle " / "
            parts = t[len('Divide: '):].split(' / '); assert len(parts) == 2, q['id']; x, y = parts
            steps, ans, check = do_div(x, y, key); truth = val(x) / val(y)
        else:
            steps, ans, check = do_mul(x, y, key, of); truth = val(x) * val(y)
        assert ans == truth == val(key), (q['id'], ans, truth, key)
        q['steps'] = steps
        if check: q['check'] = check
        mk = notes(q, kind, x, y, ans)
        if mk: q['mistakes'] = mk
        done += 1
    return done, kept
if __name__ == '__main__':
    path = 'data/books/math-practice/t1.json'; data = json.load(open(path))
    for code in ('1-3', '1-5', '1-6'):
        d, k = run(code, data); qs = data[code]['questions']
        print(code, 'with steps:', d, 'of', len(qs), '| kept old:', k, '| with a wrong-answer note:', sum(1 for q in qs if q.get('mistakes')))
    if '--dry' not in sys.argv: json.dump(data, open(path, 'w'), indent=2, ensure_ascii=False)
    for code, i in (('1-3', 0), ('1-3', 30), ('1-5', 3), ('1-6', 0), ('1-6', 20)):
        q = data[code]['questions'][i]; print('\n' + q['question'], '->', q['choices'][q['correctAnswer']]); print('\n'.join('  %d. %s' % (n + 1, s) for n, s in enumerate(q['steps']))); print('  ', q.get('check', '')); print('  ', q.get('mistakes'))
