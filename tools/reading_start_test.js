// Rules test for the reading starting check and steps (js/readingtest.js). Run: node tools/reading_start_test.js
const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..');
const g = {}; new Function('window', fs.readFileSync(path.join(root, 'js/readingtest.js'), 'utf8').replace("typeof window !== 'undefined' ? window : globalThis", 'window'))(g);
const T = g.FastReadingTest, files = ['e1', 'c1', 'c2', 'c3'].map(c => JSON.parse(fs.readFileSync(path.join(root, 'data/books/ela-reading/' + c + '.json'), 'utf8')));
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log('FAIL', m); } };
// 1. Every sitting: 3 sets, the first from the short sets, the other two from two different files, 16 to 24 questions.
for (let i = 0; i < 500; i++) {
  const s = T.pickStart(files, {}); ok(s && s.length === 3, 'three sets');
  ok(/^e1-/.test(s[0].id), 'first set is a short set'); ok(s[1].id.split('-')[0] !== s[2].id.split('-')[0], 'two different parts');
  const n = s.reduce((a, x) => a + x.questions.length, 0); ok(n >= 16 && n <= 24, 'length ' + n);
  ok(s[0].questions.every(q => q.difficulty === 'easy'), 'short set is first level');
}
// 2. Placement on simulated children: p = chance right by level.
const sim = (pe, pm, ph) => { const c = [0, 0, 0, 0]; for (let i = 0; i < 2000; i++) { const s = T.pickStart(files, {}); c[T.place(s.flatMap(x => x.questions).map(q => ({ difficulty: q.difficulty, isCorrect: Math.random() < (q.difficulty === 'easy' ? pe : q.difficulty === 'hard' ? ph : pm) })))]++; } return c.map(x => Math.round(x / 20)); };
const all = sim(1, 1, 1), none = sim(0, 0, 0), low = sim(0.45, 0.15, 0.05), mid = sim(0.9, 0.5, 0.2), high = sim(0.95, 0.8, 0.6);
console.log('share placed at step 1/2/3 (%):', { allRight: all.slice(1), noneRight: none.slice(1), struggling: low.slice(1), middle: mid.slice(1), strong: high.slice(1) });
ok(all[3] === 100, 'all right is step 3'); ok(none[1] === 100, 'none right is step 1'); ok(low[1] >= 80, 'struggling child mostly step 1'); ok(mid[2] >= 60, 'middle child mostly step 2'); ok(high[3] >= 70, 'strong child mostly step 3'); ok(low[3] <= 1, 'struggling child almost never step 3');
// 3. Step moves.
let s = { step: 1 }; s = T.move(s, 'short', 0.8); ok(s.step === 1, 'one good set does not move'); s = T.move(s, 'short', 0.83); ok(s.step === 2 && s.moved === 'up', 'two good sets move up');
s = T.move(s, 'short', 1); ok(s.step === 2 && !s.up, 'practice below the step does not count');
s = T.move(s, 'set', 0.3); s = T.move(s, 'set', 0.5); s = T.move(s, 'set', 0.3); ok(s.step === 2, 'two lows must be in a row'); s = T.move(s, 'set', 0.2); ok(s.step === 1 && s.moved === 'down', 'two lows in a row move back');
s = { step: 3 }; s = T.move(s, 'full', 0.9); s = T.move(s, 'full', 0.9); ok(s.step === 3, 'step 3 is the top'); ok(T.move({}, 'full', 1).step === undefined, 'no step, no move');
console.log(fails ? fails + ' FAILED' : 'all reading start rules pass'); process.exit(fails ? 1 : 0);
