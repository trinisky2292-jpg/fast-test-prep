/* The practice voice. Uses the voice built into the device, so it costs nothing.
 * It is on to start; the speaker button turns it off and the choice is remembered. */
(function (global) {
  var KEY = 'fast-voice', synth = global.speechSynthesis || null, last = '';
  function on() { try { return localStorage.getItem(KEY) !== 'off'; } catch (e) { return true; } }
  function setOn(v) { try { localStorage.setItem(KEY, v ? 'on' : 'off'); } catch (e) {} if (!v) stop(); }
  function stop() { if (synth) try { synth.cancel(); } catch (e) {} }
  // Turn written math into words a voice reads properly.
  function spoken(t) {
    return String(t)
      .replace(/(\d+) (\d+)\/(\d+)/g, '$1 and $2 over $3')
      .replace(/(\d+)\/(\d+)/g, '$1 over $2')
      .replace(/(^|[\s(=])-(\d)/g, '$1negative $2')
      .replace(/\s[-−–]\s/g, ' minus ')
      .replace(/\s[x×]\s/g, ' times ')
      .replace(/\s[÷\/]\s/g, ' divided by ')
      .replace(/\s\+\s/g, ' plus ')
      .replace(/\s=\s/g, ' equals ')
      .replace(/\s—\s/g, ', ')
      .replace(/\s+/g, ' ').trim();
  }
  function say(text) {
    last = spoken(text);
    if (!on() || !synth || !global.SpeechSynthesisUtterance || !last) return false;
    try {
      synth.cancel();
      var u = new SpeechSynthesisUtterance(last);
      u.rate = 0.95; u.lang = 'en-US';
      synth.speak(u); return true;
    } catch (e) { return false; }
  }
  global.FastSpeak = { on: on, setOn: setOn, say: say, stop: stop, spoken: spoken, supported: !!synth, last: function () { return last; } };
})(window);
