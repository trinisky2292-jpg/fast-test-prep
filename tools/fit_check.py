"""Do the Grade 6 math pieces fit together? Book -> lessons -> questions -> skills -> pictures -> voice.
Run: python3 tools/fit_check.py   (prints one line per check; exits 1 if any check fails)"""
import json, re, sys, os, collections
B='data/books/'; book=json.load(open(B+'math.json'))
lessons={l['code']:l for t in book.get('topics',[]) for l in t.get('lessons',[])}
sets={}
for n in range(1,9): sets.update(json.load(open(B+f'math-practice/t{n}.json')))
qs=[(c,q) for c,s in sets.items() for q in s.get('questions',[])]
bad=0
def check(name, problems, show=5):
    global bad
    ok = not problems
    if not ok: bad+=1
    print(('OK   ' if ok else 'FAIL ')+name+('' if ok else f' ({len(problems)}): '+'; '.join(map(str,problems[:show]))))
check('every lesson in the book has a question set', [c for c in lessons if c not in sets])
check('every question set belongs to a lesson in the book', [c for c in sets if c not in lessons])
check('every lesson names a state skill', [c for c,l in lessons.items() if not re.match(r'^MA\.6\.(NSO|AR|GR|DP)\.\d\.\d$', str(l.get('standard','')))])
check('every question id is unique', [k for k,v in collections.Counter(q['id'] for _,q in qs).items() if v>1])
check('every question id starts with its lesson code', [q['id'] for c,q in qs if not q['id'].startswith(c+'-q')])
check('every question skill is a real Grade 6 skill', [q['id'] for c,q in qs if not re.match(r'^MA\.6\.(NSO|AR|GR|DP)\.\d\.\d$', str(q.get('standard') or lessons.get(c,{}).get('standard','')))])
check('every question has a level of easy, medium or hard', [q['id'] for _,q in qs if q.get('difficulty') not in ('easy','medium','hard')])
check('every marked answer is one of the choices', [q['id'] for _,q in qs if q.get('correctAnswer') not in (q.get('choices') or {})])
check('no question has two choices with the same text', [q['id'] for _,q in qs if len(set(str(v).strip() for v in q['choices'].values()))<len(q['choices'])])
check('every question has worked steps or an explanation', [q['id'] for _,q in qs if not (q.get('steps') or q.get('explanation'))])
check('every "where you went wrong" note is for a wrong choice that exists', [q['id'] for _,q in qs if any(k not in q['choices'] or k==q['correctAnswer'] for k in (q.get('mistakes') or {}))])
check('every lesson has at least 10 questions (a full quiz)', [f"{c}:{len(s.get('questions',[]))}" for c,s in sets.items() if len(s.get('questions',[]))<10], 12)
thin=[f"{c}:{len(s['questions'])}" for c,s in sets.items() if len(s.get('questions',[]))<30]
print('NOTE lessons under 30 questions:', ', '.join(thin) or 'none')
by=collections.defaultdict(collections.Counter)
for c,q in qs: by[q.get('standard') or lessons[c]['standard']][q['difficulty']]+=1
check('every skill has easy, medium and hard questions (the steps need all three)', [f"{k} missing {','.join(d for d in ('easy','medium','hard') if not v[d])}" for k,v in sorted(by.items()) if not all(v[d] for d in ('easy','medium','hard'))], 12)
area=collections.Counter((q.get('standard') or lessons[c]['standard']).split('.')[2] for c,q in qs)
print('NOTE questions by area:', dict(area), '| with a picture:', sum(1 for _,q in qs if q.get('figure')))
# Questions answered on a graph or number line (js/graphtool.js). The drawn answer and the
# lettered answer must be the same answer, because other pages still use the letters.
def _g_ok(q):
    it=q['interact']; k=it.get('kind'); a=it.get('answer'); b=it.get('base') or {}
    num=lambda v: isinstance(v,(int,float)) and not isinstance(v,bool)
    if k=='xy': return isinstance(a,list) and len(a)==2 and all(map(num,a)) and bool(q.get('figure'))
    if k in ('plot','line'):
        if not all(num(b.get(x)) for x in ('xmin','xmax','ymin','ymax')): return False
        if not (isinstance(a,list) and a and all(isinstance(p,list) and len(p)==2 and all(float(v).is_integer() for v in p) and b['xmin']<=p[0]<=b['xmax'] and b['ymin']<=p[1]<=b['ymax'] for p in a)): return False
        if k=='line' and (len(a)!=2 or a[0]==a[1]): return False
        return not any([p.get('x'),p.get('y')] in a for p in b.get('points',[])) or k=='line'   # the picture must not show the answer
    if k=='nl':
        st=b.get('step',1)
        return num(b.get('min')) and num(b.get('max')) and isinstance(a,list) and a and all(num(v) and b['min']<=v<=b['max'] and abs((v-b['min'])/st-round((v-b['min'])/st))<1e-9 for v in a) and not any(p.get('at') in a for p in b.get('points',[]))
    if k=='ineq': return num(b.get('min')) and num(b.get('max')) and isinstance(a,dict) and num(a.get('from')) and a.get('dir') in ('left','right') and isinstance(a.get('open'),bool)
    return False
def _g_words(q):
    it=q['interact']; a=it['answer']; M=lambda n: (str(int(n)) if float(n).is_integer() else str(n)).replace('-','−')
    right=q['choices'][q['correctAnswer']]
    if it['kind'] in ('plot','xy','line'):
        pts=[a] if it['kind']=='xy' else a
        return all(f"({M(p[0])}, {M(p[1])})" in right for p in pts)
    if it['kind']=='nl': return all(M(v)==right for v in a)
    return True
gq=[q for _,q in qs if q.get('interact')]
check('every graph question can be answered and checked by the graph tool', [q['id'] for q in gq if not _g_ok(q)])
check('every graph question has the same answer drawn as lettered', [q['id'] for q in gq if _g_ok(q) and not _g_words(q)])
print('NOTE questions answered on a graph or number line:', len(gq), dict(collections.Counter(q['interact']['kind'] for q in gq)))
sys.exit(1 if bad else 0)
