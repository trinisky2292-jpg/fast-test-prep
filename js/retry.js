/* "Try my mistakes again": builds the next retry round for one math lesson.
 *
 * The owner's rule (2026-12-11), decided per KIND of mistake, not per test:
 *   - missed a kind once            -> same level, new numbers
 *   - missed the same kind twice in a row -> one level easier, on that kind only
 *   - the whole round scored under LOW (50%) -> every missed kind goes one level easier straight away
 *   - right at the easier level     -> back up one level next round, until the original level is reached
 *   - right at the original level   -> that kind is done and leaves the retry
 * Every round opens and closes with the easiest questions in it, and is never shorter than MIN.
 * Pure: no page, no storage. practice.html keeps `state` in storage between rounds.
 */
(function (global) {
  var LEVELS = ['easy', 'medium', 'hard'], MIN = 5, LOW = 50;
  function lv(d) { var i = LEVELS.indexOf(d); return i < 0 ? 1 : i; }
  // Two questions are the same kind when they test the same skill code and open with the same words.
  function kind(q) { return (q.standard || '') + '|' + String(q.question || '').split(/\s+/).slice(0, 4).join(' ').toLowerCase(); }

  // pool: the lesson's questions. last: [{questionId, isCorrect}] of the round just finished.
  // state: { kindKey: { target, level, streak } } from earlier rounds (or {}). rnd: optional random function.
  function plan(pool, last, state, rnd) {
    rnd = rnd || Math.random;
    state = JSON.parse(JSON.stringify(state || {}));
    var byId = {}; pool.forEach(function (q) { byId[q.id] = q; });
    var used = {}, wants = [], rightKinds = [], steppedUp = {};
    last.forEach(function (a) { used[a.questionId] = true; });
    var low = last.length && last.filter(function (a) { return a.isCorrect; }).length / last.length * 100 < LOW, dropped = {};
    last.forEach(function (a) {
      var q = byId[a.questionId]; if (!q) return;
      var k = kind(q), s = state[k];
      if (!a.isCorrect) {
        if (!s) s = state[k] = { target: lv(q.difficulty), level: lv(q.difficulty), streak: 0 };
        s.target = Math.max(s.target, lv(q.difficulty));
        s.streak += 1;
        if ((s.streak >= 2 || (low && !dropped[k])) && s.level > 0) { s.level -= 1; s.streak = 0; dropped[k] = true; }
        wants.push({ kind: k, level: s.level, std: q.standard, target: s.target });
      } else if (s) {
        s.streak = 0;
        if (s.level < s.target) { if (!steppedUp[k]) { steppedUp[k] = true; s.level += 1; wants.push({ kind: k, level: s.level, std: q.standard, target: s.target }); } }
        else if (!steppedUp[k]) delete state[k];   // a kind that just stepped up must still be proven at the higher level
      } else rightKinds.push({ kind: k, level: lv(q.difficulty), std: q.standard });
    });
    if (!wants.length) return { qs: [], state: state, eased: false };

    function take(w) {
      var best = null, bestScore = -1;
      pool.forEach(function (q) {
        if (used[q.id]) return;
        var sc = (kind(q) === w.kind ? 6 : 0) + (q.standard === w.std ? 3 : 0) + (3 - Math.abs(lv(q.difficulty) - w.level)) * (w.level < w.target ? 4 : 2) + rnd() * 0.5; // once eased, the level matters more than the exact kind
        if (sc > bestScore) { bestScore = sc; best = q; }
      });
      if (best) used[best.id] = true;
      return best;
    }
    var qs = [], eased = false;
    wants.forEach(function (w) {
      var q = take(w); if (!q) return;
      qs.push(q); if (lv(q.difficulty) < w.target) eased = true;
      // If the nearest new problem is a slightly different kind, the history follows it, so a second miss still counts.
      var k2 = kind(q), from = state[w.kind];
      if (k2 !== w.kind && from) { var to = state[k2]; state[k2] = to ? { target: Math.max(to.target, from.target), level: Math.min(to.level, from.level), streak: Math.max(to.streak, from.streak) } : { target: from.target, level: from.level, streak: from.streak }; }
    });
    // Fill a short round with kinds the child just got right (confidence), then anything left.
    for (var i = 0; qs.length < MIN && i < 20; i++) {
      var w = rightKinds.length ? rightKinds[i % rightKinds.length] : { kind: '', level: 0, std: '' };
      var q = take(w); if (!q) break; qs.push(q);
    }
    // Easiest first (a warm-up), and one of the easiest saved for last (end on a win).
    qs.sort(function (a, b) { return lv(a.difficulty) - lv(b.difficulty); });
    if (qs.length >= 4 && lv(qs[1].difficulty) < lv(qs[qs.length - 1].difficulty)) qs.push(qs.splice(1, 1)[0]);
    return { qs: qs, state: state, eased: eased };
  }

  global.FastRetry = { plan: plan, kind: kind, MIN: MIN, LOW: LOW };
})(typeof window !== 'undefined' ? window : globalThis);
