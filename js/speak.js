/* The practice voice. Uses the voice built into the device, so it costs nothing.
 * It is on to start; the speaker button turns it off and the choice is remembered. */
(function (global) {
  var KEY = 'fast-voice', synth = global.speechSynthesis || null, last = '', cur = null;
  function on() { try { return localStorage.getItem(KEY) !== 'off'; } catch (e) { return true; } }
  function setOn(v) { try { localStorage.setItem(KEY, v ? 'on' : 'off'); } catch (e) {} if (!v) stop(); }
  var done = null, busy = false;
  function finish() { var f = done; done = null; busy = false; if (f) try { f(); } catch (e) {} }
  function stop() { if (synth) try { synth.cancel(); } catch (e) {} if (player) { var a = player; player = null; try { a.pause(); } catch (e) {} } finish(); }
  function speaking() { return busy; }
  // Turn written math into words a voice reads properly.
  function spoken(t) {
    return String(t)
      .replace(/(\d+) (\d+)\/(\d+)/g, '$1 and $2 over $3')
      .replace(/(\d+)\/(\d+)/g, '$1 over $2')
      .replace(/(^|[\s(=])-(\d)/g, '$1negative $2')
      .replace(/\s?(>=|≥)\s?/g, ' is greater than or equal to ').replace(/\s?(<=|≤)\s?/g, ' is less than or equal to ')
      .replace(/\s>\s/g, ' is greater than ').replace(/\s<\s/g, ' is less than ')
      .replace(/\^2\b/g, ' squared').replace(/\^3\b/g, ' cubed').replace(/\^(\d+)/g, ' to the power of $1')
      .replace(/\s[-−–]\s/g, ' minus ')
      .replace(/\s[÷\/]\s/g, ' divided by ')
      .replace(/×/g, ' times ').replace(/÷/g, ' divided by ')
      .replace(/\s\+\s/g, ' plus ')
      .replace(/\s=\s/g, ' equals ')
      .replace(/\s—\s/g, ', ')
      .replace(/\s+/g, ' ').replace(/ ([,.;:!?])/g, '$1').trim();
  }
  // Pick the most natural English voice the device has. Devices differ a lot, so try the best-known ones first.
  var GOOD = [/natural/i, /\(premium\)/i, /\(enhanced\)/i, /^google us english/i, /^(ava|allison|zoe|evan|nathan|joelle|noelle)\b/i, /^samantha/i, /^microsoft (aria|jenny|zira)/i];
  var voice = null;
  function pickVoice() {
    var all = [];
    try { all = synth.getVoices() || []; } catch (e) {}
    var us = all.filter(function (v) { return /^en[-_]US/i.test(v.lang); });
    var en = us.length ? us : all.filter(function (v) { return /^en/i.test(v.lang); });
    voice = null;
    for (var i = 0; i < GOOD.length && !voice; i++) voice = en.filter(function (v) { return GOOD[i].test(v.name); })[0] || null;
    return voice;
  }
  if (synth) { pickVoice(); try { synth.addEventListener('voiceschanged', pickVoice); } catch (e) { synth.onvoiceschanged = pickVoice; } }
  // Recorded voice. Each recorded line is stored as audio/voice/<key>.mp3, where the key is made from the
  // exact words spoken. A line with no recording (or a changed line) is not spoken (see tts below).
  var clips = null, player = null;
  function h32(bytes, seed) { var h = seed >>> 0; for (var i = 0; i < bytes.length; i++) { h ^= bytes[i]; h = Math.imul(h, 16777619) >>> 0; } return ('0000000' + h.toString(16)).slice(-8); }
  function key(t) { var b; try { b = new TextEncoder().encode(t); } catch (e) { return ''; } return h32(b, 2166136261) + h32(b, 84696351); }
  try { global.fetch('audio/voice/manifest.json').then(function (r) { return r.ok ? r.json() : []; }).then(function (a) { clips = {}; (a || []).forEach(function (k) { clips[k] = 1; }); }).catch(function () {}); } catch (e) {}
  // Owner's rule (2026-12-12): no robot voice anywhere in the app. Only the recorded teacher's voice is ever played.
  // A line with no recording stays silent; its words are always on the screen.
  function tts(onDone) {
    return false;
    if (!synth || !global.SpeechSynthesisUtterance) return false;
    try {
      var u = new SpeechSynthesisUtterance(last);
      u.rate = 0.95; u.lang = 'en-US';
      if (voice || pickVoice()) u.voice = voice;
      done = onDone || null; busy = true;
      var mine = function () { if (busy && u === cur) finish(); };
      cur = u; u.onend = mine; u.onerror = mine;
      synth.speak(u); return true;
    } catch (e) { finish(); return false; }
  }
  // onDone (optional) runs once when the reading ends, is stopped, or is replaced by another line.
  function say(text, onDone) {
    last = spoken(text);
    if (!on() || !last) return false;
    stop();
    var k = clips && global.Audio ? key(last) : '';
    if (k && clips[k]) {
      try {
        var a = new global.Audio('audio/voice/' + k + '.mp3'); player = a; done = onDone || null; busy = true;
        a.onended = function () { if (player === a) { player = null; finish(); } };
        var fallback = function () { if (player !== a) return; player = null; var f = done; done = null; busy = false; if (!tts(f) && f) f(); };
        a.onerror = fallback;
        var pr = a.play(); if (pr && pr.catch) pr.catch(fallback);
        return true;
      } catch (e) { player = null; busy = false; done = null; }
    }
    return tts(onDone);
  }
  global.FastSpeak = { on: on, setOn: setOn, say: say, stop: stop, speaking: speaking, voiceName: function () { return voice ? voice.name : ''; }, spoken: spoken, supported: !!global.Audio, key: key, recorded: function () { return !!player; }, has: function (x) { var s = spoken(x); return !!(clips && s && clips[key(s)]); }, progress: function () { return player && player.duration > 0 ? player.currentTime / player.duration : null; }, last: function () { return last; } };
})(window);
