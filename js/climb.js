// The starting test ("climbing test") and the three steps. Pure rules, no page code, so they can be tested alone
// (tools/climb_rule_test.js).
//
// Starting test: 24 questions in the state's skill-area shares. Each area starts easy; a right answer moves that
// area one level harder, a wrong answer one level easier. It only decides where the FIRST practice test begins.
// After that, every practice test moves the step again (FastClimb.afterTest), so one test never decides for good.
//
// Steps: 1 Foundations (easy questions), 2 Building (easy and medium), 3 State level (the full mix).
(function (global) {
  var LEVELS = ['easy', 'medium', 'hard'];
  var SHARES = { NSO: 9, AR: 7, GR: 4, DP: 4 }, TOTAL = 24;
  var STEP_KEY = 'fast-step-math';
  var cat = function (q) { return ((q.standard || '').split('.')[2] || ''); };
  var lvl = function (q) { var i = LEVELS.indexOf(q.difficulty); return i < 0 ? 1 : i; };

  function shuffle(a, rnd) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(rnd() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  // A new sitting: the order of skill areas (one of each first), every area on the easy level.
  function start(rnd) {
    rnd = rnd || Math.random;
    var cats = Object.keys(SHARES), rest = [];
    cats.forEach(function (c) { for (var i = 1; i < SHARES[c]; i++) rest.push(c); });
    return { order: shuffle(cats.slice(), rnd).concat(shuffle(rest, rnd)), level: { NSO: 0, AR: 0, GR: 0, DP: 0 }, used: {}, std: {}, hist: [] };
  }

  // The next question: this position's area, at that area's current level, from a skill not yet asked in this sitting
  // when there is one, and a question this child has not seen before when there is one.
  function pick(state, pool, seen, rnd) {
    rnd = rnd || Math.random; seen = seen || {};
    var c = state.order[state.hist.length]; if (!c) return null;
    var want = state.level[c], mine = pool.filter(function (q) { return cat(q) === c && !state.used[q.id]; });
    if (!mine.length) return null;
    var best = null, bestScore = -1e9;
    mine.forEach(function (q) {
      var s = -4 * Math.abs(lvl(q) - want) - 2 * (state.std[q.standard] || 0) - (seen[q.id] ? 1 : 0) + rnd() * 0.9;
      if (s > bestScore) { bestScore = s; best = q; }
    });
    return best;
  }

  // Record an answer and move that area's level.
  function record(state, q, correct) {
    var c = cat(q), at = lvl(q);
    state.used[q.id] = 1; state.std[q.standard] = (state.std[q.standard] || 0) + 1;
    state.hist.push({ id: q.id, cat: c, level: at, correct: !!correct, standard: q.standard });
    state.level[c] = Math.max(0, Math.min(2, at + (correct ? 1 : -1)));
  }

  // Where the child starts. A climbing test pulls every child toward the middle, so the percent right says little.
  // We count proof instead: from question 5 on, each medium question right is 1 point and each hard one right is 2.
  //   Step 3: CUT.three points or more, with at least 3 hard questions right.
  //   Step 1: fewer than CUT.one points, unless nearly every first-level question was right.
  //   Step 2: everything between.
  // The cut points were set with simulated children who guess right one time in four (tools/climb_rule_test.js).
  // Area marks need proof too: "start" = 2 or more first-level ones missed (this wins); "strong" = 2 or more
  // right at medium or hard; everything else is "close". With 4 questions in an area, one lucky guess must not decide.
  var CUT = { one: 5, three: 12 };
  function place(hist) {
    var by = [{ n: 0, r: 0 }, { n: 0, r: 0 }, { n: 0, r: 0 }], areas = {}, points = 0;
    hist.forEach(function (h, i) {
      by[h.level].n++; if (h.correct) by[h.level].r++;
      if (i >= 4 && h.correct) points += h.level;
      var a = areas[h.cat] = areas[h.cat] || { n: 0, r: 0, upRight: 0, easyMiss: 0 };
      a.n++; if (h.correct) { a.r++; if (h.level >= 1) a.upRight++; } else if (h.level === 0) a.easyMiss++;
    });
    // A child who gets nearly every first-level question right (85% or more) has the foundations: Step 2, even with few points.
    var easyOk = by[0].n >= 5 && by[0].r / by[0].n >= 0.85;
    var step = points >= CUT.three && by[2].r >= 3 ? 3 : points < CUT.one && !easyOk ? 1 : 2;
    Object.keys(areas).forEach(function (c) { var a = areas[c]; a.mark = a.easyMiss >= 2 ? 'start' : a.upRight >= 2 ? 'strong' : 'close'; });
    return { step: step, points: points, easyOk: easyOk, by: by, areas: areas, right: hist.filter(function (h) { return h.correct; }).length, total: hist.length };
  }

  // ----- The step, kept on the device -----
  function read() { try { var s = JSON.parse(localStorage.getItem(STEP_KEY) || 'null'); return s && s.step >= 1 && s.step <= 3 ? s : null; } catch (e) { return null; } }
  function write(s) { try { localStorage.setItem(STEP_KEY, JSON.stringify(s)); } catch (e) {} return s; }
  function setFromStart(p) { var old = read() || {}; return write({ step: p.step, from: 'start', at: Date.now(), low: 0, tests: old.tests || 0, path: (old.path || []).concat(p.step).slice(-30) }); }

  // After every step practice test: 75% or more moves up one step; two in a row under 40% moves back one.
  // Returns { step, was, moved: 'up' | 'down' | '' }.
  function afterTest(pct, cur) {
    cur = cur || read(); if (!cur) return null;
    var was = cur.step, moved = '';
    cur.tests = (cur.tests || 0) + 1;
    if (pct >= 75) { cur.low = 0; if (was < 3) { cur.step = was + 1; moved = 'up'; } }
    else if (pct < 40) { cur.low = (cur.low || 0) + 1; if (cur.low >= 2 && was > 1) { cur.step = was - 1; cur.low = 0; moved = 'down'; } }
    else cur.low = 0;
    cur.at = Date.now(); cur.path = (cur.path || []).concat(cur.step).slice(-30);
    write(cur);
    return { step: cur.step, was: was, moved: moved };
  }

  // Which questions a step's practice test may use.
  function allowed(step) { return step === 1 ? { easy: 1 } : step === 2 ? { easy: 1, medium: 1 } : { easy: 1, medium: 1, hard: 1 }; }

  var NAMES = { 1: 'Foundations', 2: 'Building', 3: 'State level' };
  var AREAS = { NSO: 'Numbers and operations', AR: 'Algebra', GR: 'Geometry', DP: 'Data and probability' };

  global.FastClimb = { CUT: CUT, TOTAL: TOTAL, SHARES: SHARES, LEVELS: LEVELS, NAMES: NAMES, AREAS: AREAS, cat: cat, start: start, pick: pick, record: record, place: place, read: read, write: write, setFromStart: setFromStart, afterTest: afterTest, allowed: allowed };
})(typeof window !== 'undefined' ? window : globalThis);
