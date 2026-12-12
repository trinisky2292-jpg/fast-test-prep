"""Builds data/skills-g6.json: the small list the progress pages use to name each skill and link to practice.
Run after lessons or reading sets change:  python3 tools/make_skill_index.py"""
import json, glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AREAS = {'NSO': 'Number Sense and Operations', 'AR': 'Algebraic Reasoning', 'GR': 'Geometric Reasoning', 'DP': 'Data Analysis and Probability'}
math = {}
info = {l['code']: l for tp in json.load(open(os.path.join(ROOT, 'data/books/math.json'))).get('topics', []) for l in tp.get('lessons', [])}
for f in sorted(glob.glob(os.path.join(ROOT, 'data/books/math-practice/t*.json'))):
    for code, L in json.load(open(f)).items():
        i = info.get(code, {})
        std = L.get('standard') or i.get('standard') or L['questions'][0].get('standard', '')
        m = re.match(r'MA\.\d+\.([A-Z]+)\.', std)
        math[code] = {'title': L.get('title') or i['title'], 'standard': std, 'area': AREAS.get(m.group(1) if m else '', 'Math')}
js = open(os.path.join(ROOT, 'js/readingtest.js')).read()
names = dict(re.findall(r"'(ELA\.6\.[A-Z]\.\d\.\d)': (?:'|\")(.+?)(?:'|\")[,\n ]", js))
cats = {'R.1': 'Reading Prose and Poetry', 'R.2': 'Reading Informational Text'}
skills = {s: {'title': n, 'area': cats.get(s[6:9], 'Reading Across Genres and Vocabulary')} for s, n in names.items()}
sets = {}
for f in ['c1', 'c2', 'c3']:
    for s in json.load(open(os.path.join(ROOT, 'data/books/ela-reading', f + '.json')))['sets']:
        c = {}
        for q in s['questions']: c[q['standard']] = c.get(q['standard'], 0) + 1
        sets[s['id']] = {'title': s['title'], 'skills': c}
assert len(skills) == 13 and len(math) >= 60, (len(skills), len(math))
json.dump({'math': math, 'reading': {'skills': skills, 'sets': sets}}, open(os.path.join(ROOT, 'data/skills-g6.json'), 'w'), ensure_ascii=False)
print(len(math), 'math lessons,', len(skills), 'reading skills,', len(sets), 'reading sets')
