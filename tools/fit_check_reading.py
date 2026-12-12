#!/usr/bin/env python3
"""Do the Grade 6 reading pieces fit the state's reading test and each other?
Run: python3 tools/fit_check_reading.py   (exit 1 on any FAIL)"""
import json, collections, sys
STATE = {'ELA.6.R.1.1','ELA.6.R.1.2','ELA.6.R.1.3','ELA.6.R.1.4','ELA.6.R.2.1','ELA.6.R.2.2','ELA.6.R.2.3','ELA.6.R.2.4','ELA.6.R.3.1','ELA.6.R.3.3','ELA.6.R.3.4','ELA.6.V.1.2','ELA.6.V.1.3'}  # the 13 on the state's Grade 6 reading blueprint
bad = 0
def check(name, problems, show=6):
    global bad
    if problems: bad += 1; print('FAIL', name, '->', len(problems), problems[:show])
    else: print('OK  ', name)
sets = []
for c in ('e1','c1','c2','c3'):
    for s in json.load(open(f'data/books/ela-reading/{c}.json'))['sets']: sets.append((c, s))
qs = [(s, q) for _, s in sets for q in s['questions']]
words = lambda s: sum(len(' '.join(p if isinstance(p, str) else str(p.get('text','')) for p in (ps.get('paragraphs') or ps.get('lines') or [])).split()) for ps in s['passages'])
check('every set id starts with its file', [s['id'] for c, s in sets if not s['id'].startswith(c + '-')])
check('every set has a passage and at least 5 questions', [s['id'] for _, s in sets if not s['passages'] or len(s['questions']) < 5])
check('every question id is unique', [k for k, v in collections.Counter(q['id'] for _, q in qs).items() if v > 1])
check('every question skill is one of the 13 the state tests in Grade 6 reading', [q['id'] for _, q in qs if q.get('standard') not in STATE])
check('every question has a level of easy, medium or hard', [q['id'] for _, q in qs if q.get('difficulty') not in ('easy','medium','hard')])
check('every question points to a passage in its own set', [q['id'] for s, q in qs if q.get('passageId') not in {p.get('id') for p in s['passages']} and q.get('passageId') not in ('both','all',None)])
check('every marked answer is one of the choices', [q['id'] for _, q in qs if 'choices' in q and (q['correctAnswer'] if isinstance(q['correctAnswer'], list) else [q['correctAnswer']]) and any(a not in q['choices'] for a in (q['correctAnswer'] if isinstance(q['correctAnswer'], list) else [q['correctAnswer']]))])
check('every two-part question has a marked second answer that exists', [q['id'] for _, q in qs if q.get('partB') and any(a not in (q['partB'].get('choices') or {}) for a in (lambda c: c if isinstance(c, list) else [c])(q['partB'].get('correctAnswer')))])
check('every question has an explanation', [q['id'] for _, q in qs if not q.get('explanation')])
by = collections.defaultdict(collections.Counter)
for _, q in qs: by[q.get('standard')][q.get('difficulty')] += 1
check('all 13 state skills have questions', sorted(STATE - set(by)))
gaps = [f"{k}: " + ', '.join(f"{d} {v[d]}" for d in ('easy','medium','hard')) for k, v in sorted(by.items()) if not all(v[d] for d in ('easy','medium','hard'))]
print('NOTE skills missing a level (needed before reading can use the three steps):', len(gaps)); [print('     ', g) for g in gaps]
print('NOTE questions:', len(qs), '| sets:', len(sets), '| by level:', dict(collections.Counter(q['difficulty'] for _, q in qs)))
cat = collections.Counter(q['standard'].split('.')[2] + '.' + q['standard'].split('.')[3] for _, q in qs)
tot = len(qs); pp = cat['R.1'] / tot; inf = cat['R.2'] / tot; ag = (cat['R.3'] + cat['V.1']) / tot
print(f"NOTE share of the bank: prose and poetry {pp:.0%} (state 25-35%), informational {inf:.0%} (state 25-35%), across genres and vocabulary {ag:.0%} (state 35-50%)")
sys.exit(1 if bad else 0)
