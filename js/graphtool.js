/* Answering ON a graph, the way the state test asks: plot a point, draw a line, place a point on a
 * number line, graph an inequality, or type x and y. The QUESTION decides the way (question.interact);
 * the screen shows only that way, with one line that says exactly what to do.
 *   interact: { kind:'plot',  base:{xmin,xmax,ymin,ymax, points?, polygon?, segments?}, answer:[[x,y],...] }
 *             { kind:'line',  base:{...}, answer:[[x,y],[x,y]], segment?:true }   // any two points on the line count, unless segment
 *             { kind:'nl',    base:{min,max,step, points?}, answer:[v,...] }
 *             { kind:'ineq',  base:{min,max,step}, answer:{from, dir:'left'|'right', open:true|false} }
 *             { kind:'xy',    answer:[x,y] }                                       // the picture is question.figure
 * A tap snaps to the nearest grid crossing (or tick), so nobody types coordinates to draw.
 * The grid itself is drawn by js/figure.js; the numbers below MUST match its coordplane and numberline. */
(function (global) {
  var BLUE = '#0b6bcb', GREEN = '#1f8a4c', RED = '#c0392b';
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function r1(n) { return Math.round(n * 10) / 10; }
  function lab(n) { return String(Math.round(n * 1000) / 1000).replace('-', '−'); }
  function same(a, b) { return Math.abs(a - b) < 1e-6; }
  function pt(p) { return '(' + lab(p[0]) + ', ' + lab(p[1]) + ')'; }
  function num(s) { var t = String(s == null ? '' : s).replace(/−/g, '-').trim(); if (!/^-?(\d+\.?\d*|\.\d+)$/.test(t)) return null; return parseFloat(t); }

  function okNum(n) { return typeof n === 'number' && isFinite(n); }
  function ok(q) {
    var it = q && q.interact; if (!it || !global.FastFigure) return false;
    var b = it.base || {};
    if (it.kind === 'xy') return Array.isArray(it.answer) && it.answer.length === 2 && it.answer.every(okNum);
    if (it.kind === 'nl' || it.kind === 'ineq') {
      if (![b.min, b.max].every(okNum) || !(b.max > b.min) || baseSvg(q) === '') return false;
      var G1 = geom(it), lands = function (v) { var p = okNum(v) ? G1.snap(G1.X(v)) : null; return !!p && same(p[0], v); };
      if (it.kind === 'nl') return Array.isArray(it.answer) && it.answer.length > 0 && it.answer.every(lands) && it.answer.every(function (v, i) { return it.answer.indexOf(v) === i; });
      return !!it.answer && lands(it.answer.from) && (it.answer.dir === 'left' || it.answer.dir === 'right') && typeof it.answer.open === 'boolean';
    }
    if (it.kind !== 'plot' && it.kind !== 'line') return false;
    if (![b.xmin, b.xmax, b.ymin, b.ymax].every(okNum)) return false;
    if (!Array.isArray(it.answer) || !it.answer.length || !it.answer.every(function (p) { return Array.isArray(p) && p.length === 2 && p.every(okNum); })) return false;
    if (it.kind === 'line' && (it.answer.length !== 2 || (same(it.answer[0][0], it.answer[1][0]) && same(it.answer[0][1], it.answer[1][1])))) return false;
    var inGrid = function (p) { return p.every(function (v) { return Math.round(v) === v; }) && p[0] >= b.xmin && p[0] <= b.xmax && p[1] >= b.ymin && p[1] <= b.ymax; };
    if (!it.answer.every(inGrid) || it.answer.some(function (p, i) { return it.answer.some(function (r, j) { return j < i && same(p[0], r[0]) && same(p[1], r[1]); }); })) return false;
    return baseSvg(q) !== '';
  }
  function blank() { return { pts: [], open: null, dir: null, x: '', y: '', focus: 'x' }; }
  function max(it) { return it.kind === 'line' ? 2 : it.kind === 'ineq' ? 1 : it.answer.length; }

  // Same numbers as js/figure.js (a test in tools/graph_tool_test.js holds the two together).
  function geom(it) {
    var b = it.base;
    if (it.kind === 'nl' || it.kind === 'ineq') {
      var x0 = 50, x1 = 510, step = okNum(b.step) && b.step > 0 ? b.step : 1;
      return { W: 560, H: 100, X: function (v) { return x0 + (v - b.min) / (b.max - b.min) * (x1 - x0); }, Y: function () { return 62; },
        snap: function (px) { var v = b.min + Math.round(((px - x0) / (x1 - x0) * (b.max - b.min)) / step) * step; v = Math.round(v * 1e6) / 1e6; return v < b.min - 1e-9 || v > b.max + 1e-9 ? null : [v]; } };
    }
    var sx = b.xmax - b.xmin, sy = b.ymax - b.ymin, u = Math.max(12, Math.min(30, Math.floor(440 / Math.max(sx, sy)))), m = 26;
    return { W: sx * u + 2 * m, H: sy * u + 2 * m, X: function (x) { return m + (x - b.xmin) * u; }, Y: function (y) { return m + (b.ymax - y) * u; },
      snap: function (px, py) { var x = Math.round((px - m) / u + b.xmin), y = Math.round(b.ymax - (py - m) / u); return x < b.xmin || x > b.xmax || y < b.ymin || y > b.ymax ? null : [x, y]; } };
  }
  function baseSvg(q) {
    var it = q.interact, line = it.kind === 'nl' || it.kind === 'ineq';
    return global.FastFigure.html(Object.assign({}, it.base, { type: line ? 'numberline' : 'coordplane' }));
  }

  // A tap at a snapped place: add the point, or remove it when it is tapped again.
  function tap(q, s, p) {
    var it = q.interact, g = s.g, i, n = max(it);
    if (!p) return;
    for (i = 0; i < g.pts.length; i++) if (same(g.pts[i][0], p[0]) && (p.length < 2 || same(g.pts[i][1], p[1]))) { g.pts.splice(i, 1); g.full = false; return; }
    if (g.pts.length < n) g.pts.push(p); else if (n === 1) g.pts = [p]; else g.full = true;
    if (g.pts.length < n) g.full = false;
  }
  function press(q, s, what) {   // the circle and arrow buttons of an inequality, and the x / y boxes
    var g = s.g;
    if (what === 'open') g.open = true; else if (what === 'closed') g.open = false;
    else if (what === 'left' || what === 'right') g.dir = what;
    else if (what === 'x' || what === 'y') g.focus = what;
    else if (what === 'm-start') { if (!g.pts.length) { var b0 = q.interact.base, mid = function (lo, hi) { return lo <= 0 && hi >= 0 ? 0 : lo; }; g.pts.push(q.interact.kind === 'nl' || q.interact.kind === 'ineq' ? [mid(b0.min, b0.max)] : [mid(b0.xmin, b0.xmax), mid(b0.ymin, b0.ymax)]); } }
    else if (what.indexOf('m-') === 0 && g.pts.length) {   // small arrows: move the last point one step, for small screens
      var it = q.interact, b = it.base, last = g.pts[g.pts.length - 1], p = last.slice(), line1 = it.kind === 'nl' || it.kind === 'ineq', st = line1 ? (okNum(b.step) && b.step > 0 ? b.step : 1) : 1;
      if (what === 'm-l') p[0] -= st; if (what === 'm-r') p[0] += st; if (!line1 && what === 'm-u') p[1] += 1; if (!line1 && what === 'm-d') p[1] -= 1;
      p[0] = Math.round(p[0] * 1e6) / 1e6;
      var inside = line1 ? p[0] >= b.min - 1e-9 && p[0] <= b.max + 1e-9 : p[0] >= b.xmin && p[0] <= b.xmax && p[1] >= b.ymin && p[1] <= b.ymax;
      var taken = g.pts.some(function (z) { return z !== last && same(z[0], p[0]) && (line1 || same(z[1], p[1])); });
      if (inside && !taken) g.pts[g.pts.length - 1] = p;
    }
    else if (what === 'undo') { g.pts.pop(); g.full = false; }
    else if (what === 'clear') { g.pts = []; g.open = null; g.dir = null; g.full = false; }
  }
  function key(q, s, k) {        // number pad, for x and y
    var g = s.g, f = g.focus, v = g[f];
    if (k === 'del') v = v.slice(0, -1);
    else if (k === '−') v = v.charAt(0) === '-' ? v.slice(1) : '-' + v;
    else if (!(k === '.' && v.indexOf('.') >= 0) && v.length < 8) v += k;
    g[f] = v;
  }

  function answered(q, s) {
    var it = q.interact, g = s.g;
    if (it.kind === 'xy') return num(g.x) !== null && num(g.y) !== null;
    if (it.kind === 'ineq') return g.pts.length === 1 && g.open !== null && g.dir !== null;
    return g.pts.length === max(it);
  }
  function setEq(a, b) {
    return a.length === b.length && a.every(function (p) { return b.some(function (r) { return same(p[0], r[0]) && (p.length < 2 || same(p[1], r[1])); }); });
  }
  function correct(q, s) {
    var it = q.interact, g = s.g, a = it.answer;
    if (!answered(q, s)) return false;
    if (it.kind === 'xy') return num(g.x) !== null && num(g.y) !== null && same(num(g.x), a[0]) && same(num(g.y), a[1]);
    if (it.kind === 'ineq') return same(g.pts[0][0], a.from) && g.dir === a.dir && g.open === a.open;
    if (it.kind === 'nl') return setEq(g.pts, a.map(function (v) { return [v]; }));
    if (it.kind === 'plot' || it.segment) return setEq(g.pts, a);
    var p = g.pts[0], r = g.pts[1], on = function (z) { return same((a[1][0] - a[0][0]) * (z[1] - a[0][1]) - (a[1][1] - a[0][1]) * (z[0] - a[0][0]), 0); };
    return !(same(p[0], r[0]) && same(p[1], r[1])) && on(p) && on(r);
  }

  // Plain words: what the right answer is, and what the child gave.
  function ineqWords(from, dir, open) { return (open ? 'An open circle' : 'A closed circle') + ' at ' + lab(from) + ', with the arrow to the ' + dir; }
  function answerText(q) {
    var it = q.interact, a = it.answer;
    if (it.label) return it.label;
    if (it.kind === 'xy') return pt(a);
    if (it.kind === 'ineq') return ineqWords(a.from, a.dir, a.open);
    if (it.kind === 'nl') return (a.length > 1 ? 'Points at ' : 'A point at ') + a.map(lab).join(' and ');
    if (it.kind === 'line') return (it.segment ? 'A line from ' : 'A line through ') + pt(a[0]) + (it.segment ? ' to ' : ' and ') + pt(a[1]);
    return (a.length > 1 ? 'Points at ' : 'A point at ') + a.map(pt).join(' and ');
  }
  function given(q, s) {
    var it = q.interact, g = s.g;
    if (!answered(q, s)) return 'No answer';
    if (it.kind === 'xy') return '(' + g.x.replace('-', '−') + ', ' + g.y.replace('-', '−') + ')';
    if (it.kind === 'ineq') return ineqWords(g.pts[0][0], g.dir, g.open);
    if (it.kind === 'nl') return g.pts.map(function (p) { return lab(p[0]); }).join(' and ');
    return (it.kind === 'line' ? 'A line through ' : '') + g.pts.map(pt).join(' and ');
  }
  function instruction(q) {
    var it = q.interact, n = max(it);
    if (it.say) return it.say;
    if (it.kind === 'xy') return 'Tap a box, then type the number. x goes first, then y.';
    if (it.kind === 'ineq') return 'Tap the number line to place the circle. Then choose the kind of circle and the arrow.';
    if (it.kind === 'nl') return n > 1 ? 'Tap the number line to place ' + n + ' points. Tap a point again to remove it.' : 'Tap the number line to place your point. Tap it again to remove it.';
    if (it.kind === 'line') return it.segment ? 'Tap the two end points on the graph. Your line segment is drawn between them. Tap a point again to remove it.' : 'Tap two places on the graph. Your line is drawn through them. Tap a point again to remove it.';
    return n > 1 ? 'Tap the graph to place ' + n + ' points. Tap a point again to remove it.' : 'Tap the graph to place your point. Tap it again to remove it.';
  }

  // The whole line across the grid through two points.
  function across(b, p, r) {
    var dx = r[0] - p[0], dy = r[1] - p[1], t0 = -1e9, t1 = 1e9;
    [[dx, p[0], b.xmin, b.xmax], [dy, p[1], b.ymin, b.ymax]].forEach(function (z) {
      if (same(z[0], 0)) return;
      var a = (z[2] - z[1]) / z[0], c = (z[3] - z[1]) / z[0]; t0 = Math.max(t0, Math.min(a, c)); t1 = Math.min(t1, Math.max(a, c));
    });
    return [[p[0] + t0 * dx, p[1] + t0 * dy], [p[0] + t1 * dx, p[1] + t1 * dy]];
  }
  function marks(it, G, pts, open, dir, color, dashed) {
    var out = '', dash = dashed ? ' stroke-dasharray="7 5"' : '';
    if (it.kind === 'line' && pts.length === 2 && !(same(pts[0][0], pts[1][0]) && same(pts[0][1], pts[1][1]))) {
      var e = it.segment ? pts : across(it.base, pts[0], pts[1]);
      out += '<line x1="' + r1(G.X(e[0][0])) + '" y1="' + r1(G.Y(e[0][1])) + '" x2="' + r1(G.X(e[1][0])) + '" y2="' + r1(G.Y(e[1][1])) + '" stroke="' + color + '" stroke-width="3"' + dash + '/>';
    }
    if (it.kind === 'ineq' && pts.length && dir) {
      var x = G.X(pts[0][0]), end = dir === 'right' ? G.W - 28 : 28, tip = dir === 'right' ? G.W - 16 : 16, k = dir === 'right' ? -1 : 1;
      out += '<line x1="' + r1(x) + '" y1="62" x2="' + end + '" y2="62" stroke="' + color + '" stroke-width="6"' + dash + '/>' +
        '<polygon points="' + tip + ',62 ' + (tip + k * 13) + ',54 ' + (tip + k * 13) + ',70" fill="' + color + '"/>';
    }
    pts.forEach(function (p) {
      var hollow = it.kind === 'ineq' && open === true;
      out += '<circle cx="' + r1(G.X(p[0])) + '" cy="' + r1(G.Y(p[1])) + '" r="' + (it.kind === 'ineq' ? 8 : 7) + '" fill="' + (hollow ? '#fff' : color) + '" stroke="' + color + '" stroke-width="3"/>';
    });
    return out;
  }
  function btn(act, label, on, locked) { return '<button type="button" class="gtbtn' + (on ? ' on' : '') + '" data-gtb="' + act + '"' + (locked ? ' disabled' : '') + '>' + label + '</button>'; }

  // The answer area for one question. locked = the answer has been checked; then the right answer is shown too.
  function html(q, s, locked) {
    var it = q.interact, g = s.g, col = locked ? (s.correct ? GREEN : RED) : BLUE;
    var head = '<div class="gt-say">' + esc(instruction(q)) + '</div>';
    if (it.kind === 'xy') {
      var box = function (k) { return '<button type="button" class="gt-xy' + (!locked && g.focus === k ? ' on' : '') + (locked ? (s.correct ? ' right' : ' wrong') : '') + '" data-gtb="' + k + '"' + (locked ? ' disabled' : '') + '><small>' + k + '</small><b>' + (esc(g[k].replace('-', '−')) || '&nbsp;') + '</b></button>'; };
      return '<div class="gt">' + (locked ? '' : head) + '<div class="gt-xyrow"><span>(</span>' + box('x') + '<span>,</span>' + box('y') + '<span>)</span></div>' +
        (locked ? '' : '<div class="keys" id="keys">' + ['1', '2', '3', '4', '5', '6', '7', '8', '9', '.', '0', '−'].map(function (k) { return '<button data-k="' + k + '">' + k + '</button>'; }).join('') + '<button data-k="del" style="grid-column:span 3">⌫ Delete</button></div>') + '</div>';
    }
    var G = geom(it), over = '';
    if (locked && !s.correct) {
      var a = it.answer;
      over += it.kind === 'ineq' ? marks(it, G, [[a.from]], a.open, a.dir, GREEN, true) : marks(it, G, it.kind === 'nl' ? a.map(function (v) { return [v]; }) : a, null, null, GREEN, true);
    }
    over += marks(it, G, g.pts, g.open, g.dir, col, false);
    if (!locked) over += '<circle class="gt-ghost" r="7" fill="' + BLUE + '" fill-opacity=".3" visibility="hidden"/>';
    var svg = baseSvg(q).replace('<svg class="fig"', '<svg class="fig gt-svg"' + (locked ? '' : ' data-gt="1"')).replace('</svg>', over + '</svg>');
    var tools = '';
    if (it.kind === 'ineq') tools = '<div class="gt-tools">' + btn('closed', '● Closed circle', g.open === false, locked) + btn('open', '○ Open circle', g.open === true, locked) + btn('left', '← Arrow left', g.dir === 'left', locked) + btn('right', 'Arrow right →', g.dir === 'right', locked) + '</div>';
    if (!locked && !g.pts.length) tools += '<div class="gt-tools">' + btn('m-start', '\u25cf Put a point in the middle', false) + '</div>';
    if (!locked && g.pts.length) tools += '<div class="gt-tools gt-move"><span>Move it:</span>' + btn('m-l', '\u25c0', false) + btn('m-r', '\u25b6', false) + (it.kind === 'plot' || it.kind === 'line' ? btn('m-u', '\u25b2', false) + btn('m-d', '\u25bc', false) : '') + '</div>';
    if (!locked) tools += '<div class="gt-tools">' + btn('undo', '↩ Undo', false, !g.pts.length) + btn('clear', 'Clear', false, !g.pts.length && g.open === null && g.dir === null) + '</div>';
    var note = !locked && g.full ? '<div class="gt-note">You have placed ' + max(it) + '. Tap a point to remove it first.</div>' : '';
    var key = locked && !s.correct ? '<div class="gt-key"><span style="color:' + RED + '">● Your answer</span> <span style="color:' + GREEN + '">┄ The right answer</span></div>' : '';
    return '<div class="gt">' + (locked ? '' : head) + '<div class="figwrap">' + svg + '</div>' + note + tools + key + '</div>';
  }

  // Where a tap or the pointer is, snapped. svg is the drawing; x and y are screen positions.
  function where(q, svg, cx, cy) {
    var G = geom(q.interact), r = svg.getBoundingClientRect(); if (!r.width) return null;
    return G.snap((cx - r.left) / r.width * G.W, (cy - r.top) / r.height * G.H);
  }
  function ghost(q, svg, p) {
    var c = svg.querySelector('.gt-ghost'); if (!c) return;
    if (!p) return c.setAttribute('visibility', 'hidden');
    var G = geom(q.interact); c.setAttribute('cx', r1(G.X(p[0]))); c.setAttribute('cy', r1(G.Y(p[1]))); c.setAttribute('visibility', 'visible');
  }

  var CSS = '.gt-say{background:#eef5ff;border:1.5px solid #bcd6f5;border-radius:10px;padding:10px 12px;margin:10px 0;font-weight:600;color:#12406e}' +
    '.gt-svg[data-gt]{cursor:pointer;touch-action:manipulation}.gt-tools{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}' +
    '.gtbtn{border:2px solid #9fb3c8;background:#fff;border-radius:10px;padding:10px 12px;font:inherit;font-weight:600;min-height:44px}.gtbtn.on{border-color:#0b6bcb;background:#e3f0ff;color:#0b4f96}.gtbtn:disabled{opacity:.5}' +
    '.gt-move{align-items:center}.gt-move span{font-weight:600;color:#456}.gt-move .gtbtn{min-width:48px}' +
    '.gt-note{color:#8a5a00;background:#fff6dd;border-radius:8px;padding:8px 10px;margin:8px 0}.gt-key{margin:8px 0;font-weight:600;display:flex;gap:14px;flex-wrap:wrap}' +
    '.gt-xyrow{display:flex;align-items:center;gap:8px;font-size:1.6em;font-weight:700;margin:12px 0}' +
    '.gt-xy{min-width:84px;min-height:64px;border:2.5px solid #9fb3c8;border-radius:12px;background:#fff;font:inherit;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:4px 10px}' +
    '.gt-xy small{font-size:.5em;color:#5d6b7a;font-weight:600}.gt-xy.on{border-color:#0b6bcb;box-shadow:0 0 0 3px #cfe3fa}.gt-xy.right{border-color:#1f8a4c;background:#eaf7ef}.gt-xy.wrong{border-color:#c0392b;background:#fdecea}';
  if (global.document && !document.getElementById('gt-css')) { var st = document.createElement('style'); st.id = 'gt-css'; st.textContent = CSS; document.head.appendChild(st); }

  global.FastGraph = { ok: ok, blank: blank, tap: tap, press: press, key: key, answered: answered, correct: correct, answerText: answerText, given: given, instruction: instruction, html: html, where: where, ghost: ghost, geom: geom };
})(typeof window !== 'undefined' ? window : globalThis);
