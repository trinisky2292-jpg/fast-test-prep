/* Draws the picture that goes with a question: number lines, coordinate grids, tables, plots.
 * A question carries a small `figure` object; FastFigure.html(figure) returns the drawing as text
 * to put on the page (no image files, no libraries). A figure it cannot draw returns '' so the
 * question still shows, in words, exactly as before.
 * Rule for whoever writes a figure: draw only what the question gives. Never draw the answer. */
(function (global) {
  var NAVY = '#1f3a5f', INK = '#1c2733', GRID = '#d5dce5', FILL = '#cfe0f5', MUTED = '#5d6b7a';
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function ok(n) { return typeof n === 'number' && isFinite(n); }
  function lab(n) { return String(Math.round(n * 1000) / 1000).replace('-', '−'); }
  function r1(n) { return Math.round(n * 10) / 10; }
  // Writes 1.5 as "1 1/2" for scales the question gives in fractions (halves, thirds, quarters, fifths, eighths).
  function frac(n) {
    var neg = n < 0, v = Math.abs(n), w = Math.floor(v + 1e-9), f = v - w, dens = [2, 3, 4, 5, 8], i, num;
    if (f < 1e-6) return lab(n);
    for (i = 0; i < dens.length; i++) { num = f * dens[i]; if (Math.abs(num - Math.round(num)) < 1e-6) return (neg ? '\u2212' : '') + (w ? w + ' ' : '') + Math.round(num) + '/' + dens[i]; }
    return lab(n);
  }
  function svg(w, h, body, label) {
    return '<svg class="fig" viewBox="0 0 ' + w + ' ' + h + '" width="' + w + '" role="img" aria-label="' + esc(label) + '" xmlns="http://www.w3.org/2000/svg" font-family="inherit">' + body + '</svg>';
  }
  function text(x, y, s, o) {
    o = o || {};
    return '<text x="' + r1(x) + '" y="' + r1(y) + '" text-anchor="' + (o.anchor || 'middle') + '" font-size="' + (o.size || 13) + '" fill="' + (o.fill || INK) + '"' + (o.bold ? ' font-weight="700"' : '') + (o.halo ? ' paint-order="stroke" stroke="#fff" stroke-width="4" stroke-linejoin="round"' : '') + '>' + esc(s) + '</text>';
  }
  function line(x1, y1, x2, y2, color, width, extra) {
    return '<line x1="' + r1(x1) + '" y1="' + r1(y1) + '" x2="' + r1(x2) + '" y2="' + r1(y2) + '" stroke="' + (color || INK) + '" stroke-width="' + (width || 1.5) + '"' + (extra || '') + '/>';
  }
  function arrow(x, y, dir, color, big) { // dir: 'l' 'r' 'u' 'd'
    var L = big ? 13 : 8, S = big ? 8 : 5;
    var d = { l: [[L, -S], [L, S]], r: [[-L, -S], [-L, S]], u: [[-S, L], [S, L]], d: [[-S, -L], [S, -L]] }[dir];
    return '<polygon points="' + r1(x) + ',' + r1(y) + ' ' + r1(x + d[0][0]) + ',' + r1(y + d[0][1]) + ' ' + r1(x + d[1][0]) + ',' + r1(y + d[1][1]) + '" fill="' + (color || INK) + '"/>';
  }
  // How many tick marks a scale has; null when the numbers make no sense.
  function ticks(a) {
    if (!a || !ok(a.min) || !ok(a.max) || !(a.max > a.min)) return null;
    var step = ok(a.step) && a.step > 0 ? a.step : 1, n = Math.round((a.max - a.min) / step);
    if (n < 1 || n > 60 || Math.abs(a.min + n * step - a.max) > 1e-6) return null;
    return { step: step, n: n };
  }
  // A horizontal number scale with arrows at both ends. Returns the drawing and a place-finder.
  function axis(a, x0, x1, y, arrows) {
    var t = ticks(a); if (!t) return null;
    var X = function (v) { return x0 + (v - a.min) / (a.max - a.min) * (x1 - x0); };
    var every = ok(a.labelEvery) && a.labelEvery > 0 ? Math.round(a.labelEvery) : t.step < 1 && Math.abs(1 / t.step - Math.round(1 / t.step)) < 1e-6 && t.n > 12 ? Math.round(1 / t.step) : Math.ceil(t.n / 20);
    var out = line(x0 - (arrows ? 22 : 0), y, x1 + (arrows ? 22 : 0), y, INK, 2);
    if (arrows) out += arrow(x0 - 24, y, 'l') + arrow(x1 + 24, y, 'r');
    for (var i = 0; i <= t.n; i++) {
      var v = a.min + i * t.step, x = X(v), main = i % every === 0;
      out += line(x, y - (main ? 7 : 4), x, y + (main ? 7 : 4), INK, main ? 1.5 : 1);
      if (main) out += text(x, y + 24, a.fractions ? frac(v) : lab(v), a.fractions ? { size: 12 } : null);
    }
    return { svg: out, X: X };
  }

  var draw = {
    // { min, max, step, points:[{at, label, open}], ray:{from, dir:'left'|'right', open} }
    numberline: function (f) {
      var W = 560, a = axis(f, 50, W - 50, 62, true); if (!a) return '';
      var out = a.svg, bad = false;
      if (f.ray) {
        var r = f.ray; if (!ok(r.from) || r.from < f.min || r.from > f.max || (r.dir !== 'left' && r.dir !== 'right')) return '';
        var end = r.dir === 'right' ? W - 28 : 28;
        out += line(a.X(r.from), 62, end, 62, NAVY, 6) + arrow(r.dir === 'right' ? W - 16 : 16, 62, r.dir === 'right' ? 'r' : 'l', NAVY, true);
        out += '<circle cx="' + r1(a.X(r.from)) + '" cy="62" r="8" fill="' + (r.open ? '#fff' : NAVY) + '" stroke="' + NAVY + '" stroke-width="3"/>';
      }
      (f.points || []).forEach(function (p) {
        if (!ok(p.at) || p.at < f.min || p.at > f.max) { bad = true; return; }
        out += '<circle cx="' + r1(a.X(p.at)) + '" cy="62" r="6.5" fill="' + (p.open ? '#fff' : NAVY) + '" stroke="' + NAVY + '" stroke-width="2.5"/>';
        if (p.label) out += text(a.X(p.at), 40, p.label, { bold: true, size: 15, fill: NAVY });
      });
      // A teaching mark: a bracket over part of the line with words on it, such as "8 steps". Used by the teacher's talk, never on a question.
      if (f.span && ok(f.span.from) && ok(f.span.to) && f.span.from >= f.min && f.span.to <= f.max) {
        var sx = a.X(f.span.from), ex = a.X(f.span.to);
        out += line(sx, 20, ex, 20, '#c2410c', 3) + line(sx, 14, sx, 30, '#c2410c', 3) + line(ex, 14, ex, 30, '#c2410c', 3);
        if (f.span.label) out += text((sx + ex) / 2, 12, f.span.label, { bold: true, size: 14, fill: '#c2410c' });
      }
      return bad ? '' : svg(W, 100, out, 'Number line');
    },

    // { xmin, xmax, ymin, ymax, points:[{x, y, label}], polygon:[[x,y],...], segments:[[[x,y],[x,y]],...] }
    coordplane: function (f) {
      if (![f.xmin, f.xmax, f.ymin, f.ymax].every(ok) || !(f.xmax > f.xmin) || !(f.ymax > f.ymin)) return '';
      if (f.xmin > 0 || f.xmax < 0 || f.ymin > 0 || f.ymax < 0) return '';
      var sx = f.xmax - f.xmin, sy = f.ymax - f.ymin; if (sx > 40 || sy > 40 || sx % 1 || sy % 1) return '';
      var u = Math.max(12, Math.min(30, Math.floor(440 / Math.max(sx, sy)))), m = 26, W = sx * u + 2 * m, H = sy * u + 2 * m;
      var X = function (x) { return m + (x - f.xmin) * u; }, Y = function (y) { return m + (f.ymax - y) * u; };
      var inside = function (p) { return ok(p[0]) && ok(p[1]) && p[0] >= f.xmin && p[0] <= f.xmax && p[1] >= f.ymin && p[1] <= f.ymax; };
      var out = '', every = u >= 24 ? 1 : u >= 16 ? 2 : 5, i;
      for (i = f.xmin; i <= f.xmax; i++) out += line(X(i), Y(f.ymin), X(i), Y(f.ymax), GRID, 1);
      for (i = f.ymin; i <= f.ymax; i++) out += line(X(f.xmin), Y(i), X(f.xmax), Y(i), GRID, 1);
      out += line(X(f.xmin) - 10, Y(0), X(f.xmax) + 10, Y(0), INK, 2) + line(X(0), Y(f.ymin) + 10, X(0), Y(f.ymax) - 10, INK, 2);
      out += arrow(X(f.xmax) + 14, Y(0), 'r') + arrow(X(f.xmin) - 14, Y(0), 'l') + arrow(X(0), Y(f.ymax) - 14, 'u') + arrow(X(0), Y(f.ymin) + 14, 'd');
      out += text(X(f.xmax) + 8, Y(0) - 8, 'x', { bold: true }) + text(X(0) + 12, Y(f.ymax) - 8, 'y', { bold: true });
      for (i = f.xmin; i <= f.xmax; i++) if (i !== 0 && i % every === 0) out += text(X(i), Y(0) + 15, lab(i), { size: 11, fill: MUTED });
      for (i = f.ymin; i <= f.ymax; i++) if (i !== 0 && i % every === 0) out += text(X(0) - 6, Y(i) + 4, lab(i), { size: 11, fill: MUTED, anchor: 'end' });
      var bad = false;
      if (f.polygon) {
        if (!Array.isArray(f.polygon) || f.polygon.length < 3 || !f.polygon.every(inside)) return '';
        out += '<polygon points="' + f.polygon.map(function (p) { return r1(X(p[0])) + ',' + r1(Y(p[1])); }).join(' ') + '" fill="' + FILL + '" fill-opacity=".55" stroke="' + NAVY + '" stroke-width="2.5"/>';
        f.polygon.forEach(function (p) { out += '<circle cx="' + r1(X(p[0])) + '" cy="' + r1(Y(p[1])) + '" r="4" fill="' + NAVY + '"/>'; });
      }
      (f.segments || []).forEach(function (s) {
        if (!Array.isArray(s) || s.length !== 2 || !s.every(inside)) { bad = true; return; }
        out += line(X(s[0][0]), Y(s[0][1]), X(s[1][0]), Y(s[1][1]), NAVY, 2.5);
      });
      (f.points || []).forEach(function (p) {
        if (!inside([p.x, p.y])) { bad = true; return; }
        out += '<circle cx="' + r1(X(p.x)) + '" cy="' + r1(Y(p.y)) + '" r="5.5" fill="' + NAVY + '"/>';
        if (p.label) { var right = X(p.x) + 12 + String(p.label).length * 7.6 < W; out += text(X(p.x) + (right ? 9 : -9), Y(p.y) - 9, p.label, { bold: true, size: 13, fill: NAVY, anchor: right ? 'start' : 'end', halo: true }); }
      });
      return bad ? '' : svg(W, H, out, 'Coordinate grid');
    },

    // { columns:[...], rows:[[...],...], title }
    table: function (f) {
      if (!Array.isArray(f.rows) || !f.rows.length) return '';
      var n = (f.columns || f.rows[0]).length; if (!n || !f.rows.every(function (r) { return Array.isArray(r) && r.length === n; })) return '';
      return '<div class="figwrap"><table class="figtable">' + (f.title ? '<caption>' + esc(f.title) + '</caption>' : '') +
        (f.columns ? '<thead><tr>' + f.columns.map(function (c) { return '<th>' + esc(c) + '</th>'; }).join('') + '</tr></thead>' : '') +
        '<tbody>' + f.rows.map(function (r) { return '<tr>' + r.map(function (c, i) { return (f.rowHeads && i === 0 ? '<th>' : '<td>') + esc(c) + (f.rowHeads && i === 0 ? '</th>' : '</td>'); }).join('') + '</tr>'; }).join('') + '</tbody></table></div>';
    },

    // { shaded, total: 100 or 200 }
    grid100: function (f) {
      var total = f.total || 100; if (!ok(f.shaded) || f.shaded < 0 || f.shaded > total || f.shaded % 1 || (total !== 100 && total !== 200)) return '';
      var c = 20, grids = total / 100, W = grids * 10 * c + (grids - 1) * 24 + 4, out = '';
      for (var g = 0; g < grids; g++) for (var k = 0; k < 100; k++) {
        var col = Math.floor(k / 10), row = k % 10, on = g * 100 + k < f.shaded;
        out += '<rect x="' + (2 + g * (10 * c + 24) + col * c) + '" y="' + (2 + row * c) + '" width="' + c + '" height="' + c + '" fill="' + (on ? '#7fa8d9' : '#fff') + '" stroke="' + INK + '" stroke-width="1"/>';
      }
      return svg(W, 10 * c + 4, out, 'Grid of ' + total + ' squares with some shaded');
    },

    // { parts:[{label, units}], total }   every box is the same size
    tape: function (f) {
      if (!Array.isArray(f.parts) || !f.parts.length || !f.parts.every(function (p) { return ok(p.units) && p.units >= 1 && p.units <= 12 && p.units % 1 === 0; })) return '';
      var most = Math.max.apply(null, f.parts.map(function (p) { return p.units; })), b = Math.min(46, Math.floor(360 / most)), x0 = 120, out = '';
      f.parts.forEach(function (p, i) {
        var y = 10 + i * 46;
        out += text(x0 - 10, y + 23, p.label || '', { anchor: 'end', bold: true });
        for (var k = 0; k < p.units; k++) out += '<rect x="' + (x0 + k * b) + '" y="' + y + '" width="' + b + '" height="32" fill="' + (i % 2 ? '#f6dfa8' : FILL) + '" stroke="' + INK + '" stroke-width="1.5"/>';
      });
      var H = 10 + f.parts.length * 46;
      if (f.total != null) out += text(x0, H + 14, 'Total: ' + f.total, { anchor: 'start', bold: true, fill: NAVY });
      return svg(x0 + most * b + 12, H + (f.total != null ? 24 : 0), out, 'Tape diagram');
    },

    // { axis:{min, max, step}, counts:{ "5": 2, ... }, title }
    dotplot: function (f) {
      var c = f.counts || {}, keys = Object.keys(c); if (!keys.length) return '';
      var top = Math.max.apply(null, keys.map(function (k) { return c[k]; })); if (!ok(top) || top < 1 || top > 15) return '';
      var W = 560, base = 28 + top * 20, a = axis(f.axis, 50, W - 50, base, true); if (!a) return '';
      var out = a.svg, bad = false;
      keys.forEach(function (k) {
        var v = Number(k), n = c[k]; if (!ok(v) || v < f.axis.min || v > f.axis.max || !ok(n) || n < 0 || n % 1) { bad = true; return; }
        for (var i = 0; i < n; i++) out += text(a.X(v), base - 10 - i * 20, '×', { size: 22, bold: true, fill: NAVY });
      });
      if (f.title) out += text(W / 2, base + 46, f.title, { bold: true });
      return bad ? '' : svg(W, base + (f.title ? 56 : 34), out, 'Line plot');
    },

    // { bins:[{label, count}], xlabel, ylabel }
    histogram: function (f) {
      if (!Array.isArray(f.bins) || f.bins.length < 2 || f.bins.length > 12 || !f.bins.every(function (b) { return ok(b.count) && b.count >= 0; })) return '';
      var top = Math.max.apply(null, f.bins.map(function (b) { return b.count; })); if (top < 1) return '';
      var step = top <= 10 ? 1 : top <= 20 ? 2 : top <= 50 ? 5 : top <= 100 ? 10 : Math.ceil(top / 10), max = Math.ceil(top / step) * step;
      var x0 = 60, bw = Math.min(70, Math.floor(420 / f.bins.length)), H = 220, y0 = 16, W = x0 + bw * f.bins.length + 16;
      var Y = function (v) { return y0 + H - v / max * H; }, out = '';
      for (var v = 0; v <= max; v += step) out += line(x0, Y(v), W - 10, Y(v), GRID, 1) + text(x0 - 8, Y(v) + 4, lab(v), { anchor: 'end', size: 12 });
      f.bins.forEach(function (b, i) {
        out += '<rect x="' + (x0 + i * bw) + '" y="' + r1(Y(b.count)) + '" width="' + bw + '" height="' + r1(y0 + H - Y(b.count)) + '" fill="#7fa8d9" stroke="' + INK + '" stroke-width="1.5"/>';
        out += text(x0 + i * bw + bw / 2, y0 + H + 18, b.label, { size: 12 });
      });
      out += line(x0, y0, x0, y0 + H, INK, 2) + line(x0, y0 + H, W - 10, y0 + H, INK, 2);
      if (f.xlabel) out += text((x0 + W) / 2, y0 + H + 40, f.xlabel, { bold: true });
      if (f.ylabel) out += '<text transform="translate(16,' + (y0 + H / 2) + ') rotate(-90)" text-anchor="middle" font-size="13" font-weight="700" fill="' + INK + '">' + esc(f.ylabel) + '</text>';
      return svg(W, y0 + H + (f.xlabel ? 50 : 28), out, 'Histogram');
    },

    // { axis:{min, max, step}, min, q1, median, q3, max }
    boxplot: function (f) {
      var v = [f.min, f.q1, f.median, f.q3, f.max]; if (!v.every(ok)) return '';
      for (var i = 1; i < 5; i++) if (v[i] < v[i - 1]) return '';
      if (!f.axis || f.min < f.axis.min || f.max > f.axis.max) return '';
      var W = 560, a = axis(f.axis, 50, W - 50, 96, true); if (!a) return '';
      var y = 44, h = 34, out = a.svg;
      out += line(a.X(f.min), y, a.X(f.q1), y, NAVY, 2.5) + line(a.X(f.q3), y, a.X(f.max), y, NAVY, 2.5);
      out += line(a.X(f.min), y - 10, a.X(f.min), y + 10, NAVY, 2.5) + line(a.X(f.max), y - 10, a.X(f.max), y + 10, NAVY, 2.5);
      out += '<rect x="' + r1(a.X(f.q1)) + '" y="' + (y - h / 2) + '" width="' + r1(a.X(f.q3) - a.X(f.q1)) + '" height="' + h + '" fill="' + FILL + '" stroke="' + NAVY + '" stroke-width="2.5"/>';
      out += line(a.X(f.median), y - h / 2, a.X(f.median), y + h / 2, NAVY, 3);
      return svg(W, 132, out, 'Box plot');
    }
  };

  function html(f) {
    try {
      if (!f || typeof f !== 'object' || !draw[f.type]) return '';
      var s = draw[f.type](f);
      return s ? (s.charAt(1) === 'd' ? s : '<div class="figwrap">' + s + '</div>') : '';
    } catch (e) { return ''; }
  }
  global.FastFigure = { html: html, kinds: Object.keys(draw) };
})(typeof window !== 'undefined' ? window : globalThis);
