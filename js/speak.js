/* The practice voice. Uses the voice built into the device, so it costs nothing.
 * It is on to start; the speaker button turns it off and the choice is remembered. */
(function (global) {
  var KEY = 'fast-voice', synth = global.speechSynthesis || null, last = '', cur = null;
  function on() { try { return localStorage.getItem(KEY) !== 'off'; } catch (e) { return true; } }
  function setOn(v) { try { localStorage.setItem(KEY, v ? 'on' : 'off'); } catch (e) {} if (!v) stop(); }
  var done = null, busy = false;
  function finish() { var f = done; done = null; busy = false; if (f) try { f(); } catch (e) {} }
  function stop() { if (synth) try { synth.cancel(); } catch (e) {} finish(); }
  function speaking() { return busy; }
  // Turn written math into words a voice reads properly.
  function spoken(t) {
    return String(t)
      .replace(/(\d+) (\d+)\/(\d+)/g, '$1 and $2 over $3')
      .replace(/(\d+)\/(\d+)/g, '$1 over $2')
      .replace(/(^|[\s(=])-(\d)/g, '$1negative $2')
      .replace(/\s[-−–]\s/g, ' minus ')
      .replace(/\s[÷\/]\s/g, ' divided by ')
      .replace(/×/g, ' times ').replace(/÷/g, ' divided by ')
      .replace(/\s\+\s/g, ' plus ')
      .replace(/\s=\s/g, ' equals ')
      .replace(/\s—\s/g, ', ')
      .replace(/\s+/g, ' ').trim();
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
  // onDone (optional) runs once when the reading ends, is stopped, or is replaced by another line.
  function say(text, onDone) {
    last = spoken(text);
    if (!on() || !synth || !global.SpeechSynthesisUtterance || !last) return false;
    try {
      synth.cancel(); finish();
      var u = new SpeechSynthesisUtterance(last);
      u.rate = 0.95; u.lang = 'en-US';
      if (voice || pickVoice()) u.voice = voice;
      done = onDone || null; busy = true;
      var mine = function () { if (busy && u === cur) finish(); };
      cur = u; u.onend = mine; u.onerror = mine;
      synth.speak(u); return true;
    } catch (e) { finish(); return false; }
  }
  global.FastSpeak = { on: on, setOn: setOn, say: say, stop: stop, speaking: speaking, voiceName: function () { return voice ? voice.name : ''; }, spoken: spoken, supported: !!synth, last: function () { return last; } };
})(window);
