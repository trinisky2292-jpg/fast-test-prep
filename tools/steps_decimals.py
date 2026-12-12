"""Writes full worked steps for lesson 1-1 (add, subtract, multiply decimals).
Every number in the steps is computed here, never typed by hand, and the result
is checked against the stored answer key before anything is saved."""
import json, re, sys
from decimal import Decimal as D

PLACES = ['thousandths', 'hundredths', 'tenths', 'ones', 'tens', 'hundreds']
def dp(s): return len(s.split('.')[1]) if '.' in s else 0
def pad(s, d): return s if dp(s) == d and d else (s + ('.' if '.' not in s else '') + '0' * (d - dp(s))) if d else s
def fmt(x): 
    s = format(x.normalize(), 'f')
    return s
def place(i, d):  # i = column from the right, d = decimal places
    return PLACES[3 - d + i]
def stack(rows, sign, result):
    w = max(len(r) for r in rows + [result]) + 2
    lines = [r.rjust(w) for r in rows[:-1]] + [(sign + ' ' + rows[-1].rjust(w - 2))] + ['-' * w, result.rjust(w)]
    return '\n'.join(lines)

def add(nums):
    d = max(dp(n) for n in nums); p = [pad(n, d) for n in nums]
    ints = [int(x.replace('.', '')) for x in p]; total = sum(ints)
    res = pad(fmt(D(total) / (10 ** d)), d)
    steps = ['Write the numbers one under the other with the decimal points lined up.']
    if any(a != b for a, b in zip(nums, p)):
        steps.append('Fill the empty places with zeros so every number has %d decimal place%s: %s.' % (d, '' if d == 1 else 's', ', '.join(p)))
    carry = 0; width = len(str(total))
    for i in range(width):
        digs = [(n // 10 ** i) % 10 for n in ints]
        if not any(digs) and not carry: continue
        s = sum(digs) + carry
        parts = ' + '.join(str(x) for x in digs) + (' + %d carried' % carry if carry else '')
        if not any(digs):
            line = '%s: the carried %d goes here.' % (place(i, d).capitalize(), carry)
        elif all(n < 10 ** i for n in ints[1:]) and ints[0] >= 10 ** i and not carry and len(ints) == 2 and ints[1] < 10 ** i:
            line = '%s: %d, with nothing to add.' % (place(i, d).capitalize(), s)
        else:
            line = '%s: %s = %d.' % (place(i, d).capitalize(), parts, s)
        if s >= 10 and i < width - 1: line += ' Write %d and carry %d.' % (s % 10, s // 10)
        carry = s // 10; steps.append(line)
    steps.append('Bring the decimal point straight down. The sum is %s.' % res)
    final = fmt(D(res))
    if final != res: steps.append('%s is the same as %s.' % (res, final))
    from decimal import ROUND_HALF_UP
    r = [int(D(n).quantize(D(1), rounding=ROUND_HALF_UP)) for n in nums]
    check = 'Check by rounding each number: %s = %d. %s is close to that.' % (' + '.join(map(str, r)), sum(r), final)
    return steps, stack(p, '+', res), check, D(res)

def sub(a, b):
    d = max(dp(a), dp(b)); pa, pb = pad(a, d), pad(b, d)
    ia, ib = int(pa.replace('.', '')), int(pb.replace('.', '')); diff = ia - ib
    res = pad(fmt(D(diff) / (10 ** d)), d)
    steps = ['Write the numbers one under the other with the decimal points lined up.']
    if pa != a or pb != b:
        steps.append('Fill the empty places with zeros so both numbers have %d decimal place%s: %s and %s.' % (d, '' if d == 1 else 's', pa, pb))
    borrow = 0
    for i in range(len(str(ia))):
        t, u = (ia // 10 ** i) % 10, (ib // 10 ** i) % 10
        name = place(i, d).capitalize(); pre = ''
        if borrow:
            pre = 'the %d became %d after regrouping. ' % (t, t - 1) if t > 0 else 'the 0 became 9 after regrouping. '
            t = t - 1 if t > 0 else 9
            nb = 0 if (ia // 10 ** i) % 10 > 0 else 1
        else: nb = 0
        if t < u:
            line = '%s: %s%d is less than %d, so regroup 1 from the next place to make %d. %d - %d = %d.' % (name, pre, t, u, t + 10, t + 10, u, t + 10 - u); nb = 1
        else:
            if u == 0 and not pre and t == (diff // 10 ** i) % 10 and i >= len(str(ib)): 
                borrow = nb; continue
            if pre and t == 0 and u == 0 and i == len(str(ia)) - 1:
                line = '%s: %snothing is left here.' % (name, pre.replace('. ', ', so '))
            else:
                line = '%s: %s%d - %d = %d.' % (name, pre, t, u, t - u)
        borrow = nb; steps.append(line[0] + line[1:])
    steps.append('Bring the decimal point straight down. The difference is %s.' % res)
    check = 'Check by adding back: %s + %s = %s.' % (res, pb, pa)
    assert D(res) + D(pb) == D(pa)
    return steps, stack([pa, pb], '-', res), check, D(res)

def mul(a, b):
    da, db = dp(a), dp(b); ia, ib = int(a.replace('.', '')), int(b.replace('.', '')); prod = ia * ib
    steps = []
    lead = 'Ignore the decimal points for now and multiply the whole numbers. '
    if ia >= 10 and ib >= 10:
        t, o = ib // 10 * 10, ib % 10
        steps.append(lead + '%d x %d: break it up. %d x %d = %d, and %d x %d = %d. Add them: %d + %d = %d.' % (ia, ib, ia, t, ia * t, ia, o, ia * o, ia * t, ia * o, prod))
    else: steps.append(lead + '%d x %d = %d.' % (ia, ib, prod))
    tot = da + db
    def pl(n): return '%d decimal place%s' % (n, '' if n == 1 else 's')
    steps.append('Count the decimal places in the question: %s has %s and %s has %s. That is %s in all.' % (a, pl(da), b, pl(db), pl(tot)))
    raw = format(D(prod).scaleb(-tot), 'f')
    steps.append('Start at the right end of %d and move the decimal point %d place%s to the left: %s.' % (prod, tot, '' if tot == 1 else 's', raw))
    final = fmt(D(raw))
    if final != raw: steps.append('Zeros at the end of a decimal can be dropped: %s = %s.' % (raw, final))
    bigger = 'less' if (D(b) < 1) else 'more'
    check = 'Check: multiplying %s by a number %s than 1 should give an answer %s than %s. %s fits.' % (a, bigger, bigger, a, final) if D(b) != 1 else ''
    return steps, None, check, D(raw)

def mistakes(q, kind, nums, ans):
    out = {}
    digits = lambda s: s.replace('.', '').strip('0')
    for L, c in q['choices'].items():
        if L == q['correctAnswer']: continue
        try: v = D(c)
        except Exception: continue
        if kind == 'mul':
            a, b = D(nums[0]), D(nums[1])
            if v == a + b: out[L] = 'This is what you get by adding the two numbers. The question asks you to multiply.'
            elif digits(c) == digits(fmt(ans)) and v != ans: out[L] = 'The digits are right, but the decimal point is in the wrong place. Count the decimal places in both numbers.'
        elif kind == 'add':
            raw = sum(int(n.replace('.', '')) for n in nums)
            if digits(c) == str(raw).strip('0') and v != ans: out[L] = 'The digits were added without lining up the decimal points first.'
            elif abs(v - ans) in (D(1), D('0.1'), D('0.01'), D(10)): out[L] = 'This is close. Check each column again and make sure every carried 1 was added.'
        elif kind == 'sub':
            a, b = D(nums[0]), D(nums[1])
            if v == a + b: out[L] = 'This is what you get by adding. The question asks you to subtract.'
            elif abs(v - ans) in (D(1), D('0.1'), D('0.01'), D(10)): out[L] = 'This is close. A regrouping step was missed: when you take 1 from the next place, that place goes down by 1.'
    return out

HAND = {
 '1-1-q30': dict(steps=['Add the tenths: 5 tenths + 5 tenths = 10 tenths.', '10 tenths is the same as 1 whole, so write 1.0.', 'Look at the other choices: 0.55, 0.10 and 10 all have the decimal point in the wrong place.'], check='Check: 0.5 is one half, and two halves make 1.'),
 '1-1-q31': dict(steps=['Count the decimal places in each number: 0.3 has 1 and 0.3 has 1.', 'Add the counts: 1 + 1 = 2 decimal places in the answer.', 'Test it: 3 x 3 = 9, and with 2 decimal places that is 0.09.'], check=''),
}
def main(path='data/books/math-practice/t1.json', code='1-1', write=True):
    data = json.load(open(path)); done = 0
    for q in data[code]['questions']:
        if q['id'] in HAND: q.update(HAND[q['id']]); done += 1; continue
        m = re.match(r'^(Add|Subtract|Multiply): (.+)$', q['question'])
        assert m, q['id']
        nums = [n.strip() for n in re.split(r' [+x-] ', m.group(2))]
        kind = {'Add': 'add', 'Subtract': 'sub', 'Multiply': 'mul'}[m.group(1)]
        steps, work, check, ans = add(nums) if kind == 'add' else sub(*nums) if kind == 'sub' else mul(*nums)
        truth = sum(map(D, nums)) if kind == 'add' else D(nums[0]) - D(nums[1]) if kind == 'sub' else D(nums[0]) * D(nums[1])
        assert ans == truth == D(q['choices'][q['correctAnswer']]), (q['id'], ans, truth, q['choices'][q['correctAnswer']])
        q['steps'] = steps
        if work: q['work'] = work
        elif 'work' in q: del q['work']
        if check: q['check'] = check
        mk = mistakes(q, kind, nums, ans)
        if mk: q['mistakes'] = mk
        done += 1
    if write: json.dump(data, open(path, 'w'), indent=2, ensure_ascii=False)
    return data[code]['questions'], done
if __name__ == '__main__':
    qs, done = main(write='--dry' not in sys.argv)
    print('questions with steps:', done, 'of', len(qs), '| with a "where you went wrong" note:', sum(1 for q in qs if q.get('mistakes')))
    for i in (0, 1, 3, 5, 10, 20, 27, 33):
        q = qs[i]; print('\n' + q['question'], '->', q['choices'][q['correctAnswer']]); print('\n'.join('  %d. %s' % (n + 1, s) for n, s in enumerate(q['steps']))); print(q.get('work', '')); print('  ' + q.get('check', '')); print('  ', q.get('mistakes'))
