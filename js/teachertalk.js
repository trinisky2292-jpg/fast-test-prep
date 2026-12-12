// The teacher teaches a lesson out loud: short lines, one at a time, in a bubble next to her face.
// After a question she waits so the child can think, then gives the answer. (Owner's teaching rules, LEARNING-ALGORITHM.md section 12.)
// A line is a string, or { example: 'what she writes', say: 'how she says it' }, or
// { ask: 'question', say: optional, wait: seconds, choices: [..], right: index }.
// Only the recorded voice is ever played. A line with no recording is shown in silence for long enough to read it.
(function (global) {
  var run = 0, onEnd = null;
  var OK = 'Yes. You got it.', NO = 'Not quite. Listen to this.';
  function hide() { var b = document.getElementById('teach-bubble'); if (b) b.remove(); }
  function stop() { run++; try { global.FastSpeak && FastSpeak.stop(); } catch (e) {} hide(); var f = onEnd; onEnd = null; if (f) f(false); }
  // A line may carry a picture (`figure`, drawn by js/figure.js). It stays up until a later line brings a new one or `figure: null`.
  var fig = '';
  function show(line, think, isExample, n, total) {
    var b = document.getElementById('teach-bubble');
    if (!b) {
      b = document.createElement('div'); b.id = 'teach-bubble';
      b.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:9998;display:flex;align-items:flex-end;justify-content:center;gap:.3rem;padding:.6rem;background:linear-gradient(transparent,rgba(16,32,63,.5) 40%);pointer-events:none';
      b.innerHTML = '<img src="img/coach-still.png" alt="Your teacher" style="width:120px;height:120px;flex:0 0 auto">' +
        '<div style="pointer-events:auto;flex:1 1 auto;max-width:520px;background:#fff;border:4px solid #10203F;border-radius:16px;padding:.7rem .9rem;box-shadow:0 8px 30px rgba(0,0,0,.35)"><div class="tb-fig" style="margin:0 0 .4rem;max-width:100%;overflow:hidden"></div><div class="tb-line" style="font-size:1.15rem;line-height:1.45;font-weight:600;color:#10203F"></div><div class="tb-choices" style="display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.5rem"></div><div class="tb-think" style="margin-top:.4rem;font-weight:700;color:#b54708;min-height:1.3em"></div><div style="display:flex;align-items:center;gap:.6rem;margin-top:.3rem"><button type="button" class="tb-stop" style="border:0;background:#10203F;color:#fff;border-radius:999px;padding:.35rem .9rem;font-weight:700;cursor:pointer">⏹ Stop</button><span class="tb-count" style="color:#667;font-size:.85rem"></span></div></div>';
      document.body.appendChild(b);
      b.querySelector('.tb-stop').addEventListener('click', stop);
    }
    var tl = b.querySelector('.tb-line'); tl.textContent = (isExample ? '✏️ ' : '') + line;
    tl.style.fontFamily = isExample ? '"Comic Sans MS","Marker Felt","Bradley Hand",cursive' : ''; tl.style.color = isExample ? '#1d3fbf' : '#10203F';
    tl.style.fontSize = isExample ? '1.45rem' : '1.15rem';
    b.querySelector('.tb-think').textContent = think ? '🤔 Think about it, then tap your answer… ' + think : '';
    b.querySelector('img').src = think ? 'img/coach-still.png' : 'img/coach.png';
    var small = (global.innerWidth || 800) < 520, im = b.querySelector('img'); im.style.width = im.style.height = small ? '64px' : '120px';  // on a phone her face is smaller so the picture has room
    if (n) b.querySelector('.tb-count').textContent = n + ' of ' + total;
    var tf = b.querySelector('.tb-fig'); if (tf.dataset.f !== fig) { tf.dataset.f = fig; tf.innerHTML = fig; var sv = tf.querySelector('svg'); if (sv) { sv.style.maxWidth = '100%'; sv.style.width = '100%'; sv.style.height = 'auto'; sv.style.display = 'block'; } var fw = tf.querySelector('.figwrap'); if (fw) { fw.style.margin = '0'; fw.style.maxWidth = '100%'; } }  // the picture always fits inside her box
  }
  // What she shows and what she says for one line.
  function shown(p) { return typeof p === 'string' ? p : (p.ask || p.example || p.text || ''); }
  function said(p) { return typeof p === 'string' ? p : (p.say || p.ask || p.example || p.text || ''); }
  // Speak, or if there is no recording (or voice is off) hold the words on screen long enough to read them.
  function voice(text, len, next) { var ok = false; try { ok = global.FastSpeak && FastSpeak.say(text, next); } catch (e) {} if (!ok) setTimeout(next, Math.max(2200, 62 * len)); }
  function play(lines, done) {
    stop(); var mine = ++run; onEnd = done || null; fig = '';
    (function step(i) {
      if (mine !== run) return;
      if (i >= lines.length) { hide(); var f = onEnd; onEnd = null; if (f) f(true); return; }
      var p = lines[i], ex = !!(p && p.example), line = shown(p), wait = (p && p.wait) || 0, answered = false;
      if (p && typeof p === 'object' && 'figure' in p) fig = p.figure && global.FastFigure ? FastFigure.html(p.figure) : '';
      show(line, 0, ex, i + 1, lines.length);
      var clear = function () { var c = document.querySelector('#teach-bubble .tb-choices'); if (c) c.innerHTML = ''; };
      var offer = function () {
        var c = document.querySelector('#teach-bubble .tb-choices'); if (!c || !p.choices) return;
        p.choices.forEach(function (lab, ix) {
          var b = document.createElement('button'); b.type = 'button'; b.textContent = lab;
          b.style.cssText = 'border:2px solid #2F6BFF;background:#fff;color:#10203F;border-radius:999px;padding:.45rem 1rem;font-weight:700;font-size:1rem;cursor:pointer';
          b.addEventListener('click', function () {
            if (mine !== run || answered) return; answered = true; clear();
            var s = ix === p.right ? OK : NO; show((ix === p.right ? '✅ ' : '🤔 ') + s, 0, false, i + 1, lines.length);
            voice(s, s.length, function () { if (mine === run) step(i + 1); });
          });
          c.appendChild(b);
        });
      };
      var count = function (s) { if (mine !== run || answered) return; if (s <= 0) { clear(); step(i + 1); return; } show(line, s, ex, i + 1, lines.length); setTimeout(function () { count(s - 1); }, 1000); };
      voice(said(p), line.length, function () { if (mine !== run) return; if (wait) { offer(); count(wait); } else setTimeout(function () { step(i + 1); }, 600); });
    })(0);
  }
  global.FastTalk = { play: play, stop: stop, shown: shown, said: said, OK: OK, NO: NO, playing: function () { return !!document.getElementById('teach-bubble'); } };
})(window);
