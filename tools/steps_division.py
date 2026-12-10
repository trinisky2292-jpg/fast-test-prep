"""Full worked steps for lesson 1-2 (divide whole numbers and decimals) and lesson 1-4
(understand division with fractions). Numbers are computed here and checked against the key."""
import json, re, sys
from decimal import Decimal as D
from fractions import Fraction as F

def dp(s): return len(s.split('.')[1]) if '.' in s else 0
def clean(x): 
    s = format(x.normalize(), 'f'); return s
def pl(n): return '%d place%s' % (n, '' if n == 1 else 's')

def long_division(dividend, b):
    """dividend: string (may hold a decimal point), b: int. Returns (lines, quotient string)."""
    lines = []; q = ''; r = 0; started = False
    digits = dividend; i = 0; added = 0; point_done = False
    while True:
        if i < len(digits):
            ch = digits[i]; i += 1
            if ch == '.':
                q += '.' if q else '0.'; point_done = True
                lines.append('You have reached the decimal point, so put a decimal point in the answer.'); continue
            cur = r * 10 + int(ch); how = 'Bring down the %s to make %d.' % (ch, cur) if started else 'Start with %d.' % cur
        else:
            if r == 0 or added >= 5: break
            if not point_done: q += '.'; point_done = True; lines.append('There is still %d left over, so put a decimal point in the answer and keep going.' % r)
            cur = r * 10; added += 1; how = 'Add a zero to the %d left over to make %d.' % (r, cur)
        d = cur // b; r2 = cur - d * b
        if d == 0 and q == '':
            lines.append('%s %d is smaller than %d, so move on to the next digit.' % (how, cur, b)); r = cur; started = True; continue
        if d == 0:
            lines.append(('Bring down the 0. There is nothing left to divide, so write 0 in the answer.' if cur == 0 else '%s %d is smaller than %d, so write 0 in the answer and keep going.' % (how, cur, b)))
            q += '0'; r = cur; started = True; continue
        lines.append('%s %d goes into %d %s (%d x %d = %d), with %d left over.' % (how, b, cur, '1 time' if d == 1 else '%d times' % d, b, d, b * d, r2))
        q += str(d); r = r2; started = True
    assert r == 0, ('does not end', dividend, b)
    q = q.lstrip('0') or '0'
    if q.startswith('.'): q = '0' + q
    return lines, q

def divide(a, b, key):
    steps = []; k = dp(b); A, B = D(a), D(b)
    if k:
        A2, B2 = A.scaleb(k), B.scaleb(k)
        steps.append('The number you divide by must be a whole number. %s has %s after the decimal point, so move the decimal point %s to the right in both numbers: %s becomes %s and %s becomes %s.' % (b, 'one digit' if k == 1 else '%d digits' % k, pl(k), a, clean(A2), b, clean(B2)))
    else: A2, B2 = A, B
    bi = int(B2); a2 = clean(A2); truth = A / B
    if A2 == A2.to_integral_value() and int(A2) % bi == 0 and int(A2) // bi <= 12:
        steps.append('%s ÷ %d = %d, because %d x %d = %s.' % (a2, bi, int(A2) // bi, bi, int(A2) // bi, a2)); q = str(int(A2) // bi)
    else:
        steps.append('%s %s by %d, one digit at a time from the left.' % ('Now divide' if k else 'Divide', a2, bi))
        lines, q = long_division(a2, bi); steps += lines
        steps.append('Read the answer off the top: %s.' % q)
    assert D(q) == truth == D(key), (a, b, q, truth, key)
    check = 'Check by multiplying back: %s x %s = %s.' % (clean(D(q)), b, a)
    assert D(q) * B == A
    return steps, check, truth

def frac_txt(f): return str(f.numerator) if f.denominator == 1 else '%d/%d' % (f.numerator, f.denominator)
HAND = {
 'When dividing 4.8 by 0.6, what should you do first?': ['You cannot easily divide by a decimal, so make 0.6 a whole number first.', '0.6 has one digit after the decimal point. Move the decimal point 1 place to the right in both numbers.', '4.8 becomes 48 and 0.6 becomes 6.', 'Now divide: 48 ÷ 6 = 8.'],
 'Why does dividing by 1/4 give a bigger number than the start?': ['Dividing asks "how many of these fit?"', 'A quarter is a small piece, and 4 of them fit in every whole.', 'So dividing by 1/4 is the same as multiplying by 4.', 'Example: 3 ÷ 1/4 = 3 x 4 = 12. Twelve quarters fit in 3 wholes.'],
 'To divide 6 by 1/3, which step is correct?': ['Dividing by a fraction is the same as multiplying by its reciprocal.', 'The reciprocal of 1/3 is 3/1.', 'So 6 ÷ 1/3 becomes 6 x 3/1.', '6 x 3 = 18.'],
 'When you divide a whole number by a unit fraction like 1/5, the answer is:': ['A unit fraction such as 1/5 is a piece smaller than 1.', 'Many small pieces fit in each whole. Five pieces of 1/5 fit in 1.', 'So the answer is larger than the number you started with.', 'Example: 2 ÷ 1/5 = 2 x 5 = 10.'],
}
def lesson14(q):
    t = q['question']; key = q['choices'][q['correctAnswer']]
    if t in HAND: return HAND[t], '', None
    m = re.fullmatch(r'What is the reciprocal of (\d+)(?:/(\d+))?\?', t) or re.fullmatch(r'What number times (\d+)/(\d+) equals 1\?', t)
    if m:
        n, d = int(m[1]), int(m[2] or 1); steps = []
        if t.startswith('What number'): steps.append('Two numbers that multiply to make 1 are called reciprocals. So you need the reciprocal of %d/%d.' % (n, d))
        if d == 1: steps.append('Write the whole number %d as a fraction: %d/1.' % (n, n))
        steps.append('Flip the fraction so the top and the bottom trade places: %d/%d becomes %d/%d.' % (n, d, d, n))
        if n == 1: steps.append('%d/1 is the same as %d.' % (d, d))
        ans = F(d, n); assert ans == F(key) and frac_txt(ans) == key, (q['id'], key)
        return steps, 'Check: %d/%d x %d/%d = %d/%d, which is 1.' % (n, d, d, n, n * d, n * d), ans
    m = re.fullmatch(r'Divide: (\d+) / \((\d+)/(\d+)\)', t)
    if m:
        a, n, d = int(m[1]), int(m[2]), int(m[3]); steps = ['Dividing by a fraction is the same as multiplying by its reciprocal.', 'Flip %d/%d to get its reciprocal: %d/%d%s.' % (n, d, d, n, ', which is %d' % d if n == 1 else '')]
        steps.append('Multiply: %d x %d = %d.' % (a, d, a * d))
        if n != 1: steps.append('Then divide by the bottom number: %d ÷ %d = %s.' % (a * d, n, frac_txt(F(a * d, n))))
        ans = F(a * d, n); assert ans == F(key), q['id']
        return steps, 'Check: there are %s pieces of size %d/%d in %d.' % (frac_txt(ans), n, d, a) if n == 1 else '', ans
    m = re.fullmatch(r'How many 1/(\d+) (cups|pieces) are in (\d+) (cups|wholes?)\?.*', t)
    if m:
        d, a = int(m[1]), int(m[3]); unit = 'cup' if m[2] == 'cups' else 'whole'
        steps = ['This asks how many pieces of size 1/%d fit in %d. That is %d ÷ 1/%d.' % (d, a, a, d), 'Each %s holds %d pieces of size 1/%d.' % (unit, d, d), 'There are %d %s, so multiply: %d x %d = %d.' % (a, m[4], a, d, a * d)]
        ans = F(a * d); assert ans == F(key), q['id']
        return steps, 'Check: %d pieces of 1/%d make %d, because %d ÷ %d = %d.' % (a * d, d, a, a * d, d, a), ans
    return None, '', None

def main(write=True):
    path = 'data/books/math-practice/t1.json'; data = json.load(open(path)); rep = {}
    for code in ('1-2', '1-4'):
        done = kept = notes = 0
        for q in data[code]['questions']:
            t = q['question']; key = q['choices'][q['correctAnswer']]
            if code == '1-2':
                if t in HAND: q['steps'] = HAND[t]; done += 1; continue
                m = re.fullmatch(r'Divide: ([\d.]+) / ([\d.]+)', t)
                if not m: kept += 1; print('kept', q['id'], t); continue
                steps, check, ans = divide(m[1], m[2], key); mk = {}
                dig = lambda s: s.replace('.', '').strip('0')
                for L, c in q['choices'].items():
                    if L == q['correctAnswer']: continue
                    try: v = D(c)
                    except Exception: continue
                    if dig(c) == dig(clean(ans)) and v != ans: mk[L] = 'The digits are right, but the decimal point is in the wrong place.' + (' Remember to move it the same number of places in both numbers.' if dp(m[2]) else ' Multiply your answer back to check it.')
                    elif v == D(m[1]) * D(m[2]): mk[L] = 'This is what you get by multiplying. The question asks you to divide.'
            else:
                steps, check, ans = lesson14(q); mk = {}
                if steps is None: kept += 1; print('kept', q['id'], t); continue
                if ans is not None:
                    for L, c in q['choices'].items():
                        if L == q['correctAnswer']: continue
                        try: v = F(c)
                        except Exception: continue
                        if ans != 0 and v == 1 / ans and 'reciprocal' not in t and 'times' not in t: mk[L] = 'This is what you get by dividing by the bottom number. Dividing by a fraction means multiplying by its reciprocal.'
                        elif ('reciprocal' in t or 'times' in t) and v == 1 / ans: mk[L] = 'This is the same number you started with. The reciprocal is the flipped fraction.'
            q['steps'] = steps
            if check: q['check'] = check
            if mk: q['mistakes'] = mk; notes += 1
            done += 1
        rep[code] = (done, len(data[code]['questions']), kept, notes)
    if write: json.dump(data, open(path, 'w'), indent=2, ensure_ascii=False)
    return data, rep
if __name__ == '__main__':
    data, rep = main('--dry' not in sys.argv)
    for c, r in rep.items(): print(c, 'with steps: %d of %d | kept old: %d | with a wrong-answer note: %d' % r)
    want = ['Divide: 6.4 / 0.8', 'Divide: 27 / 4', 'Divide: 4.8 / 6', 'Divide: 3.6 / 0.12', 'What is the reciprocal of 1/9?', 'Divide: 3 / (1/4)', 'How many 1/6 pieces are in 3 wholes?']
    for code in rep:
        for q in data[code]['questions']:
            if q['question'] in want or (code == '1-2' and len(q['steps']) > 7 and want.append('x') is None and want.count('x') < 3):
                print('\n' + q['question'], '->', q['choices'][q['correctAnswer']]); print('\n'.join('  %d. %s' % (n + 1, s) for n, s in enumerate(q['steps']))); print('  ', q.get('check', '')); print('  ', q.get('mistakes'))
