/* Saves a finished practice or test in the same places the older quiz did,
 * so the progress page and weak-areas screen keep working. */
(function (global) {
  function read(key, fallback) { try { return JSON.parse(localStorage.getItem(key)) || fallback; } catch (e) { return fallback; } }
  function save(section, items, meta) {
    // items: [{questionId, selected, correct, isCorrect, standard, questionText}]
    if (!items || !items.length) return null;
    var score = items.filter(function (a) { return a.isCorrect; }).length, total = items.length;
    var sessionId = 'sess-' + Date.now(), now = Date.now();
    var data = { section: section, score: score, total: total, percentage: Math.round(score / total * 100), answers: items, completedAt: now };
    try {
      localStorage.setItem('fast-session-' + sessionId, JSON.stringify(data));
      var wa = read('fast-weak-areas', {});
      items.forEach(function (a) {
        var std = a.standard || 'unknown';
        if (!wa[std]) wa[std] = { wrongCount: 0, totalCount: 0, lastSeen: null };
        wa[std].totalCount += 1;
        if (!a.isCorrect) wa[std].wrongCount += 1;
        wa[std].lastSeen = new Date(now).toISOString();
      });
      localStorage.setItem('fast-weak-areas', JSON.stringify(wa));
      var list = read('fast-sessions-list', []);
      list.push({ sessionId: sessionId, section: section, score: score, total: total, percentage: data.percentage, completedAt: now, mode: (meta && meta.mode) || undefined });   // mode: 'same' or 'eased' rounds earn stars but no trophy
      localStorage.setItem('fast-sessions-list', JSON.stringify(list));
      return sessionId;
    } catch (e) { console.error('score save failed:', e); return null; }
  }
  global.FastSave = { save: save };
})(window);
