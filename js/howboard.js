/* The teacher's "Show me how" board for lesson quizzes: her face, a whiteboard, the lines one at a time,
 * then the whole thing together. Used by quiz.html. (practice.html has its own copy with the math steps.) */
(function (global) {
  var run = 0;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function close() { run++; if (global.FastSpeak) FastSpeak.stop(); var o = document.getElementById('how-board'); if (o) o.remove(); }
  // o: { intro, question, lines: [text], whole: [{label, text}], endLine }
  function show(o) {
    close(); var mine = run, S = global.FastSpeak, el = document.createElement('div'); el.id = 'how-board';
    el.innerHTML = '<style>#how-board{position:fixed;left:0;right:0;bottom:0;z-index:9999;display:flex;align-items:flex-end;justify-content:center;gap:.4rem;padding:.6rem;background:linear-gradient(transparent,rgba(16,32,63,.55) 35%)}' +
      '#how-board .guy{width:150px;height:150px;margin-right:-.8rem;flex:0 0 auto;animation:hbUp .55s cubic-bezier(.2,1.4,.4,1) both}' +
      '#how-board .wb{position:relative;flex:1 1 auto;max-width:600px;background:#fff;border:6px solid #10203F;border-radius:14px;box-shadow:0 8px 30px rgba(0,0,0,.35);padding:.8rem .9rem 1rem;animation:hbUp .5s .1s ease-out both;max-height:72vh;overflow:auto;text-align:left}' +
      '#how-board h4{margin:0 2rem .4rem 0;color:#10203F;font-size:1rem}' +
      '#how-board ol{margin:0;padding:0;list-style:none}#how-board li{font-family:"Comic Sans MS","Marker Felt","Bradley Hand",cursive;font-size:1.08rem;line-height:1.45;color:#1d3fbf;padding:.3rem 0;border-bottom:1px dashed #dde;display:none}#how-board li.on{display:block}' +
      '#how-board .ans{display:none;margin-top:.7rem;padding:.6rem .8rem;background:#fffbe8;border:2px solid #f0c94a;border-radius:10px;color:#10203F}#how-board .ans.on{display:block}#how-board .mh{font-weight:800;font-size:.8rem;text-transform:uppercase;letter-spacing:.04em;color:#8a6500;margin-top:.35rem}#how-board .mh:first-child{margin-top:0}#how-board .mt{font-weight:700;margin:.1rem 0}' +
      '#how-board .x{position:absolute;top:.35rem;right:.45rem;border:0;background:#eef1f7;border-radius:50%;width:2rem;height:2rem;font-size:1.1rem;cursor:pointer}' +
      '#how-board .row{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:.7rem}#how-board .row button{border:0;border-radius:999px;padding:.55rem 1rem;font-weight:700;font-size:.95rem;cursor:pointer;background:#2F6BFF;color:#fff}#how-board .row .alt{background:#eef1f7;color:#10203F}' +
      '@keyframes hbUp{from{transform:translateY(110%);opacity:0}to{transform:none;opacity:1}}@media(max-width:560px){#how-board .guy{width:92px;height:92px}}</style>' +
      '<img class="guy" src="img/coach.png" alt="Your teacher"><div class="wb"><button class="x" aria-label="Close">✕</button><h4>👩‍🏫 ' + esc(o.intro) + '</h4>' +
      '<ol>' + o.lines.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ol>' +
      '<div class="ans">' + o.whole.map(function (w) { return '<div class="mh">' + esc(w.label) + '</div><div class="mt">' + esc(w.text) + '</div>'; }).join('') + '</div>' +
      '<div class="row"><button class="nxt">Next step ▶</button><button class="alt again">↺ Show me again</button></div></div>';
    document.body.appendChild(el);
    var li = [].slice.call(el.querySelectorAll('li')), nxt = el.querySelector('.nxt'), img = el.querySelector('.guy'), shown = 0, ended = false;
    function reveal(n) { while (shown < n && shown < li.length) { li[shown].classList.add('on'); li[shown].scrollIntoView({ block: 'nearest' }); shown++; }
      if (shown >= li.length && !ended) { ended = true; var a = el.querySelector('.ans'); a.classList.add('on'); nxt.style.display = 'none'; setTimeout(function () { if (mine === run) a.scrollIntoView({ block: 'nearest' }); }, 300); } }
    el.querySelector('.x').onclick = close; el.querySelector('.again').onclick = function () { show(o); };
    nxt.onclick = function () { if (S) S.stop(); reveal(shown + 1); };
    var face = setInterval(function () { if (mine !== run) return clearInterval(face); img.src = S && S.speaking() ? 'img/coach.png' : 'img/coach-still.png'; }, 250);
    if (!S || !S.supported || !S.on()) return reveal(1);
    nxt.style.display = 'none';
    var tail = function () { if (mine !== run) return; reveal(li.length); if (o.endLine) S.say(o.endLine); };
    var each = function (k) { if (mine !== run) return; if (k >= o.lines.length) return tail(); reveal(k + 1); if (!S.say(o.lines[k], function () { each(k + 1); })) tail(); };
    if (!S.say(o.intro, function () { each(0); })) reveal(li.length);
  }
  global.FastHowBoard = { show: show, close: close };
})(window);
