// "If you took the FAST today": an estimated state level and scale score from a STATE-LEVEL practice test.
//
// The level ranges are the state's own (FDOE FAST fact sheet 2026-27, Table 1; Rule 6A-1.09422). Level 3 is
// "On Grade Level" and its lowest score is the state's passing score.
//
// The state publishes NO table from percent right to scale score: the real test is adaptive and pattern-scored.
// So the percent bands below are OUR estimate, set on the careful side (a child must score higher here than we
// think the state needs, so we under-promise). They must be re-checked against real family score reports.
// Never shown for the starting check or a Step 1 / Step 2 test: those use easier questions.
(function (global) {
  var RANGES = { math6: [[168, 212], [213, 228], [229, 238], [239, 253], [254, 287]], reading6: [[161, 208], [209, 224], [225, 236], [237, 249], [250, 284]] };
  var BANDS = [0, 45, 60, 75, 90, 100];                    // percent on our state-level test where each level starts
  var NAMES = ['Well below grade level', 'Below grade level', 'On grade level', 'Proficient', 'Exemplary'];   // the state's names
  var KEY = 'fast-levels-';

  function estimate(pct, test) {
    var r = RANGES[test || 'math6'], i = 4; pct = isFinite(pct) ? Math.max(0, Math.min(100, pct)) : 0;
    while (i > 0 && pct < BANDS[i]) i--;
    var lo = r[i][0], hi = r[i][1], f = (pct - BANDS[i]) / (BANDS[i + 1] - BANDS[i]);
    return { level: i + 1, lo: lo, hi: hi, about: Math.min(hi, Math.round(lo + f * (hi - lo))), name: NAMES[i], pct: pct, three: r[2][0] };
  }

  // Keep each state-level result so we can name the climb ("you started at Level 1, now you are at Level 3").
  function record(pct, test) {
    var e = estimate(pct, test), list = [];
    try { list = JSON.parse(localStorage.getItem(KEY + (test || 'math6')) || '[]'); } catch (x) {}
    if (!Array.isArray(list)) list = [];
    list = list.filter(function (x) { return x && typeof x.level === 'number'; });
    e.first = list.length ? list[0].level : null; e.last = list.length ? list[list.length - 1].level : null;
    list.push({ at: Date.now(), level: e.level, about: e.about, pct: e.pct });
    try { localStorage.setItem(KEY + (test || 'math6'), JSON.stringify(list.length > 60 ? [list[0]].concat(list.slice(-59)) : list)); } catch (x) {}
    return e;
  }

  // One plain sentence for the child, by level. The next goal is always one level up.
  function message(e) {
    var climb = e.first && e.first < e.level ? 'You started at Level ' + e.first + '. Now you are at Level ' + e.level + '. ' : '';
    var m = e.level === 1 ? 'The goal is Level 3. First we bring you up to a 2. Do the lessons below, then test again.'
      : e.level === 2 ? 'The goal is Level 3, and you are one level away. Work on the lessons below, then test again.'
      : e.level === 3 ? 'That is on grade level, the goal. A little more practice here makes it safe.'
      : e.level === 4 ? 'That is very good. Keep it warm with a test now and then.'
      : 'That is the best there is. You do not need more practice here.';
    return climb + m;
  }
  function spoken(e) { return 'If you took the FAST today, you would score about ' + e.about + '. That is Level ' + e.level + '. This is our estimate from this practice test. ' + message(e); }

  function html(e) {
    var ok = e.level >= 3, col = ok ? '#1f8a4c' : '#c0392b';
    var bar = [1, 2, 3, 4, 5].map(function (n) {
      var on = n === e.level;
      return '<div style="flex:1;padding:7px 0;text-align:center;font-weight:800;border-radius:8px;border:2px solid ' + (on ? col : '#d5dbe3') + ';background:' + (on ? col : '#fff') + ';color:' + (on ? '#fff' : n >= 3 ? '#1f8a4c' : '#8a94a1') + '">' + n + '</div>';
    }).join('');
    return '<div class="nextbox" style="text-align:left"><h3>If you took the FAST today</h3>' +
      '<p style="margin:6px 0 2px;font-size:1.05em">You would score about <b style="font-size:1.5em;color:' + col + '">' + e.about + '</b></p>' +
      '<p style="margin:0 0 8px"><b style="color:' + col + '">Level ' + e.level + ' · ' + e.name + '</b> <span style="color:#555">(Level ' + e.level + ' is ' + e.lo + ' to ' + e.hi + ')</span></p>' +
      '<div style="display:flex;gap:6px;margin:8px 0">' + bar + '</div>' +
      (ok ? '' : '<p style="margin:6px 0;color:#c0392b;font-weight:700">This is below the goal. Level 3 starts at ' + e.three + '.</p>') +
      '<p style="margin:6px 0">' + message(e) + '</p>' +
      '<p style="margin:8px 0 0;font-size:.82em;color:#666">This is our estimate from this practice test, not a state score. The real test gives each child different questions, so the real score can be higher or lower.</p></div>';
  }

  global.FastScore = { RANGES: RANGES, BANDS: BANDS, estimate: estimate, record: record, message: message, spoken: spoken, html: html };
})(typeof window !== 'undefined' ? window : globalThis);
