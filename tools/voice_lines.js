// Lists every line the practice page can speak for the given math lessons, with the key the page will look up.
// Usage: node tools/voice_lines.js 1-5 [2-9 ...]  ->  JSON on stdout: [{key, parts:[...]}]
const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..');
const win = { speechSynthesis: null, fetch: () => Promise.reject() };
new Function('window', fs.readFileSync(path.join(root, 'js/speak.js'), 'utf8'))(win);
const S = win.FastSpeak, page = fs.readFileSync(path.join(root, 'practice.html'), 'utf8');
const m = page.match(/const OK_LINE = '([^']+)', NO_LINE = '([^']+)'/); if (!m) throw new Error('OK_LINE / NO_LINE not found in practice.html');
const OK = m[1], NO = m[2], out = new Map();
const add = (text, parts) => { const t = S.spoken(text); if (t) out.set(S.key(t), (parts || [text]).map(S.spoken)); };
add(OK); add('Voice on.');
// "reading" lists the lines the reading page speaks: the result line plus the right answer for every question.
const lessons = process.argv.slice(2).filter(c => c !== 'reading');
if (process.argv.includes('reading')) {
  const rp = fs.readFileSync(path.join(root, 'reading.html'), 'utf8').match(/const OK_LINE = '([^']+)', NO_LINE = '([^']+)'/);
  if (!rp) throw new Error('OK_LINE / NO_LINE not found in reading.html');
  add(rp[1]);
  const line = (p, picked) => [].concat(picked).slice().sort().map(L => `${L} — ${p.choices[L]}`);
  for (const f of ['c1', 'c2', 'c3']) for (const s of JSON.parse(fs.readFileSync(path.join(root, 'data/books/ela-reading/' + f + '.json'), 'utf8')).sets) for (const q of s.questions) {
    const ans = q.table ? q.table.rows.map(r => `${r.text} → ${q.table.columns[r.answer]}`)
      : (q.partB ? [q, q.partB] : [q]).flatMap((p, k) => line(p, p.correctAnswer).map(x => (q.partB ? `Part ${'AB'[k]}: ` : '') + x));
    add(rp[2] + ' ' + ans.join('. ').replace(/ — /g, ', ').replace(/[.!?]? → /g, ' goes with ') + '.');
  }
}
for (const code of lessons) {
  const set = JSON.parse(fs.readFileSync(path.join(root, 'data/books/math-practice/t' + code.split('-')[0] + '.json'), 'utf8'))[code];
  if (!set) throw new Error('no lesson ' + code);
  for (const q of set.questions) {
    const right = q.choices[q.correctAnswer];
    for (const ans of [right, q.correctAnswer + ', ' + right]) add(NO + ' The answer is ' + ans + '.');
    for (const [L, note] of Object.entries(q.mistakes || {})) add(NO + ' The answer is ' + q.correctAnswer + ', ' + right + '. ' + note, [NO + ' The answer is ' + q.correctAnswer + ', ' + right + '.', note]);
    const steps = q.steps && q.steps.length ? q.steps.map((x, i) => 'Step ' + (i + 1) + '. ' + x) : [q.explanation || ''];
    const all = steps.join(' ') + (q.check ? ' ' + q.check : '');
    add(all, steps.concat(q.check ? [q.check] : []));
  }
}
process.stdout.write(JSON.stringify([...out].map(([key, parts]) => ({ key, parts }))));
