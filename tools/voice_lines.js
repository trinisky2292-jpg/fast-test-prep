// Lists every line the practice page can speak for the given math lessons, with the key the page will look up.
// Usage: node tools/voice_lines.js 1-5 [2-9 ...]  ->  JSON on stdout: [{key, parts:[...]}]
const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..');
const win = { speechSynthesis: null, fetch: () => Promise.reject() };
new Function('window', fs.readFileSync(path.join(root, 'js/speak.js'), 'utf8'))(win);
const S = win.FastSpeak, page = fs.readFileSync(path.join(root, 'practice.html'), 'utf8');
const m = page.match(/const OK_LINE = '([^']+)', NO_LINE = '([^']+)'/); if (!m) throw new Error('OK_LINE / NO_LINE not found in practice.html');
const OK = m[1], NO = m[2], out = new Map();
const add = (text, parts) => { const t = S.spoken(text); if (t) out.set(S.key(t), (parts || [text]).map(S.spoken)); };
add(OK); add('Voice on.'); add('Now look at the question and the answer together.');   // quiz.html
for (const k of ['RETRY_LINE', 'SECOND_LINE', 'SHOW_LINE', 'BOARD_LINE', 'WHOLE_LINE']) { const x = page.match(new RegExp(k + " = '([^']+)'")); if (!x) throw new Error(k + ' not found in practice.html'); add(x[1]); }
// "reading" lists the lines the reading page speaks: the result line plus the right answer for every question.
// "talk" lists what the teacher says when she teaches a lesson (lesson.html): every line of every lesson's talk, plus her two replies.
if (process.argv.includes('talk')) {
  add('Yes. You got it.'); add('Not quite. Listen to this.');
  for (const b of ['math', 'grammar', 'vocab']) for (const t of JSON.parse(fs.readFileSync(path.join(root, 'data/books/' + b + '.json'), 'utf8')).topics || []) for (const l of t.lessons || []) for (const p of l.talk || []) add(typeof p === 'string' ? p : (p.say || p.ask || p.example || p.text));
}
const lessons = process.argv.slice(2).filter(c => c !== 'reading' && c !== 'essay' && c !== 'talk');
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
// "essay" lists what the essay page speaks: every lesson, both step lists, and the helper's writing-board lines.
// The board lines must be built the same way as showMeHow() in writing.html.
if (process.argv.includes('essay')) {
  const d = JSON.parse(fs.readFileSync(path.join(root, 'data/books/writing.json'), 'utf8'));
  const chunks = s => s.split(/\n\n+/).filter(x => x.trim()).forEach(x => add(x));
  const stepTalk = a => a.map((m, i) => 'Step ' + (i + 1) + '. ' + m.title + '. ' + m.do).join('\n\n');
  for (const L of d.lessons || []) { if (L.talk) L.talk.forEach(x => add(typeof x === 'string' ? x : (x.ask || x.example))); else chunks(L.title + '.\n\n' + L.teach); }
  // Must match stepTalkList() in writing.html.
  const stepLines = (head, intro, a) => { add(head); if (intro) add(intro); a.forEach((m, i) => { add('Step ' + (i + 1) + '. ' + (m.say || (m.title + '. ' + m.do))); if (m.example) { add('Look at my example.'); add(m.example); } }); add('Those are the steps. Now you try, one step at a time.'); };
  if (d.method[0].say) stepLines('How to write an argue essay.', d.methodIntro, d.method); else chunks('How to write an argue essay.\n\n' + stepTalk(d.method));
  if (d.methodExplain) { if (d.methodExplain[0].say) stepLines('How to write an explain essay.', d.methodExplainIntro, d.methodExplain); else chunks('How to write an explain essay.\n\n' + stepTalk(d.methodExplain)); }
  add('Now it is your turn. Do not copy my sentence. Write your own sentence in your essay box.');
  add('Yes. You got it.'); add('Not quite. Listen to this.');
  add('Here is my whole essay. Look at how I did each part. Then write your own, in your own words.');
  add('First, one big thing. This is an explain essay, so do not pick a side or give your opinion. Watch how I explain instead.');
  add('First, one big thing. This is an argue essay, and I cannot tell which side you picked. Watch how I pick a side.');
  for (const pr of d.prompts || []) {
    if (!pr.model) continue;
    const EXPO = pr.mode === 'expository', model = pr.model.split(/\n\s*\n/).map(s => s.trim()).filter(Boolean);
    model.forEach((para, k) => {
      const sents = para.replace(/([.!?]["”’]?)\s+(?=[A-Z“"])/g, '$1\u0001').split('\u0001').map(s => s.trim()).filter(Boolean);
      let part, sentence, why;
      if (k === 0) { part = 'the first paragraph'; sentence = sents[sents.length - 1]; why = ['It answers the question in the prompt in one sentence.', EXPO ? 'It tells the reader the points I will explain. It does not pick a side.' : 'It picks ONE side, so the reader knows what I will prove.', 'Everything else in my essay will connect back to it.']; }
      else if (k === model.length - 1) { part = 'the conclusion'; sentence = sents[0]; why = ['It says my main idea again, in new words.', 'It adds no new facts. A conclusion only wraps up.']; }
      else { part = 'body paragraph ' + k; sentence = sents.filter(s => /source|according to|passage/i.test(s))[0] || sents[0]; why = ['It names the source, so the reader knows where the fact came from. That is called citing.', 'It is in my own words. I did not copy the source.', 'My next sentence will explain why this fact matters.']; }
      add('Watch how I write ' + part + '.'); add('I will write: ' + sentence); add('I wrote it this way because: ' + why.join(' '));
    });
  }
}
process.stdout.write(JSON.stringify([...out].map(([key, parts]) => ({ key, parts }))));
