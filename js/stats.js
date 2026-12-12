/* Works out how a child is doing from the tests saved on this device, and draws it:
 *   FastStats.mini(section, el)  -> the small "How you are doing" block at the end of every practice and test
 *   FastStats.page(el)           -> the full progress area (progress.html)
 * Scores are always percentages. Every area that needs help carries a link to start work on it.
 * Reads only: fast-sessions-list, fast-session-<id>, fast-seen-reading, and data/skills-g6.json. */
(function (global) {
  var PASS = 75, RECENT = 12, WEAK = 70, STRONG = 75, MIN = 2;
  // The owner's color rule for every score: under 70 red, 70 to 74 yellow, 75 and up green, 90 and up is excellent.
  var TONE = { bad: '#c0392b', near: '#b27400', good: '#2e7d5b' };
  function tone(p) { return p < WEAK ? 'bad' : p < STRONG ? 'near' : 'good'; }
  // Stars for each finished test: 5 stars, one for every 20 points, in halves (10% = half, 50% = 2 and a half,
  // 75% = 4, 95% = 5). Finishing always earns at least half a star.
  // Trophies come from the score of each test (owner's rule): 80 to 89% = 1 trophy, 90% and up = 2 trophies,
  // 100% = 2 trophies and a Super Brain.
  var MAXSTARS = 5;
  function stars(p) { return Math.max(0.5, Math.min(MAXSTARS, Math.round(p / 10) / 2)); }
  function trophies(p) { return p >= 90 ? 2 : p >= 80 ? 1 : 0; }
  function brain(p) { return p >= 100 ? 1 : 0; }
  function starWord(n) { var w = Math.floor(n), h = n % 1 ? (w ? ' and a half' : 'half a') : ''; return w ? w + h + (n === 1 ? ' star' : ' stars') : h + ' star'; }
  function starRow(n, cls) {
    var out = ''; for (var i = 0; i < MAXSTARS; i++) out += n >= i + 1 ? '<i class="on">⭐</i>' : n > i ? '<i class="half"><b>⭐</b><s>⭐</s></i>' : '<i>⭐</i>';
    return '<span class="' + cls + '" aria-label="' + starWord(n) + ' of ' + MAXSTARS + '">' + out + '</span>';
  }
  function reward(list, section, opts) {
    var mine = list.filter(function (s) { return s.section === section; }); if (!mine.length) return '';
    var last = mine[mine.length - 1], p = last.pct, got = stars(p), name = SUBJECTS[section].toLowerCase();
    var total = 0, cups = 0, brains = 0; mine.forEach(function (s) { total += stars(s.pct); if (!s.mode) { cups += trophies(s.pct); brains += brain(s.pct); } });
    var count = function (n) { var w = Math.floor(n); return w ? w + (n % 1 ? ' and a half' : '') : 'half a'; };
    var soft = !!last.mode, won = soft ? 0 : trophies(p), wonLine = !soft && brain(p) ? '🧠 Super Brain! 🏆🏆 A perfect score wins 2 trophies and the Super Brain.' : won === 2 ? '🏆🏆 You just won 2 trophies!' : won === 1 ? '🏆 You just won a trophy!' : '';
    var earned = 'This test earned ' + starWord(got) + (won ? ' and ' + won + (won === 1 ? ' trophy' : ' trophies') : '') + '.';
    var have = 'You have ' + count(total) + ' ' + name + (total <= 1 ? ' star' : ' stars') + (cups ? (brains ? ', ' : ' and ') + cups + (cups === 1 ? ' trophy 🏆' : ' trophies 🏆') : '') + (brains ? ' and ' + brains + (brains === 1 ? ' Super Brain 🧠' : ' Super Brains 🧠') : '') + '.';
    var next = soft ? (last.mode === 'step' ? 'Step 1 and Step 2 tests earn stars. Trophies come at Step 3, the state level.' : (last.mode === 'same' ? 'That was a retry of the same questions, so it earns stars only.' : 'That was a warm-up round, so it earns stars only.') + ' Trophies come from a quiz at full level.') : p >= 100 ? 'That is the best score there is. Do it again!' : p >= 90 ? 'Score 100% to win the Super Brain 🧠.' : p >= 80 ? 'Score 90% or more next time to win 2 trophies 🏆🏆.' : 'Score 80% or more next time to win a trophy 🏆.';
    return '<div class="st-reward">' + (opts && opts.noStars ? '' : starRow(got, 'st-stars')) + (wonLine ? '<p class="st-won">' + wonLine + '</p>' : '') + '<p><b>' + earned + '</b> ' + have + '</p><p>' + next + '</p></div>';
  }
  var SUBJECTS = { math: 'Math', reading: 'Reading' }, COLOR = { math: '#1f3a5f', reading: '#2e7d5b' };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function read(k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } }
  function pct(a, b) { return b ? Math.round(a / b * 100) : 0; }
  function isBlank(sel) {
    if (sel == null || sel === '') return true;
    return String(sel).split(' | ').every(function (x) { return /\(blank\)\s*$/.test(x); });
  }
  var indexP = null;
  function index() { return indexP || (indexP = fetch('data/skills-g6.json').then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; })); }

  // Every finished practice and test, oldest first, for one subject or all.
  function sessions(section) {
    return read('fast-sessions-list', []).filter(function (s) { return s && s.sessionId && s.total && SUBJECTS[s.section] && (!section || s.section === section); })
      .map(function (s) { return { id: s.sessionId, section: s.section, total: s.total, pct: s.percentage != null ? s.percentage : pct(s.score, s.total), at: s.completedAt || 0, full: s.total >= 30 && s.mode !== 'step', step: s.mode === 'step', mode: s.mode || '' }; })
      .sort(function (a, b) { return a.at - b.at; });
  }

  // Per skill: the most recent answers decide. Math is grouped by lesson, reading by the state's skill.
  function skills(list, idx) {
    var by = {};
    list.slice().reverse().forEach(function (s, si) {
      var d = read('fast-session-' + s.id, null); if (!d || !Array.isArray(d.answers)) return;
      d.answers.forEach(function (a) {
        if (isBlank(a.selected)) return;
        var key = s.section === 'math' ? (String(a.questionId || '').match(/^(\d+-\d+)-/) || [])[1] : a.standard;
        if (!key) return;
        var meta = idx && (s.section === 'math' ? idx.math[key] : idx.reading.skills[key]); if (!meta) return;
        var g = by[s.section + ':' + key] = by[s.section + ':' + key] || { section: s.section, key: key, title: meta.title, area: meta.area, right: 0, total: 0, now: 0 };
        if (si === 0 && !a.isCorrect) g.now++;
        if (g.total >= RECENT) return;
        g.total++; if (a.isCorrect) g.right++;
      });
    });
    return Object.keys(by).map(function (k) { var g = by[k]; g.pct = pct(g.right, g.total); g.level = g.total < MIN ? 'new' : g.pct < WEAK ? 'weak' : g.pct < STRONG ? 'mid' : 'strong'; return g; });
  }

  // Where the "start working on it" link goes.
  function link(g, idx) {
    if (g.section === 'math') return g.pct < 50 ? { href: 'lesson.html?subject=math&lesson=' + encodeURIComponent(g.key), text: 'Do this lesson' } : { href: 'practice.html?lesson=' + encodeURIComponent(g.key), text: 'Practice this' };
    var seen = read('fast-seen-reading', {}), best = null;
    Object.keys(idx.reading.sets).forEach(function (id) {
      var n = idx.reading.sets[id].skills[g.key] || 0; if (!n) return;
      var score = n * 10 - (seen[id] ? 100 : 0);
      if (!best || score > best.score) best = { id: id, score: score };
    });
    return best ? { href: 'reading.html?set=' + encodeURIComponent(best.id), text: 'Practice with a passage' } : { href: 'ela.html', text: 'Reading practice' };
  }

  // One subject per graph: a line with a dot for every finished test, its score above and its date below.
  function chart(list, section, opts) {
    opts = opts || {};
    var W = Math.max(300, Math.min(560, opts.width || 560)), narrow = W < 420;
    var pts = list.filter(function (x) { return x.section === section; }).slice(narrow ? -6 : -10), n = pts.length; if (!n) return '';
    var H = narrow ? 220 : opts.small ? 200 : 240, L = 44, R = 22, T = 26, B = 34, out = '', c = COLOR[section];
    var Y = function (v) { return T + (100 - v) / 100 * (H - T - B); };
    var X = function (i) { return n === 1 ? (L + W - R) / 2 : L + 16 + i * (W - R - L - 32) / (n - 1); };
    [0, 25, 50, 75, 100].forEach(function (v) {
      out += '<line x1="' + L + '" y1="' + Y(v) + '" x2="' + (W - R) + '" y2="' + Y(v) + '" stroke="' + (v === PASS ? '#e0a100' : '#dfe4ea') + '" stroke-width="' + (v === PASS ? 2 : 1) + '"' + (v === PASS ? ' stroke-dasharray="6 5"' : '') + '/>';
      out += '<text x="' + (L - 6) + '" y="' + (Y(v) + 4) + '" text-anchor="end" font-size="12" fill="#5d6b7a">' + v + '%</text>';
    });
    if (n > 1) out += '<polyline fill="none" stroke="' + c + '" stroke-width="3" stroke-linejoin="round" points="' + pts.map(function (p, i) { return X(i).toFixed(1) + ',' + Y(p.pct).toFixed(1); }).join(' ') + '"/>';
    var every = !narrow && n > 7 ? 2 : 1;
    pts.forEach(function (p, i) {
      var x = X(i).toFixed(1), last = i === n - 1, d = new Date(p.at);
      out += '<circle cx="' + x + '" cy="' + Y(p.pct).toFixed(1) + '" r="' + (p.full ? 6.5 : 4.5) + '" fill="' + (p.full ? TONE[tone(p.pct)] : '#fff') + '" stroke="' + TONE[tone(p.pct)] + '" stroke-width="2.5"/>';
      if (n <= 7 || last) out += '<text x="' + x + '" y="' + (Y(p.pct) - 11).toFixed(1) + '" text-anchor="middle" font-size="' + (last ? 14 : 12) + '" font-weight="' + (last ? 800 : 600) + '" fill="' + TONE[tone(p.pct)] + '" paint-order="stroke" stroke="#fff" stroke-width="4">' + p.pct + '%</text>';
      if (!isNaN(d) && ((n - 1 - i) % every === 0)) out += '<text x="' + x + '" y="' + (H - 12) + '" text-anchor="middle" font-size="11" fill="#5d6b7a">' + esc(d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })) + '</text>';
    });
    return '<svg class="st-chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + SUBJECTS[section] + ' scores over time, as percentages, with the date of each test">' + out + '</svg>' +
      '<div class="st-key"><span><i class="dot full" style="background:#5d6b7a;border-color:#5d6b7a"></i>Full test</span><span><i class="dot" style="border-color:#5d6b7a"></i>Practice</span><span><i style="background:' + TONE.good + '"></i>75% and up</span><span><i style="background:' + TONE.near + '"></i>70 to 74%</span><span><i style="background:' + TONE.bad + '"></i>Under 70%</span><span><i style="background:#e0a100;height:3px;vertical-align:4px"></i>Goal ' + PASS + '%</span></div>';
  }

  // "Up 8 points from your last full math test."
  function gain(list, section) {
    var mine = list.filter(function (s) { return s.section === section; }); if (!mine.length) return '';
    var last = mine[mine.length - 1], kind = last.full ? 'full ' + SUBJECTS[section].toLowerCase() + ' test' : last.step ? SUBJECTS[section].toLowerCase() + ' step test' : SUBJECTS[section].toLowerCase() + ' practice';
    var prev = mine.slice(0, -1).filter(function (s) { return s.full === last.full && s.step === last.step; }).pop();
    if (!prev) return 'This is your first ' + kind + '. Do another one and your progress will show here.';
    var d = last.pct - prev.pct;
    return d > 0 ? 'Up ' + d + (d === 1 ? ' point' : ' points') + ' from your last ' + kind + '. Nice work.' : d < 0 ? 'Down ' + (-d) + (-d === 1 ? ' point' : ' points') + ' from your last ' + kind + '. The areas below will help.' : 'The same score as your last ' + kind + '.';
  }

  function rows(list, idx, max) {
    return list.slice(0, max).map(function (g) { var l = link(g, idx);
      return '<div class="st-row ' + g.level + '"><div class="st-name"><b>' + esc(g.title) + '</b><span>' + esc(g.area) + ' · ' + g.right + ' of the last ' + g.total + ' right</span></div><div class="st-bar"><i style="width:' + Math.max(4, g.pct) + '%"></i></div><div class="st-pct st-t-' + tone(g.pct) + '">' + g.pct + '%</div>' +
        (g.level === 'strong' ? '<span class="st-ok">' + (g.pct >= 90 ? '🌟 Excellent' : 'Strong') + '</span>' : '<a class="st-go" href="' + l.href + '">' + l.text + ' →</a>') + '</div>'; }).join('');
  }
  var worst = function (a, b) { return a.pct - b.pct || b.total - a.total; };

  // After every test: say how it went and ask what they want to do next. Never a dead end.
  function nextStep(section, list, weak, idx, lesson, opts2) {
    var last = list[list.length - 1], p = last.pct, btn = function (href, text, main) { return '<a class="st-go' + (main ? '' : ' st-alt') + '" href="' + href + '">' + esc(text) + ' →</a>'; };
    var other = weak.filter(function (g) { return !(lesson && g.section === 'math' && g.key === lesson); })[0], out = [], head, codes, at, nxt;
    if (section === 'math' && lesson && idx.math[lesson]) {
      codes = Object.keys(idx.math); at = codes.indexOf(lesson); nxt = codes[at + 1];
      if (p >= STRONG) {
        head = (p >= 90 ? 'Excellent work on this lesson!' : 'You did well on this lesson.') + ' What do you want to do next?';
        if (other) out.push(btn(link(other, idx).href, 'Work on my weak point: ' + other.title, true));
        if (nxt) out.push(btn('lesson.html?subject=math&lesson=' + encodeURIComponent(nxt), 'Go on to the next lesson: ' + idx.math[nxt].title, !other));
        if (p < 100) out.push(btn('practice.html?lesson=' + encodeURIComponent(lesson) + '&fix=1', 'Try the ones I missed, with new problems', false));
        if (!nxt) out.push(btn('practice.html?lesson=full', 'You reached the last lesson. Take the full practice test', !other));
      } else {
        head = opts2 && opts2.low2 ? 'Two tough rounds in a row. The lesson will help more than another retry.' : p >= WEAK ? 'Almost there on this lesson. One more push?' : 'This lesson needs more work. Do the lesson and come back, or retry right now.';
        out.push(btn('lesson.html?subject=math&lesson=' + encodeURIComponent(lesson), p >= WEAK ? 'Look at the lesson again' : 'Do the lesson first', p < WEAK));
        out.push(btn('practice.html?lesson=' + encodeURIComponent(lesson) + '&fix=1', 'Try my mistakes again, with new problems', p >= WEAK));
        out.push(btn('practice.html?lesson=' + encodeURIComponent(lesson) + '&again=1', 'Retry the same questions', false));
      }
      out.push(btn('book.html?subject=math', 'All math lessons', false));
    } else {
      var home = section === 'math' ? 'book.html?subject=math' : 'ela.html', word = section === 'math' ? 'math lessons' : 'reading';
      head = p >= STRONG ? (p >= 90 ? 'Excellent work!' : 'You did well on this one.') + ' What do you want to do next?' : p >= WEAK ? 'Almost at the goal. Work on a weak point, then try again.' : 'Work on a weak point first, then try again.';
      if (other) out.push(btn(link(other, idx).href, 'Work on my weak point: ' + other.title, true));
      out.push(btn(home, p >= STRONG ? 'Keep going in ' + word : 'Back to ' + word, !other));
    }
    var why = other && p >= STRONG ? '<p class="st-note">We suggest <b>' + esc(other.title) + '</b> next, because you scored ' + other.pct + '% on it. Or stay on your path and keep going.</p>' : '';
    return '<div class="st-next"><h3>' + esc(head) + '</h3>' + why + '<div class="st-nextbtns">' + out.join('') + '</div></div>';
  }

  function mini(section, el, opts) {
    if (!el) return;
    opts = opts || {};
    index().then(function (idx) {
      var list = sessions(section); if (!list.length || !idx) { el.innerHTML = ''; return; }
      var sk = skills(list, idx), weak = sk.filter(function (g) { return g.level === 'weak' || g.level === 'mid'; }).sort(function (a, b) { return (b.now > 0) - (a.now > 0) || worst(a, b); });
      var fromNow = weak.filter(function (g) { return g.now > 0; }).length;
      el.innerHTML = nextStep(section, list, weak, idx, opts.lesson, opts) + '<div class="st-box"><h3>How you are doing in ' + SUBJECTS[section].toLowerCase() + '</h3><p class="st-gain">' + esc(gain(list, section)) + '</p>' + reward(list, section, { noStars: !!global.FastCelebrate }) + chart(list, section, { small: true, width: el.clientWidth - 36 }) +
        '<h4>' + (weak.length ? 'Areas to work on' + (fromNow ? ', starting with this test' : '') : 'No weak areas right now') + '</h4>' + (weak.length ? rows(weak, idx, 3) : '<p class="st-note">Keep taking tests to keep every skill strong.</p>') +
        '<p class="st-more"><a href="progress.html">See all my progress →</a></p></div>';
    });
  }

  // Top of the learning pages: the child's weak points, worst first, each with a button to start on it.
  function start(section, el) {
    if (!el) return;
    index().then(function (idx) {
      var list = sessions(section); if (!list.length || !idx) { el.innerHTML = ''; return; }
      var weak = skills(list, idx).filter(function (g) { return g.level === 'weak' || g.level === 'mid'; }).sort(worst);
      if (!weak.length) { el.innerHTML = '<div class="st-box st-start"><h3>🌟 No weak points right now</h3><p class="st-note">Every skill you have tried is at 75% or better. Pick any lesson below, or take a test to keep them strong.</p></div>'; return; }
      el.innerHTML = '<div class="st-box st-start"><h3>Start here: your weak points</h3><p class="st-note">From your tests. The first one needs the most help. Tap its button to work on it.</p>' + rows(weak, idx, 5) +
        '<p class="st-more">' + (weak.length > 5 ? (weak.length - 5) + ' more. ' : '') + '<a href="progress.html">See all my progress →</a></p></div>';
    });
  }

  function page(el) {
    index().then(function (idx) {
      var all = sessions();
      if (!idx) { el.innerHTML = '<div class="st-box"><p>Your progress could not be loaded. Check the connection and open this page again.</p></div>'; return; }
      if (!all.length) { el.innerHTML = '<div class="st-box st-empty"><h3>Nothing to show yet</h3><p>Finish one practice or test and your scores, your progress and the areas to work on will show here.</p><p><a class="st-go" href="book.html?subject=math">Start math →</a> <a class="st-go" href="ela.html">Start reading →</a></p></div>'; return; }
      var html = '<div class="st-cards">';
      Object.keys(SUBJECTS).forEach(function (s) {
        var mine = all.filter(function (x) { return x.section === s; }); if (!mine.length) { html += '<div class="st-card"><h3>' + SUBJECTS[s] + '</h3><p class="st-note">No ' + SUBJECTS[s].toLowerCase() + ' yet.</p><a class="st-go" href="' + (s === 'math' ? 'book.html?subject=math' : 'ela.html') + '">Start ' + SUBJECTS[s].toLowerCase() + ' →</a></div>'; return; }
        var last = mine[mine.length - 1], best = Math.max.apply(null, mine.map(function (x) { return x.pct; }));
        html += '<div class="st-card"><h3>' + SUBJECTS[s] + '</h3><div class="st-big st-t-' + tone(last.pct) + '">' + last.pct + '%' + (last.pct >= 90 ? ' <span class="st-ex">🌟 Excellent</span>' : '') + '</div><p class="st-note">Latest score · best ' + best + '% · ' + mine.length + (mine.length === 1 ? ' finished' : ' finished') + '</p><p class="st-gain">' + esc(gain(all, s)) + '</p>' + reward(all, s) + '</div>';
      });
      html += '</div>';
      Object.keys(SUBJECTS).forEach(function (s) { var g = chart(all, s, { width: el.clientWidth - 36 }); if (g) html += '<div class="st-box"><h3>' + SUBJECTS[s] + ' scores over time</h3>' + g + '</div>'; });
      var sk = skills(all, idx), weak = sk.filter(function (g) { return g.level === 'weak'; }).sort(worst), mid = sk.filter(function (g) { return g.level === 'mid'; }).sort(worst), strong = sk.filter(function (g) { return g.level === 'strong'; }).sort(function (a, b) { return b.pct - a.pct; });
      html += '<div class="st-box"><h3>Needs help (' + weak.length + ')</h3>' + (weak.length ? '<p class="st-note">Start with the first one. Each has a button to begin.</p>' + rows(weak, idx, 99) : '<p class="st-note">Nothing here. Good.</p>') + '</div>';
      if (mid.length) html += '<div class="st-box"><h3>Getting there (' + mid.length + ')</h3>' + rows(mid, idx, 99) + '</div>';
      if (strong.length) html += '<details class="st-box"><summary><h3 style="display:inline">Strong (' + strong.length + ')</h3></summary>' + rows(strong, idx, 99) + '</details>';
      // By area: the picture a parent wants first.
      var areas = {}; sk.forEach(function (g) { var a = areas[g.area] = areas[g.area] || { right: 0, total: 0, section: g.section }; a.right += g.right; a.total += g.total; });
      html += '<div class="st-box"><h3>By area</h3>' + Object.keys(areas).map(function (n) { var a = areas[n], p = pct(a.right, a.total);
        return '<div class="st-row ' + (p < WEAK ? 'weak' : p < STRONG ? 'mid' : 'strong') + '"><div class="st-name"><b>' + esc(n) + '</b><span>' + SUBJECTS[a.section] + ' · ' + a.total + ' recent answers</span></div><div class="st-bar"><i style="width:' + Math.max(4, p) + '%"></i></div><div class="st-pct st-t-' + tone(p) + '">' + p + '%</div></div>'; }).join('') + '</div>';
      var recent = all.slice(-6).reverse();
      html += '<div class="st-box"><h3>Latest tests</h3>' + recent.map(function (s) { var d = new Date(s.at);
        return '<a class="st-past" href="past.html?s=' + encodeURIComponent(s.id) + '"><b class="st-t-' + tone(s.pct) + '">' + s.pct + '%</b><span>' + SUBJECTS[s.section] + (s.full ? ' full test' : s.step ? ' step test' : ' practice') + ' · ' + s.total + ' questions · ' + (isNaN(d) ? '' : d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })) + '</span><i>Look again →</i></a>'; }).join('') +
        '<p class="st-more"><a href="past.html">All past tests →</a></p></div>';
      el.innerHTML = html;
    });
  }
  global.FastStats = { start: start, tone: tone, stars: stars, trophies: trophies, starRow: starRow, starWord: starWord, _reward: reward, mini: mini, page: page, _sessions: sessions, _skills: skills, _gain: gain, _index: index };
})(window);
