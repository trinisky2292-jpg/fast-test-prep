/* Builds a full Grade 6 reading practice test from the passage bank.
 * 36 questions over 6 passage sets, in the state's published shares by reporting category:
 *   Reading Prose and Poetry 25-35%, Reading Informational Text 25-35%,
 *   Reading Across Genres and Vocabulary 35-50%.
 * Sets the child has not seen come first. Each new test is a mix: mostly new material, with some of
 * the skills missed on an earlier test (owner, 2026-12-11: a mix, not a retest of what was missed). */
(function (global) {
  var TOTAL = 36, TARGET = { PP: 11, IN: 11, AG: 14 }, PER_FILE = 2, SET_MIN = 4, SET_MAX = 8, MIN_SKILLS = 10, SKILL_MAX = 5, DUE_MAX = 9; // about one question in four may be on a skill missed before
  var NAMES = {
    'ELA.6.R.1.1': 'Plot, setting and characters', 'ELA.6.R.1.2': 'Theme', 'ELA.6.R.1.3': 'Point of view', 'ELA.6.R.1.4': 'Poetry forms',
    'ELA.6.R.2.1': 'Text structure and features', 'ELA.6.R.2.2': 'Central idea', 'ELA.6.R.2.3': "Author's purpose", 'ELA.6.R.2.4': 'Arguments and claims',
    'ELA.6.R.3.1': 'Figurative language', 'ELA.6.R.3.3': 'Comparing texts', 'ELA.6.R.3.4': 'Appeals in an argument',
    'ELA.6.V.1.2': 'Word parts', 'ELA.6.V.1.3': 'Words in context'
  };
  var CATS = { PP: 'Reading Prose and Poetry', IN: 'Reading Informational Text', AG: 'Reading Across Genres and Vocabulary' };
  function cat(std) { var m = /\.R\.(\d)\./.exec(std || ''); return m && m[1] === '1' ? 'PP' : m && m[1] === '2' ? 'IN' : 'AG'; }
  function shuffle(a, rnd) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(rnd() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  // files: the three bank files. seen: {setId: time last used}. due: {standard: tests still owed}.
  function build(files, seen, due, rnd) {
    rnd = rnd || Math.random; seen = seen || {}; due = due || {};
    for (var attempt = 0; attempt < 400; attempt++) {
      var sets = [], pull = Math.floor(rnd() * files.length); // only one file pulls in a set with a missed skill; the rest stay new
      files.forEach(function (f, fi) {
        var all = (f.sets || []).filter(function (s) { return s.questions && s.questions.length >= SET_MIN; });
        var fresh = shuffle(all.filter(function (s) { return !seen[s.id]; }), rnd);
        var old = all.filter(function (s) { return seen[s.id]; }).sort(function (a, b) { return seen[a.id] - seen[b.id]; });
        // One set that holds an owed skill moves to the front, so the skill can come back.
        var order = fresh.concat(old), at = -1;
        order.forEach(function (s, i) { if (at < 0 && s.questions.some(function (q) { return due[q.standard]; })) at = i; });
        if (at > 0 && fi === pull) order.unshift(order.splice(at, 1)[0]);
        var reach = Math.min(order.length, PER_FILE + Math.floor(attempt / 4));
        sets = sets.concat(shuffle(order.slice(0, reach), rnd).slice(0, PER_FILE));
      });
      var picked = fill(sets, due, rnd);
      if (picked) {
        shuffle(sets, rnd);
        var out = [];
        sets.forEach(function (s) { s.questions.forEach(function (q) { if (picked[q.id]) { q._set = s; out.push(q); } }); });
        return { sets: sets, questions: out };
      }
    }
    return null;
  }

  // Choose questions from the six sets so each category meets its target and every set is used fairly.
  function fill(sets, due, rnd) {
    var picked = {}, perSet = {}, stdUsed = {}, n = 0, dueUsed = 0;
    sets.forEach(function (s) { perSet[s.id] = 0; });
    var order = ['PP', 'IN', 'AG'];
    for (var c = 0; c < order.length; c++) {
      for (var k = 0; k < TARGET[order[c]]; k++) {
        var best = null, bestScore = -1e9;
        sets.forEach(function (s) {
          if (perSet[s.id] >= SET_MAX) return;
          s.questions.forEach(function (q) {
            if (picked[q.id] || cat(q.standard) !== order[c] || (stdUsed[q.standard] || 0) >= SKILL_MAX) return;
            var score = -10 * perSet[s.id] + (due[q.standard] ? (dueUsed >= DUE_MAX ? -8 : (stdUsed[q.standard] || 0) < 2 ? 6 : 0) : 0) - 3 * (stdUsed[q.standard] || 0) + rnd();
            if (score > bestScore) { bestScore = score; best = { s: s, q: q }; }
          });
        });
        if (!best) return null;
        picked[best.q.id] = true; perSet[best.s.id]++; stdUsed[best.q.standard] = (stdUsed[best.q.standard] || 0) + 1; n++; if (due[best.q.standard]) dueUsed++;
      }
    }
    if (n !== TOTAL || Object.keys(stdUsed).length < MIN_SKILLS) return null;
    for (var i = 0; i < sets.length; i++) if (perSet[sets[i].id] < SET_MIN) return null;
    return picked;
  }

  // After a test: a missed skill is owed on the next two tests; a skill answered right pays one back.
  function settle(due, results) { // results: [{standard, isCorrect}]
    var by = {}; due = due || {};
    results.forEach(function (r) { var b = by[r.standard] = by[r.standard] || { n: 0, miss: 0 }; b.n++; if (!r.isCorrect) b.miss++; });
    Object.keys(by).forEach(function (s) { if (by[s].miss) due[s] = 2; else if (due[s]) { due[s]--; if (due[s] <= 0) delete due[s]; } });
    return due;
  }

  // ---- The reading starting check and the three steps (same idea as math, js/climb.js) ----
  // Reading questions belong to a passage, so the check is three whole sets: one short first-level set, then two
  // full-length sets from two different parts of the test. It only decides where the child BEGINS.
  // Steps: 1 Foundations (the short sets), 2 Building (full-length passages one at a time), 3 State level (the full test).
  var STEP_KEY = 'fast-step-reading', STEP_NAMES = ['', 'Foundations', 'Building', 'State level'];
  function pickStart(files, seen, rnd) {
    rnd = rnd || Math.random; seen = seen || {};
    var one = function (sets) {
      var c = sets.filter(function (s) { return s.questions && s.questions.length >= 4 && s.questions.length <= 8; });
      var un = c.filter(function (s) { return !seen[s.id]; }), from = un.length ? un : c;
      return from.length ? from[Math.floor(rnd() * from.length)] : null;
    };
    var first = one((files[0] || {}).sets || []), rest = shuffle(files.slice(1), rnd).slice(0, 2).map(function (f) { return one(f.sets || []); });
    var sets = [first].concat(rest).filter(Boolean);
    return sets.length === 3 ? sets : null;
  }
  // Placement counts proof, as in math: a middle-level question right is 1 point, a hard one right is 2.
  // Step 3 needs 55% of the points and 2 hard ones right. Under 20% of the points, or under half of the
  // first-level questions right, is Step 1. Between is Step 2. (Cut lines are ours; tune them with real children.)
  function place(rows) {
    var pts = 0, max = 0, hardOk = 0, easyN = 0, easyOk = 0;
    rows.forEach(function (r) {
      if (r.difficulty === 'hard') { max += 2; if (r.isCorrect) { pts += 2; hardOk++; } }
      else if (r.difficulty === 'easy') { easyN++; if (r.isCorrect) easyOk++; }
      else { max += 1; if (r.isCorrect) pts++; }
    });
    if ((easyN && easyOk / easyN < 0.5) || !max || pts < 0.2 * max) return 1;
    return pts >= 0.55 * max && hardOk >= 2 ? 3 : 2;
  }
  // After practice at the child's own step: two results of 75% or more move up one step; two in a row under 40% move back one.
  // kind: 'short' (a Start-here set), 'set' (a full-length passage set), 'full' (the full test).
  function move(state, kind, pct) {
    var s = { step: state.step, at: state.at, up: state.up || 0, low: state.low || 0, moved: '' };
    if (!s.step) return s;
    var mine = s.step === 1 ? kind === 'short' : s.step === 2 ? kind === 'set' : kind === 'full';
    if (!mine) return s;
    if (pct >= 0.75) { s.up++; s.low = 0; if (s.step < 3 && s.up >= 2) { s.step++; s.up = 0; s.moved = 'up'; } }
    else if (pct < 0.4) { s.low++; s.up = 0; if (s.step > 1 && s.low >= 2) { s.step--; s.low = 0; s.moved = 'down'; } }
    else { s.low = 0; }
    return s;
  }

  global.FastReadingTest = { pickStart: pickStart, place: place, move: move, STEP_KEY: STEP_KEY, STEP_NAMES: STEP_NAMES, build: build, settle: settle, cat: cat, NAMES: NAMES, CATS: CATS, TOTAL: TOTAL, MINUTES: 120 };
})(typeof window !== 'undefined' ? window : globalThis);
