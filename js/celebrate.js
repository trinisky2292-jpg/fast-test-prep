/* End-of-test result: 75% or more is a pass (green, confetti). 70 to 74 is yellow, almost there. Under 70 is red with a push to try again. */
(function (global) {
  var PASS = 75;
  // Each step up gets a bigger reward.
  var TIERS = [
    { min: 100, badge: '🏆 Perfect score', msg: 'Perfect! You got every one right.', pieces: 320, claps: 5.5, cls: 'gold' },
    { min: 90, badge: '🌟 Excellent', msg: 'Excellent work! You are ahead of the pass mark.', pieces: 240, claps: 4.5, cls: 'gold' },
    { min: 80, badge: '⭐ Great job', msg: 'Great job! That is a strong score.', pieces: 160, claps: 3.5, cls: 'pass' },
    { min: 75, badge: '★ Passed', msg: 'You passed! Nice work.', pieces: 90, claps: 2.5, cls: 'pass' }
  ];
  function result(right, total) {
    var pct = total ? Math.round(right / total * 100) : 0, tier = null;
    for (var i = 0; i < TIERS.length; i++) if (pct >= TIERS[i].min) { tier = TIERS[i]; break; }
    var msg = tier ? tier.msg
      : pct >= 70 ? 'So close! You need ' + PASS + '% to pass. Look at the ones you missed and try again.'
      : 'Not there yet. You need ' + PASS + '% to pass. Go through the steps below, then try again. You can do this.';
    return { pct: pct, pass: !!tier, tier: tier, msg: msg };
  }
  function html(right, total, opts) {
    // On a state-level test the estimated state level sets the mood (opts.level): Level 3 or higher is never a brain freeze.
    var lv = opts && opts.level, lvOk = lv >= 3;
    var r = result(right, total), near = !r.pass && (r.pct >= 70 || lvOk), cls = r.pass ? r.tier.cls : near ? 'near' : 'fail';
    // Five stars right under the score, one for every 20 points, in halves; at least half a star for finishing.
    // Same rule as js/stats.js (which counts them toward trophies).
    var got = Math.max(0.5, Math.min(5, Math.round(r.pct / 10) / 2)), row = '';
    for (var i = 0; i < 5; i++) row += got >= i + 1 ? '<i class="on">⭐</i>' : got > i ? '<i class="half"><b>⭐</b><s>⭐</s></i>' : '<i>⭐</i>';
    var w = Math.floor(got), word = (w ? w + (got % 1 ? ' and a half' : '') : 'half a') + (got <= 1 ? ' star' : ' stars');
    var need = Math.min(100, Math.ceil(((got + 0.5) * 20 - 5) / 5) * 5);
    var stars = '<div class="stars" aria-label="' + word + ' of 5">' + row + '</div>' +
      '<p class="starline">' + (got >= 5 ? 'All 5 stars! Excellent.' : 'You earned ' + word + '. Score ' + need + '% next time for more.') + '</p>';
    // Trophies by score (owner's rule, same as js/stats.js): 80 to 89% = 1, 90% and up = 2, 100% adds the Super Brain.
    var soft = opts && opts.noTrophy, cups = soft ? 0 : r.pct >= 90 ? 2 : r.pct >= 80 ? 1 : 0, sb = !soft && r.pct >= 100;
    stars += (cups ? '<div class="cups">' + (sb ? '<i>🧠</i>' : '') + (cups === 2 ? '<i>🏆</i><i>🏆</i>' : '<i>🏆</i>') + '</div>' : '') +
      '<p class="cupline">' + (soft ? (r.pct >= 70 ? (soft === 'step' ? 'Step 1 and Step 2 tests earn stars. Trophies 🏆 come at Step 3, the state level.' : (soft === 'same' ? 'A retry of the same questions earns stars only.' : 'A warm-up round earns stars only.') + ' Take a quiz at full level to win a trophy 🏆.') : '') : sb ? 'Super Brain! A perfect score wins 2 trophies and the Super Brain.' : cups === 2 ? 'You won 2 trophies! Score 100% for the Super Brain.' : cups === 1 ? 'You won a trophy! Score 90% next time for 2.' : r.pct >= 70 ? 'Score 80% to win a trophy 🏆.' : '') + '</p>';
    // Under 70% (red): a brain-freeze animation and a plain, kind push toward the lesson. Never a dead end:
    // the lesson and quiz buttons sit just below (js/stats.js nextStep).
    if (r.pct < 70 && !lvOk) stars += '<div class="freeze" aria-hidden="true"><span class="spray"><b>❄️</b><b>❄️</b><b>❄️</b><b>❄️</b></span><i class="fbrain">🧠</i><span class="frost">🧊</span></div>' +
      '<p class="coldline">Brain freeze! This area needs a lot more work.</p><p class="coldsub">Do the lesson, then come back and try the practice again. That is how you thaw it out.</p>';
    return '<div class="big ' + (r.pass ? 'pass' : near ? 'near' : 'fail') + '">' + r.pct + '%</div>' + stars +
      '<div class="badge ' + cls + '">' + (r.pass ? r.tier.badge : lvOk ? 'On grade level' : near ? 'Almost there' : 'Keep going') + '</div>' +
      '<p class="outof">' + right + ' of ' + total + ' correct</p>' + (r.pct < 70 || (lv && !r.pass) ? '' : '<p>' + r.msg + '</p>');
  }
  function confetti(count) {
    if (global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches) return false;
    var c = document.createElement('canvas'); c.id = 'confetti';
    c.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:999';
    document.body.appendChild(c);
    var w = c.width = global.innerWidth, h = c.height = global.innerHeight, x = c.getContext('2d');
    var cols = ['#1f9d55', '#f5b800', '#2563eb', '#e11d48', '#9333ea', '#06b6d4'], p = [];
    for (var i = 0; i < (count || 160); i++) p.push({ x: Math.random() * w, y: -20 - Math.random() * h * 0.5, vx: (Math.random() - 0.5) * 3, vy: 2 + Math.random() * 4, s: 6 + Math.random() * 7, r: Math.random() * 6, vr: (Math.random() - 0.5) * 0.3, c: cols[i % cols.length] });
    var t0 = Date.now();
    (function tick() {
      var el = Date.now() - t0; x.clearRect(0, 0, w, h);
      p.forEach(function (q) { q.x += q.vx; q.y += q.vy; q.r += q.vr; x.save(); x.translate(q.x, q.y); x.rotate(q.r); x.globalAlpha = el > 3000 ? Math.max(0, 1 - (el - 3000) / 1000) : 1; x.fillStyle = q.c; x.fillRect(-q.s / 2, -q.s / 4, q.s, q.s / 2); x.restore(); });
      if (el < 4000) global.requestAnimationFrame(tick); else c.remove();
    })();
    return true;
  }
  // A round of applause, made on the device itself: many short claps. No sound file, no cost.
  function applause(secs) {
    var AC = global.AudioContext || global.webkitAudioContext; if (!AC) return false;
    try {
      var ac = new AC(), now = ac.currentTime, len = secs || 3.2;
      var buf = ac.createBuffer(1, ac.sampleRate * 0.05, ac.sampleRate), d = buf.getChannelData(0);
      for (var i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 3);
      for (var n = 0; n < Math.round(len * 48); n++) {
        var at = now + Math.random() * len, s = ac.createBufferSource(), g = ac.createGain(), f = ac.createBiquadFilter();
        s.buffer = buf; s.playbackRate.value = 0.8 + Math.random() * 0.6; f.type = 'bandpass'; f.frequency.value = 1200 + Math.random() * 1600;
        var fade = Math.min(1, (at - now) / 0.4) * Math.min(1, (now + len - at) / 1.2);
        g.gain.value = 0.22 * fade; s.connect(f); f.connect(g); g.connect(ac.destination); s.start(at);
      }
      setTimeout(function () { try { ac.close(); } catch (e) {} }, (len + 0.5) * 1000);
      return true;
    } catch (e) { return false; }
  }
  // Call once when the end screen appears.
  function celebrate(right, total, soundOn) {
    var r = result(right, total); if (!r.pass) return r;
    r.confetti = confetti(r.tier.pieces); r.applause = soundOn ? applause(r.tier.claps) : false; return r;
  }
  global.FastCelebrate = { applause: applause, celebrate: celebrate, PASS: PASS, result: result, html: html, confetti: confetti };
})(window);
