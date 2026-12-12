// Run: node tools/climb_rule_test.js
// Simulated children take the starting test many times. Prints where each kind of child is placed, and control cases.
const fs = require('fs'); require('../js/climb.js'); const C = globalThis.FastClimb;
const pool = []; for (let n = 1; n <= 8; n++) { const f = JSON.parse(fs.readFileSync(`data/books/math-practice/t${n}.json`, 'utf8')); Object.values(f).forEach(s => s.questions.forEach(q => pool.push(q))); }
let seed = 7; const rnd = () => (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;
const byCat = {}; pool.forEach(q => (byCat[C.cat(q)] = byCat[C.cat(q)] || []).push(q));
function sit(p) { const st = C.start(rnd); let bug = ''; for (let i = 0; i < C.TOTAL; i++) { const q = C.pick(st, byCat[st.order[st.hist.length]], {}, rnd); if (!q) { bug = 'SHORT'; break; } if (st.used[q.id]) bug = 'DUP'; const ok = typeof p === 'function' ? p(q, i) : rnd() < p[C.LEVELS.indexOf(q.difficulty)]; C.record(st, q, ok); } return { st, bug, place: C.place(st.hist) }; }
const kids = { 'needs foundations (easy 50%, medium 30%, hard 25%)': [.5, .3, .25], 'shaky basics (easy 65%, medium 40%, hard 25%)': [.65, .4, .25], 'building (easy 88%, medium 55%, hard 30%)': [.88, .55, .3], 'near state level (easy 93%, medium 72%, hard 45%)': [.93, .72, .45], 'state level (easy 95%, medium 82%, hard 60%)': [.95, .82, .6], 'strong (easy 98%, medium 92%, hard 80%)': [.98, .92, .8], 'guessing only (25% everywhere)': [.25, .25, .25] };
const N = 1200; let bugs = 0;
for (const [name, p] of Object.entries(kids)) { const c = { 1: 0, 2: 0, 3: 0 }; let pct = 0; const pts = []; for (let i = 0; i < N; i++) { const r = sit(p); if (r.bug) bugs++; c[r.place.step]++; pts.push(r.place.points); pct += r.place.right / r.place.total; } console.log(name.padEnd(52), 'Step1', (c[1] / N * 100).toFixed(0).padStart(3) + '%', 'Step2', (c[2] / N * 100).toFixed(0).padStart(3) + '%', 'Step3', (c[3] / N * 100).toFixed(0).padStart(3) + '%', '| avg percent right', (pct / N * 100).toFixed(0), '| points 10th-50th-90th', (pts.sort((x, y) => x - y), [pts[N * .1 | 0], pts[N * .5 | 0], pts[N * .9 | 0]].join('-'))); }
console.log('bugs (short test or repeated question):', bugs);
// Controls
const all = sit(() => true), none = sit(() => false);
console.log('all right -> Step 3:', all.place.step === 3, '| reached hard in every area:', Object.values(all.place.areas).every(a => a.mark === 'strong'));
console.log('all wrong -> Step 1:', none.place.step === 1, '| every question stayed easy:', none.st.hist.every(h => h.level === 0));
const cnt = {}; all.st.hist.forEach(h => cnt[h.cat] = (cnt[h.cat] || 0) + 1); console.log('area counts match shares:', JSON.stringify(cnt) === JSON.stringify(Object.fromEntries(Object.keys(cnt).map(k => [k, C.SHARES[k]]))), JSON.stringify(cnt));
const eo = sit(q => q.difficulty === 'easy'); console.log('every first-level one right, every harder one wrong -> Step 2:', eo.place.step === 2);
console.log('first four are one easy question from each area:', new Set(all.st.hist.slice(0, 4).map(h => h.cat)).size === 4 && all.st.hist.slice(0, 4).every(h => h.level === 0));
const alt = sit((q, i) => i % 2 === 0); console.log('right then wrong -> level goes up then down:', alt.st.hist.some(h => h.level === 1) && alt.st.hist.every((h, i, a) => { const prev = a.slice(0, i).filter(x => x.cat === h.cat).pop(); return !prev || h.level === Math.max(0, Math.min(2, prev.level + (prev.correct ? 1 : -1))); }));
const lucky = C.place([0,1,2,3,4,5].map(i => ({ cat: 'GR', level: i < 2 ? 1 : 0, correct: i < 2, standard: 's' + i }))); console.log('two right higher up but two first-level misses -> Start here, not Strong:', lucky.areas.GR.mark === 'start');
const skills = new Set(all.st.hist.map(h => h.standard)); console.log('different skills asked in one sitting:', skills.size, 'of', C.TOTAL);
// Steps after later tests (no localStorage in node: pass the record in)
globalThis.localStorage = { d: {}, getItem(k) { return this.d[k] || null; }, setItem(k, v) { this.d[k] = v; } };
let s = { step: 1, low: 0, tests: 0, path: [1] };
console.log('75% at Step 1 -> Step 2:', C.afterTest(75, s).step === 2, '| 74% stays:', C.afterTest(74, { step: 1 }).step === 1);
console.log('90% at Step 3 stays 3:', C.afterTest(90, { step: 3 }).step === 3);
s = { step: 2, low: 0 }; const a1 = C.afterTest(30, s), a2 = C.afterTest(35, s); console.log('one low test stays, second low test goes back:', a1.step === 2 && a2.step === 1 && a2.moved === 'down');
s = { step: 2, low: 0 }; C.afterTest(30, s); C.afterTest(55, s); console.log('low, then middle, then low -> stays (not two in a row):', C.afterTest(30, s).step === 2);
console.log('Step 1 never goes below 1:', (() => { const t = { step: 1, low: 1 }; return C.afterTest(10, t).step === 1; })());
console.log('allowed levels:', Object.keys(C.allowed(1)).join(), '|', Object.keys(C.allowed(2)).join(), '|', Object.keys(C.allowed(3)).join());
