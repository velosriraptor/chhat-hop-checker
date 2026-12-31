/* Chhat Hop movement rules (M1-M6 in docs/LEVEL-FORMAT.md).
 * Kanchabaari Games (fictional) - designers' viewer. This file is correct; the Python tool must agree with it.
 * Works in the browser (window.HopRules) and in Node (module.exports).
 */
(function (root) {
  "use strict";
  var DIRS = { U: [0, -1], R: [1, 0], D: [0, 1], L: [-1, 0] };
  var RAMP_DIR = { "^": "U", ">": "R", "v": "D", "<": "L" };
  var GLYPHS = "#.SK~rgbRGB^>v<";

  function parseLevel(text) {
    var lines = text.replace(/^﻿/, "").split(/\r\n|\n|\r/);
    var head = {}, i = 0;
    for (; i < lines.length; i++) {
      var s = lines[i].trim();
      if (s === "" || s.charAt(0) === ";") continue;
      if (s === "grid:") break;
      var c = s.indexOf(":");
      if (c < 0) throw new Error("E_HEADER: line " + (i + 1));
      head[s.slice(0, c).trim().toLowerCase()] = s.slice(c + 1).trim();
    }
    if (i >= lines.length) throw new Error("E_HEADER: no grid: line");
    var rows = [];
    for (var j = i + 1; j < lines.length; j++) {
      if (lines[j].trim() === "end") break;
      rows.push(lines[j].replace(/ +$/, ""));
    }
    if (j >= lines.length) throw new Error("E_HEADER: no end line");
    rows.forEach(function (r) {
      if (r.indexOf("\t") >= 0) throw new Error("E_TAB");
    });
    rows.forEach(function (r) {
      for (var k = 0; k < r.length; k++) if (GLYPHS.indexOf(r[k]) < 0) throw new Error("E_GLYPH: " + JSON.stringify(r[k]));
    });
    var w = rows[0] ? rows[0].length : 0;
    rows.forEach(function (r) { if (r.length !== w) throw new Error("E_RAGGED"); });
    return { id: head.id || "?", title: head.title || "", author: head.author || "", rows: rows };
  }

  function tile(rows, x, y) {
    if (y < 0 || y >= rows.length || x < 0 || x >= rows[0].length) return null;
    return rows[y].charAt(x);
  }

  function canEnter(rows, x, y, d, keys) {
    var t = tile(rows, x, y);
    if (t === null || t === "#") return false;
    if ("RGB".indexOf(t) >= 0 && keys.indexOf(t.toLowerCase()) < 0) return false;
    if (RAMP_DIR[t] && RAMP_DIR[t] !== d) return false;
    return true;
  }

  /* keys is a string such as "rb" (sorted). Returns null or {x, y, keys, goal, trail}. */
  function move(rows, x, y, keys, d) {
    var cur = tile(rows, x, y);
    if (RAMP_DIR[cur] && RAMP_DIR[cur] !== d) return null;
    var dx = DIRS[d][0], dy = DIRS[d][1];
    var nx = x + dx, ny = y + dy;
    if (!canEnter(rows, nx, ny, d, keys)) return null;
    var trail = [];
    for (;;) {
      trail.push([nx, ny]);
      var t = tile(rows, nx, ny);
      if ("rgb".indexOf(t) >= 0 && keys.indexOf(t) < 0) keys = (keys + t).split("").sort().join("");
      if (t === "K") return { x: nx, y: ny, keys: keys, goal: true, trail: trail };
      if (t !== "~") return { x: nx, y: ny, keys: keys, goal: false, trail: trail };
      if (!canEnter(rows, nx + dx, ny + dy, d, keys)) return { x: nx, y: ny, keys: keys, goal: false, trail: trail };
      nx += dx; ny += dy;
    }
  }

  function findAll(rows, ch) {
    var out = [];
    rows.forEach(function (r, y) { for (var x = 0; x < r.length; x++) if (r[x] === ch) out.push([x, y]); });
    return out;
  }

  var api = { DIRS: DIRS, RAMP_DIR: RAMP_DIR, parseLevel: parseLevel, tile: tile, canEnter: canEnter, move: move, findAll: findAll };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.HopRules = api;
})(this);
