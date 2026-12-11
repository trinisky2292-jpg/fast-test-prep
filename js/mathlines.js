/* The number sentences inside a question's worked steps, for the teacher's board. Checked by tools/mathlines_check.js. */
// Pulls the number sentences out of the worked steps: only runs made of numbers, letters used as unknowns, and math signs.
function mathLines(steps) {
  const out = [];
  const RUN = /(?:(?:[-−]?\$?\d[\d,]*(?:\.\d+)?%?[xynmkptbcdhwrz]?|(?<![A-Za-z])[xynmkptbcdhwrz])(?![A-Za-z])|[()])(?:\s*(?:[-−+×÷·\/^=<>≤≥()]|(?:[-−]?\$?\d[\d,]*(?:\.\d+)?%?[xynmkptbcdhwrz]?|(?<![A-Za-z])[xynmkptbcdhwrz])(?![A-Za-z])))*/g;
  const all = steps || [];
  all.forEach((s, si) => { for (const part of String(s).split(/, |; |: /)) {
    RUN.lastIndex = 0; let hit;
    while ((hit = RUN.exec(part))) {
      let m = hit[0]; const rest = part.slice(hit.index + m.length), left = /^ with (\d+) left over/.exec(rest);
      if (/(?:^|\s)(?:of|by|times|plus|minus|than|over|divided|into)\s*$/i.test(part.slice(0, hit.index))) continue;   // "1/3 of 3/4 = ...": the line starts mid-thought, so leave it out
      m = m.trim().replace(/[\s(]+$/, '').replace(/^[)\s]+/, '');
      const open = (m.match(/\(/g) || []).length, close = (m.match(/\)/g) || []).length;
      if (open !== close) continue;
      const sides = m.split('=');
      if (sides.length < 2 || sides.some(x => !/[\dxynmkptbcdhwrz]/.test(x))) continue;
      if (!/[-−+×÷·\/^]|[xynmkptbcdhwrz]/.test(sides[0].replace(/^\s*[-−]/, ''))) continue;   // the left side must be a sum, a product or an unknown, so a cut-off line like "4 = 5" never shows
      if (/^[xynmkptbcdhwrz]\s*[=<>≤≥]+\s*[-−]?[\d.,\/ ]+$/.test(m) && si < all.length - 2) continue;   // a bare "x = 2" counts only as the result, near the end
      if (/^\s*\$?\s*$/.test(rest) === false && /^\s*\$/.test(rest)) continue;   // a dollar sign follows: the line was cut
      if (left) m += ' with ' + left[1] + ' left over';
      if (!out.includes(m)) out.push(m);
    }
  } });
  return out;
}
if (typeof module !== 'undefined') module.exports = mathLines;
