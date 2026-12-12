// Checks the graph answer tool: every right drawing is accepted, wrong ones are not, and its
// numbers match the grid drawn by js/figure.js. Run: node tools/graph_tool_test.js
global.window = global; require('../js/figure.js'); require('../js/graphtool.js');
const F = global.FastGraph, Fig = global.FastFigure; let bad = 0;
const T = (name, cond) => { if (!cond) { bad++; console.log('FAIL', name); } };
const S = g => ({ g: Object.assign(F.blank(), g), correct: null });
const grid = { xmin: -10, xmax: 10, ymin: -10, ymax: 10 };
// 1. the tool puts a dot exactly where figure.js draws the same point
for (const b of [grid, { xmin: 0, xmax: 10, ymin: 0, ymax: 10 }, { xmin: -5, xmax: 5, ymin: -5, ymax: 5 }, { xmin: 0, xmax: 20, ymin: 0, ymax: 40 }]) {
  const svg = Fig.html(Object.assign({ type: 'coordplane', points: [{ x: 3, y: 2 }] }, b)), m = /<circle cx="([\d.]+)" cy="([\d.]+)" r="5.5"/.exec(svg);
  const G = F.geom({ kind: 'plot', base: b, answer: [[3, 2]] });
  T('grid match ' + JSON.stringify(b), m && Math.abs(+m[1] - G.X(3)) < 0.11 && Math.abs(+m[2] - G.Y(2)) < 0.11);
  const p = G.snap(G.X(3) + 4, G.Y(2) - 5); T('snap to crossing', p && p[0] === 3 && p[1] === 2);
  T('outside is ignored', G.snap(-40, 5) === null);
}
for (const b of [{ min: -10, max: 10, step: 1 }, { min: 0, max: 2, step: 0.25 }, { min: -3, max: 3, step: 0.5 }]) {
  const svg = Fig.html(Object.assign({ type: 'numberline', points: [{ at: b.min + b.step }] }, b)), m = /<circle cx="([\d.]+)" cy="62" r="6.5"/.exec(svg);
  const G = F.geom({ kind: 'nl', base: b, answer: [0] });
  T('line match ' + JSON.stringify(b), m && Math.abs(+m[1] - G.X(b.min + b.step)) < 0.11);
  const p = G.snap(G.X(b.min + b.step) + 3); T('snap to tick', p && Math.abs(p[0] - (b.min + b.step)) < 1e-9);
}
// 2. plot
let q = { interact: { kind: 'plot', base: grid, answer: [[-3, 4], [2, -5]] } };
T('plot ok', F.ok(q));
T('plot right any order', F.correct(q, S({ pts: [[2, -5], [-3, 4]] })));
T('plot swapped x,y is wrong', !F.correct(q, S({ pts: [[4, -3], [2, -5]] })));
T('plot one missing is not answered', !F.answered(q, S({ pts: [[-3, 4]] })));
let s = S({}); F.tap(q, s, [1, 1]); F.tap(q, s, [1, 1]); T('tap again removes', s.g.pts.length === 0);
F.tap(q, s, [1, 1]); F.tap(q, s, [2, 2]); F.tap(q, s, [3, 3]); T('third tap does not add', s.g.pts.length === 2 && s.g.full === true);
q = { interact: { kind: 'plot', base: grid, answer: [[5, 0]] } }; s = S({}); F.tap(q, s, [1, 1]); F.tap(q, s, [5, 0]); T('single point is replaced', s.g.pts.length === 1 && F.correct(q, s));
// 3. line: any two points on it count; a point off it does not; the same point twice does not
q = { interact: { kind: 'line', base: { xmin: 0, xmax: 10, ymin: 0, ymax: 10 }, answer: [[0, 0], [2, 4]] } };
T('line through other points', F.correct(q, S({ pts: [[1, 2], [4, 8]] })));
T('line reversed', F.correct(q, S({ pts: [[5, 10], [0, 0]] })));
T('line off by one is wrong', !F.correct(q, S({ pts: [[0, 0], [2, 5]] })));
T('line parallel is wrong', !F.correct(q, S({ pts: [[1, 3], [2, 5]] })));
q.interact.segment = true; T('segment needs the end points', !F.correct(q, S({ pts: [[1, 2], [2, 4]] })) && F.correct(q, S({ pts: [[2, 4], [0, 0]] })));
T('a line needs two different points', !F.ok({ interact: { kind: 'line', base: grid, answer: [[1, 1], [1, 1]] } }));
// 4. number line and inequality
q = { interact: { kind: 'nl', base: { min: -2, max: 2, step: 0.5 }, answer: [-1.5] } };
T('nl right', F.correct(q, S({ pts: [[-1.5]] }))); T('nl opposite is wrong', !F.correct(q, S({ pts: [[1.5]] })));
q = { interact: { kind: 'ineq', base: { min: -10, max: 10, step: 1 }, answer: { from: 3, dir: 'right', open: true } } };
T('ineq right', F.correct(q, S({ pts: [[3]], open: true, dir: 'right' })));
T('ineq closed is wrong', !F.correct(q, S({ pts: [[3]], open: false, dir: 'right' })));
T('ineq other way is wrong', !F.correct(q, S({ pts: [[3]], open: true, dir: 'left' })));
T('ineq needs circle and arrow', !F.answered(q, S({ pts: [[3]], open: true })));
// 5. x and y boxes
q = { interact: { kind: 'xy', answer: [-4, 2.5] } };
T('xy right', F.correct(q, S({ x: '-4', y: '2.5' }))); T('xy swapped is wrong', !F.correct(q, S({ x: '2.5', y: '-4' })));
T('xy blank not answered', !F.answered(q, S({ x: '-4', y: '' }))); T('xy lone minus not answered', !F.answered(q, S({ x: '-', y: '2' })));
s = S({}); '-4'.split('').forEach(k => F.key(q, s, k === '-' ? '−' : k)); F.press(q, s, 'y'); '2.5'.split('').forEach(k => F.key(q, s, k)); T('typing fills x then y', F.correct(q, s));
// 6. words and drawing never throw, and the right answer is never drawn before the answer is checked
for (const qq of [{ interact: { kind: 'plot', base: grid, answer: [[-3, 4]] } }, { interact: { kind: 'line', base: grid, answer: [[0, 0], [2, 4]] } }, { interact: { kind: 'nl', base: { min: -2, max: 2, step: 0.5 }, answer: [-1.5] } }, { interact: { kind: 'ineq', base: { min: -10, max: 10, step: 1 }, answer: { from: 3, dir: 'right', open: true } } }, q]) {
  const st = S({}); const open = F.html(qq, st, false); T('no answer shown early ' + qq.interact.kind, !/#1f8a4c/.test(open) && typeof F.answerText(qq) === 'string' && F.given(qq, st) === 'No answer' && F.instruction(qq).length > 10);
  st.correct = false; T('locked draws ' + qq.interact.kind, F.html(qq, st, true).length > 50);
}
T('bad question is refused', !F.ok({ interact: { kind: 'plot', base: { xmin: 0 }, answer: [[1, 1]] } }) && !F.ok({}) && !F.ok({ interact: { kind: 'nope' } }));
console.log(bad ? bad + ' FAILED' : 'all pass');
// 7. the small move arrows
{ const qq = { interact: { kind: 'plot', base: grid, answer: [[3, 2]] } }, s2 = S({ pts: [[2, 2]] }); F.press(qq, s2, 'm-r'); T('arrow moves right', F.correct(qq, s2));
  s2.g.pts = [[10, 10]]; F.press(qq, s2, 'm-r'); F.press(qq, s2, 'm-u'); T('arrow stops at the edge', s2.g.pts[0][0] === 10 && s2.g.pts[0][1] === 10);
  const nq = { interact: { kind: 'nl', base: { min: -2, max: 2, step: 0.25 }, answer: [-0.75], label: 'A point at −3/4' } }, s3 = S({ pts: [[-0.5]] }); F.press(nq, s3, 'm-l'); T('arrow moves one tick', F.correct(nq, s3) && F.answerText(nq) === 'A point at −3/4'); }
console.log(bad ? bad + ' FAILED (after arrows)' : 'arrows pass');
// 8. found in review
{ const xq = { interact: { kind: 'xy', answer: [2, -3] } };
  T('"2." counts as 2', F.correct(xq, S({ x: '2.', y: '-3' }))); T('a lone point is not an answer', !F.answered(xq, S({ x: '.', y: '1' })));
  const pq = { interact: { kind: 'line', base: grid, answer: [[0, 0], [2, 4]] } }, s4 = S({}); F.tap(pq, s4, [1, 1]); F.tap(pq, s4, [2, 2]); F.tap(pq, s4, [3, 3]); F.tap(pq, s4, [1, 1]); T('the "full" note clears when a point is removed', s4.g.full === false);
  T('refuses a number line that cannot be drawn', !F.ok({ interact: { kind: 'nl', base: { min: 0, max: 100, step: 1 }, answer: [5] } }));
  T('refuses an answer off the ticks', !F.ok({ interact: { kind: 'nl', base: { min: -2, max: 2, step: 0.5 }, answer: [0.3] } }) && !F.ok({ interact: { kind: 'nl', base: { min: -2, max: 2, step: 0.5 }, answer: [5] } }));
  T('refuses a point off the grid or between crossings', !F.ok({ interact: { kind: 'plot', base: grid, answer: [[11, 0]] } }) && !F.ok({ interact: { kind: 'plot', base: grid, answer: [[1.5, 0]] } }) && !F.ok({ interact: { kind: 'plot', base: grid, answer: [[1, 1], [1, 1]] } }));
  T('refuses an inequality that starts off the line', !F.ok({ interact: { kind: 'ineq', base: { min: -5, max: 5, step: 1 }, answer: { from: 9, dir: 'left', open: true } } }));
  T('still accepts good ones', F.ok({ interact: { kind: 'nl', base: { min: -2, max: 2, step: 0.25 }, answer: [-0.75] } }) && F.ok({ interact: { kind: 'plot', base: grid, answer: [[3, 2]] } }) && F.ok({ interact: { kind: 'ineq', base: { min: -10, max: 10, step: 1 }, answer: { from: 3, dir: 'right', open: true } } }));
  const s5 = S({}); F.press({ interact: { kind: 'plot', base: grid, answer: [[1, 0]] } }, s5, 'm-start'); F.press({ interact: { kind: 'plot', base: grid, answer: [[1, 0]] } }, s5, 'm-r'); T('start button then arrow reaches the answer', F.correct({ interact: { kind: 'plot', base: grid, answer: [[1, 0]] } }, s5));
  // every crossing of the big grid lands where figure.js would draw it
  const G = F.geom({ kind: 'plot', base: grid }); let miss = 0; for (let x = -10; x <= 10; x++) for (let y = -10; y <= 10; y++) { const p = G.snap(G.X(x) + 5, G.Y(y) - 5); if (!p || p[0] !== x || p[1] !== y) miss++; } T('every crossing snaps to itself', miss === 0); }
// every graph question in the bank is accepted by the tool and its own answer is graded right
{ let n = 0, wrong = []; for (const f of [1, 2, 3, 4, 5, 6, 7, 8]) { const d = require('../data/books/math-practice/t' + f + '.json'); for (const c in d) for (const q of d[c].questions || []) if (q.interact) { n++; const it = q.interact, s = S(it.kind === 'xy' ? { x: String(it.answer[0]), y: String(it.answer[1]) } : it.kind === 'nl' ? { pts: it.answer.map(v => [v]) } : it.kind === 'ineq' ? { pts: [[it.answer.from]], open: it.answer.open, dir: it.answer.dir } : { pts: it.answer.map(p => p.slice()) }); if (!F.ok(q) || !F.correct(q, s)) wrong.push(q.id); } } T('bank: ' + n + ' graph questions accepted and their keys grade right ' + wrong.join(','), n > 0 && !wrong.length); console.log('bank graph questions:', n); }
console.log(bad ? bad + ' FAILED (after review)' : 'review cases pass');
