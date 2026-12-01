/* Squad Builder: pick a torso, then legs, arms, head... for one model or a whole
   squad, see each part where it will go, and send the lot to Blender (TIOW Inbox).
   Parts are placed with the same maths as Part Sockets: socket @ gap @ fit. */
(function () {
  "use strict";
  var THREE = window.THREE;

  // ------------------------------------------------------------------ joints (TIOW Inbox's table)
  var JOINTS = {
    // mirror: a part fitted for one side only goes on the other as its mirror image (Josh, Nov 15: right parts, mirrored)
    "Arms": {socket: "Shoulder", sided: true, mirror: true},
    "Power Arms": {socket: "Shoulder", sided: true, mirror: true},   // arms with the weapon, fist or claw built in: no wrist (Dec 1)
    "Two-Handed Guns": {socket: "Shoulder", sided: true, mirror: true, spans: ["Shoulder L"]},
    "Two-Handed Melee": {socket: "Shoulder", sided: true, mirror: true, spans: ["Shoulder L"]},
    "Heavy Weapons": {socket: "Shoulder", sided: true, mirror: true, spans: ["Shoulder L"]},
    "Two-Handed Held": {socket: "Hand R"},     // held in both hands, no arms of its own: right hand, the other hand meets the left arm
    "Pistols": {socket: "Hand", sided: true, mirror: true}, "Melee": {socket: "Hand", sided: true, mirror: true},
    "Shields": {socket: "Hand", sided: true, mirror: true}, "Hands": {socket: "Hand", sided: true, mirror: true},
    "Heads": {socket: "Neck"}, "Backpacks": {socket: "Back"}, "Jump Packs": {socket: "Back"},
    "Legs": {socket: ["Waist", "Flat Waist"]}, "Adapters": {socket: "Waist"}, "Bases": {socket: "Base"},
    "Shoulder Pads": {socket: "Pad", sided: true, mirrorLeft: true},
    "Shoulder Shields": {socket: "Pad", sided: true, mirrorLeft: true},
    "Weapon Heads": {socket: "Weapon Head"},    // on a hand's or two-handed handle's stub (Marta's modular handles); no page step yet
    "Knee Pads": {socket: "Shin", sided: true, mirrorLeft: true},
    "Loincloths": {socket: "Belt Front"},
    // blade wings bring their connector (the wing's "adaptor") onto the pack's Wing Mount and hang from it (TIOW Inbox 1.17.5)
    "Wings": {socket: "Wing", sided: true, adaptor: {"Wing R": "Wing Mount R", "Wing L": "Wing Mount L"}},
    "Wing Mounts": {socket: "Wing Mount", sided: true},
    // hip plates and the buckle are parts others hang from (TIOW Inbox 1.17.6): holsters and sheaths on the plate, tabards on the buckle
    "Hip Plates": {socket: "Plate", sided: true},
    "Plate Accessories": {socket: "Plate Hang", sided: true, adaptor: {"Plate Hang R": "Plate R", "Plate Hang L": "Plate L"}},
    "Buckles": {socket: "Buckle"},
    "Tabards": {socket: "Tabard", adaptor: {"Tabard": "Buckle"}},
    // torsos with chest equipment and neck guard spots (Old Style Space Knight MK8, TIOW Inbox 1.17.7)
    "Chest Equipment": {socket: "Chest Equip", sided: true},
    "Neck Guards": {socket: "Neck Guard"},
    // chest inserts on Josh's cut Mar Fil Assault Torso 2 (TIOW Inbox 1.17.8)
    "Chest Inserts": {socket: "Chest Insert"}
  };
  var ALIAS = {"arm__Torso_r": "Shoulder R", "arm__Torso_l": "Shoulder L", "Wrist_socket_r": "Hand R",
    "Wrist_socket_l": "Hand L", "Head": "Neck", "Backpack": "Back"};
  function canon(t) { return ALIAS[t] || t; }

  // the steps, their slots, and where each slot goes: [host slot, socket]
  var STEPS = [
    {key: "base", label: "Base", types: ["Bases"], slots: [{k: "base", host: "legs", sock: "Base"}]},
    {key: "legs", label: "Legs", types: ["Legs"], slots: [{k: "legs"}]},
    {key: "torso", label: "Torso", types: ["Chests"], slots: [{k: "torso"}]},
    {key: "arms", label: "Arms", types: ["Arms", "Power Arms", "Two-Handed Guns", "Two-Handed Melee", "Heavy Weapons"],
      slots: [{k: "armR", side: "R", host: "torso", sock: "Shoulder R"}, {k: "armL", side: "L", host: "torso", sock: "Shoulder L"},
              {k: "arm2", tab: "Two-handed", lab: "2H", host: "torso", sock: "Shoulder R"}]},
    {key: "head", label: "Head", types: ["Heads"], slots: [{k: "head", host: "torso", sock: "Neck"}]},
    // only torsos with the spots (the Old Style Space Knight MK8 torsos, Nov 3)
    {key: "neckGuard", label: "Neck guard", types: ["Neck Guards"], need: "neck guard spot", slots: [{k: "neckG", host: "torso", sock: "Neck Guard"}]},
    {key: "chestEq", label: "Chest equipment", types: ["Chest Equipment"], need: "chest equipment spots",
      slots: [{k: "chestR", side: "R", host: "torso", sock: "Chest Equip R"}, {k: "chestL", side: "L", host: "torso", sock: "Chest Equip L"}]},
    // only torsos with the spot (MarFil Assault - Torso 2 Insert, Nov 9)
    {key: "insert", label: "Chest insert", types: ["Chest Inserts"], need: "chest insert spot", who: "so far only MarFil Assault - Torso 2 Insert has one",
      slots: [{k: "insert", host: "torso", sock: "Chest Insert"}]},
    {key: "pack", label: "Back", types: ["Backpacks", "Jump Packs"], slots: [{k: "pack", host: "torso", sock: "Back"}]},
    {key: "wings", label: "Wings", types: ["Wings"],
      slots: [{k: "wingR", side: "R", host: "pack", sock: "Wing R"}, {k: "wingL", side: "L", host: "pack", sock: "Wing L"}]},
    {key: "pads", label: "Shoulder pads", types: ["Shoulder Pads", "Shoulder Shields"],
      slots: [{k: "padR", side: "R", host: "armR", sock: "Pad R"}, {k: "padL", side: "L", host: "armL", sock: "Pad L"}]},
    {key: "weapons", label: "Weapons", types: ["Pistols", "Melee", "Two-Handed Held", "Shields", "Hands"],
      slots: [{k: "handR", side: "R", host: "armR", sock: "Hand R"}, {k: "handL", side: "L", host: "armL", sock: "Hand L"}]},
    {key: "shins", label: "Shin pads", types: ["Knee Pads"],
      slots: [{k: "shinR", side: "R", host: "legs", sock: "Shin R"}, {k: "shinL", side: "L", host: "legs", sock: "Shin L"}]},
    // hip plates are always on where the legs have plate spots; holsters and sheaths hang from them (Nov 3)
    {key: "plates", label: "Hip plates", types: ["Hip Plates"], need: "plate spots",
      slots: [{k: "plateR", side: "R", host: "legs", sock: "Plate R"}, {k: "plateL", side: "L", host: "legs", sock: "Plate L"}]},
    {key: "holsters", label: "Holsters", types: ["Plate Accessories"],
      slots: [{k: "holsR", side: "R", host: "plateR", sock: "Plate Hang R"}, {k: "holsL", side: "L", host: "plateL", sock: "Plate Hang L"}]},
    // the buckle sits on the sculpted one; tabards hang from it (Nov 3)
    {key: "buckle", label: "Buckle", types: ["Buckles"], need: "a buckle spot", slots: [{k: "buckle", host: "legs", sock: "Buckle"}]},
    {key: "tabard", label: "Tabard", types: ["Tabards"], slots: [{k: "tabard", host: "buckle", sock: "Tabard"}]},
    // the front of the belt is the loincloth's alone (Josh, Oct 30); belt bits go on the hips and the back
    {key: "loin", label: "Loincloth", types: ["Loincloths"], slots: [{k: "loin", host: "legs", sock: "Belt Front"}]},
    {key: "belt", label: "Belt", types: ["Accessories", "Grenades", "Seals", "Trophies"], byFit: true,
      slots: [{k: "trophyR", tab: "Trophy R", lab: "TR", host: "legs", sock: "Trophy R", need: "trophy spots"},
              {k: "trophyL", tab: "Trophy L", lab: "TL", host: "legs", sock: "Trophy L", need: "trophy spots"},
              {k: "hipR", tab: "Right hip", lab: "R", host: "legs", sock: "Hip R"}, {k: "hipL", tab: "Left hip", lab: "L", host: "legs", sock: "Hip L"},
              {k: "beltB", tab: "Back", lab: "B", host: "legs", sock: "Belt Back"}]}
  ];
  var SLOT = {};
  STEPS.forEach(function (st, i) { st.slots.forEach(function (sl) { sl.step = i; SLOT[sl.k] = sl; }); });
  var ORDER = ["torso", "legs", "arm2", "armR", "armL", "head", "neckG", "chestR", "chestL", "insert", "pack", "wingR", "wingL", "padR", "padL", "handR", "handL", "shinR", "shinL", "plateR", "plateL", "holsR", "holsL", "buckle", "tabard", "loin", "trophyR", "trophyL", "hipR", "hipL", "beltB", "base"];   // how a model hangs together (and is sent)
  var PICK = ["base", "legs", "torso", "armR", "armL", "arm2", "head", "neckG", "chestR", "chestL", "insert", "pack", "wingR", "wingL", "padR", "padL", "handR", "handL", "shinR", "shinL", "plateR", "plateL", "holsR", "holsL", "buckle", "tabard", "loin", "trophyR", "trophyL", "hipR", "hipL", "beltB"];   // the order you pick in
  // a two-handed piece (both arms and the weapon in one) takes both shoulders: these slots can't be filled with it
  // TIOW Inbox finds pad and wrist spots on single arms only, so a two-handed piece takes a pad only where one was saved by hand
  var COVERED = {padR: "no pad spot on the two-handed piece", padL: "no pad spot on the two-handed piece",
    handR: "built into the two-handed piece", handL: "built into the two-handed piece"};
  var COVERED_NOTE = {padR: "Two-handed pieces have no pad spots yet: Blender would leave a pad beside the model, so it isn't sent.",
    handR: "This model's two-handed piece has its weapon built in: no hands to fill."};
  var HELD_NOTE = "The right-hand weapon is held in both hands: its other hand meets the left arm in Blender.";
  COVERED_NOTE.padL = COVERED_NOTE.padR; COVERED_NOTE.handL = COVERED_NOTE.handR;
  function covered(picks, k) {    // why slot k can't be filled on a model with a two-handed piece, or ""
    if (k === "handL" && picks.handR && (S.byId[picks.handR.id] || {}).type === "Two-Handed Held") return "the other hand of the two-handed weapon";
    if (!picks.arm2 || !COVERED[k]) return "";
    var p = S.byId[picks.arm2.id], want = SLOT[k].sock;
    return p && (p.sockets || []).some(function (q) { return q.t === want; }) ? "" : COVERED[k];
  }
  function hostKey(picks, sl) {   // the right pad hangs from the two-handed piece when there is one
    return (sl.host === "armR" || sl.host === "armL") && picks.arm2 ? "arm2" : sl.host;
  }
  var SPACING = 80;              // mm between models in a squad

  // ------------------------------------------------------------------ state
  var S = {
    index: null, parts: [], byId: {}, types: {}, source: null, libHandle: null, inbHandle: null,
    libPath: "D:\\Kitbash Library", adaptor: 3, models: [{}], cur: 0, same: true, step: 0, slot: "base",
    hover: null, geo: {}, geoWait: {}, thumbs: {}, sentLog: [],
    hide: {lines: [], paths: {}, words: [], types: []}, showHidden: false, armour: "Tacticus"
  };
  // ------------------------------------------------------------------ armour (Josh, Nov 9): Tacticus (all power armour:
  // Tacticus, Heresy, Phobos), Terminator or Gravis, from the library's mark folder ("Maker - Mark\..."). Bases, Bits
  // and belt bits fit them all.
  var ARMOURS = ["Tacticus", "Terminator", "Gravis"];
  var ANY_TYPES = {"Accessories": 1, "Grenades": 1, "Seals": 1, "Trophies": 1};
  function armourOf(p) {
    var top = String(p.path || "").split("\\")[0], mark = top.split(" - ").slice(1).join(" - ");
    if (top === "Bases" || top === "Bits" || ANY_TYPES[p.type]) return "";
    return mark === "Terminator" || mark === "Gravis" ? mark : "Tacticus";
  }
  function armourFits(p) { var a = armourOf(p); return !a || a === S.armour; }
  var params = new URLSearchParams(location.search);
  var $ = function (id) { return document.getElementById(id); };
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
  function status(msg) { $("status").textContent = msg || ""; }
  try {
    var lp = localStorage.getItem("sb.libpath"); if (lp) S.libPath = lp;
    var an = +localStorage.getItem("sb.adaptor"); if (an) S.adaptor = an;
  } catch (e) { /* storage blocked: keep the defaults */ }
  if (params.get("libpath")) S.libPath = params.get("libpath");
  var SHARE = params.get("share") === "1";   // served by share_server.py to the people Josh shares it with: Send goes to his PC

  // ------------------------------------------------------------------ matrices (sidecars hold 4x4 row by row)
  function M4(a) { var m = new THREE.Matrix4(); m.set.apply(m, a); return m; }
  var MX = M4([-1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  function T(x, y, z) { return new THREE.Matrix4().makeTranslation(x, y, z); }
  function rotOnly(m) { var r = new THREE.Matrix4().extractRotation(m); return r; }
  function conj(a) { return MX.clone().multiply(M4(a)).multiply(MX); }
  function flat(m) { var e = m.clone().transpose().elements; return Array.prototype.slice.call(e); }
  function swapSide(t) {
    if (/ R$/.test(t)) return t.slice(0, -2) + " L";
    if (/ L$/.test(t)) return t.slice(0, -2) + " R";
    if (/_r$/.test(t)) return t.slice(0, -2) + "_l";
    if (/_l$/.test(t)) return t.slice(0, -2) + "_r";
    return t;
  }

  // ------------------------------------------------------------------ reading the library
  function idb() {
    return new Promise(function (res, rej) {
      var r = indexedDB.open("squad-builder", 1);
      r.onupgradeneeded = function () { r.result.createObjectStore("h"); };
      r.onsuccess = function () { res(r.result); }; r.onerror = function () { rej(r.error); };
    });
  }
  function idbGet(k) { return idb().then(function (db) { return new Promise(function (res) { var q = db.transaction("h").objectStore("h").get(k); q.onsuccess = function () { res(q.result); }; q.onerror = function () { res(null); }; }); }).catch(function () { return null; }); }
  function idbSet(k, v) { return idb().then(function (db) { db.transaction("h", "readwrite").objectStore("h").put(v, k); }).catch(function () {}); }

  function readBytes(rel, stamp) {
    if (S.source) return fetch(S.source + rel.split("/").map(encodeURIComponent).join("/") + (stamp ? "?v=" + stamp : "")).then(function (r) { if (!r.ok) throw new Error(rel + " " + r.status); return r.arrayBuffer(); });
    var parts = rel.split("/"), d = Promise.resolve(S.libHandle);
    parts.slice(0, -1).forEach(function (p) { d = d.then(function (h) { return h.getDirectoryHandle(p); }); });
    return d.then(function (h) { return h.getFileHandle(parts[parts.length - 1]); })
      .then(function (fh) { return fh.getFile(); }).then(function (f) { return f.arrayBuffer(); });
  }
  function BDIR() { return window.SB_DEMO ? "builder/" : "_builder/"; }   // the online demo cannot publish a "_" folder
  function loadIndex() {
    return readBytes(BDIR() + "index.json").then(function (b) {
      var idx = JSON.parse(new TextDecoder().decode(b));
      S.index = idx; S.parts = idx.parts; S.types = idx.types || {}; S.byId = {};
      if (idx.joints) Object.keys(idx.joints).forEach(function (k) { if (JOINTS[k] && idx.joints[k] && typeof idx.joints[k] === "object") Object.assign(JOINTS[k], idx.joints[k]); });
      S.parts.forEach(function (p) { S.byId[p.id] = p; norm(p); (p.variants || []).forEach(norm); p.pv = stampOf(p); });
      S.conn = {};               // the printed connectors (spacer, pauldron guide): drawn where a socket's "conn" says, never picked
      (idx.connectors || []).forEach(function (c) { S.byId[c.id] = c; S.conn[c.kind] = c; });
      return readBytes("_hidden.txt").then(function (b) { readHide(new TextDecoder().decode(b)); }, function () { readHide(""); });
    }).then(function () {
      return readBytes(BDIR() + CORR).then(function (b) { replayCorrections(new TextDecoder().decode(b)); }, function () {});
    }).then(function () {
      $("libdot").classList.add("on");
      $("libtxt").textContent = S.parts.length + " parts";
      renderAll();
    });
  }
  /* A preview fetched from a server is asked for under a stamp of the part's placement data: when a part's file is
     moved (its origin onto the joint, notes 101) its fits, sockets and preview change together, so a browser can't
     draw a copy of the preview it kept from before under the new fits. FNV-1a of the data, base 36. */
  function stampOf(p) {
    var t = JSON.stringify([p.fits, p.sockets, (p.variants || []).map(function (v) { return [v.align, v.fits, v.sockets]; })]), h = 0x811c9dc5;
    for (var i = 0; i < t.length; i++) { h ^= t.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
    return h.toString(36);
  }
  function norm(d) {           // socket and fit names on the current names
    var f = {};
    Object.keys(d.fits || {}).forEach(function (k) { f[canon(k)] = d.fits[k]; });
    d.fits = f;
    (d.sockets || []).forEach(function (s) { s.t = canon(s.t); });
  }

  // ------------------------------------------------------------------ preview meshes
  function geometry(id) {
    if (S.geo[id]) return Promise.resolve(S.geo[id]);
    if (S.geoWait[id]) return S.geoWait[id];
    var p = S.byId[id] || (S.lib && S.lib.byId[id]);          // a library-only part (the Library section): its preview by id
    if (!p || !p.prev) return Promise.resolve(null);
    var get;
    if (p.prev.indexOf("#") > 0) {          // a slice of a pack file (the online demo)
      var at = p.prev.split("#"), r = at[1].split(":").map(Number);
      S.packs = S.packs || {};
      S.packs[at[0]] = S.packs[at[0]] || readBytes(BDIR() + at[0]).then(function (b) {
        if (!/\.txt$/.test(at[0])) return b;                // base64 text: the online demo can only serve text
        var t = atob(new TextDecoder().decode(b).replace(/\s+/g, "")), u = new Uint8Array(t.length);
        for (var k = 0; k < t.length; k++) u[k] = t.charCodeAt(k);
        return u.buffer;
      });
      get = S.packs[at[0]].then(function (b) { return b.slice(r[0], r[0] + r[1]); });
    } else get = readBytes(BDIR() + p.prev, p.pv);
    S.geoWait[id] = get.then(function (b) {
      var dv = new DataView(b), nv = dv.getUint32(4, true), nt = dv.getUint32(8, true);
      var pos = new Float32Array(b, 12, nv * 3), idx = new Uint32Array(b.slice(12 + nv * 12, 12 + nv * 12 + nt * 12));
      var g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3));
      g.setIndex(new THREE.BufferAttribute(idx, 1));
      g.computeVertexNormals(); g.computeBoundingBox();
      var e = new THREE.EdgesGeometry(g, 32);
      S.geo[id] = {g: g, e: e};
      return S.geo[id];
    }).catch(function () { return null; });
    return S.geoWait[id];
  }

  // ------------------------------------------------------------------ which parts go in a slot, and as what
  function spec(p) { return JOINTS[p.type] || {}; }
  function plainMirror(d) {
    var o = {fits: {}, sockets: [], upright: d.upright};
    Object.keys(d.fits || {}).forEach(function (k) { o.fits[swapSide(k)] = flat(conj(d.fits[k])); });
    (d.sockets || []).forEach(function (s) {
      var q = {t: swapSide(s.t), m: flat(conj(s.m))};
      if (s.conn) q.conn = s.conn.map(function (c) { return {k: c.k, m: flat(conj(c.m))}; });
      o.sockets.push(q);
    });
    return o;
  }
  /* {data, v, mirror, align, name} for this part in this slot, or null if it can't go there */
  function mirrorable(sl) { return sl.k === "arm2" || (!sl.side && !STEPS[sl.step].byFit); }   // Josh, Nov 20: the middle parts can be mirrored where they are
  function mirOf(m, k) { return !!((m || {}).mir || {})[k] && mirrorable(SLOT[k]); }
  function asFor(p, sl, mirror2) {
    var side = sl.side, sp = spec(p), base = {data: p, v: null, mirror: false, align: null, name: p.name};
    if (STEPS[sl.step].byFit) return p.fits[sl.sock] ? base : null;   // belt bits: wherever they have a fit for
    if (sl.k === "arm2") return !sp.spans ? null : !mirror2 ? base :   // the Two-handed tab: pieces with both arms, on Shoulder R
      {data: plainMirror(p), v: null, mirror: true, align: MX.clone(), name: p.name + " (mirrored)"};   // or mirrored, on Shoulder L (Josh, Nov 20)
    if (mirror2 && mirrorable(sl) && !sp.spans)            // a middle part mirrored where it is (legs, torso, head, pack...)
      return {data: plainMirror(p), v: null, mirror: true, align: MX.clone(), name: p.name + " (mirrored)"};
    if (sp.spans) return null;                                    // ...and nowhere else
    if (!side) return base;
    var mine = p.side || sideOfFits(p);
    // fitted for the other side only, no maker's copy for this one: its mirror image (the same rule as TIOW Inbox 1.17.10)
    if (sp.mirror && !p.fits[sp.socket + " " + side] && p.fits[sp.socket + " " + (side === "R" ? "L" : "R")] &&
        !(p.variants || []).some(function (x) { return x.side === side && !x.synth && !x.duplicate; }))
      return {data: plainMirror(p), v: null, mirror: true, align: MX.clone(), name: p.name + " (mirrored)"};
    // a part with no side of its own is a right-hand part (Mar Fil ship their pads that way)
    if (mine === side || (!mine && (side === "R" || p.fits[(sp.socket || "") + " " + side]))) return base;
    var v = (p.variants || []).filter(function (x) { return x.side === side && !x.synth; })[0];
    if (v) return {data: v, v: v.i, mirror: false, align: M4(v.align), name: v.name};
    if (sp.mirrorLeft || sp.mirrorSides) {
      if (p.fits[sp.socket + " " + side]) return base;
      return {data: plainMirror(p), v: null, mirror: true, align: MX.clone(), name: p.name + " (mirrored)"};
    }
    return null;
  }
  function sideOfFits(p) {
    var s = Object.keys(p.fits || {}).map(function (k) { return (/ ([RL])$/.exec(k) || [])[1]; }).filter(Boolean);
    return s.length && s.every(function (x) { return x === s[0]; }) ? s[0] : null;
  }
  // ------------------------------------------------------------------ parts you've hidden (the library's _hidden.txt)
  // One line each: a part's library path (what the Hide button writes), "word: aquila" (any part with that in its
  // name), "type: Seals" (a whole type), or a "#" comment. Nothing is deleted: the page just leaves these out.
  var HIDE_HEAD = ["# Parts the Squad Builder leaves out. Nothing is deleted: take a line out to bring a part back.",
    "# A library path hides that part (the page's Hide button writes these), \"word: <text>\" hides every part",
    "# with that in its name, \"type: <type>\" a whole type. Renegade chapter: no aquilas, purity seals or scrolls.",
    "word: aquila", "word: aquilla", "word: purity seal", "word: scroll", "type: Seals"];
  function readHide(txt) {
    var lines = txt.replace(/^\ufeff/, "").split(/\r?\n/);
    if (!txt.trim()) lines = HIDE_HEAD.slice();
    var h = {lines: lines, paths: {}, words: [], types: [], fresh: !txt.trim()};
    lines.forEach(function (l) {
      var t = l.trim(), m;
      if (!t || t[0] === "#") return;
      if ((m = /^word:\s*(.+)$/i.exec(t))) h.words.push(m[1].toLowerCase());
      else if ((m = /^type:\s*(.+)$/i.exec(t))) h.types.push(m[1].toLowerCase());
      else h.paths[t.toLowerCase()] = true;
    });
    S.hide = h;
  }
  function hiddenBy(p) {            // why a part is hidden ("" if it isn't)
    if (S.hide.paths[p.path.toLowerCase()]) return "hidden";
    var t = (p.name + " " + (p.orig || "")).toLowerCase(), w;
    for (var i = 0; i < S.hide.words.length; i++) { w = S.hide.words[i]; if (t.indexOf(w) >= 0) return "word: " + w; }
    if (S.hide.types.indexOf(String(p.type).toLowerCase()) >= 0) return "type: " + p.type;
    return "";
  }
  function saveHide() {
    var body = S.hide.lines.join("\r\n").replace(/(\r\n)*$/, "") + "\r\n";
    if (!S.libHandle) return Promise.resolve();          // test or demo: kept for this visit
    return S.libHandle.getFileHandle("_hidden.txt", {create: true}).then(function (fh) { return fh.createWritable(); })
      .then(function (w) { return w.write(body).then(function () { return w.close(); }); })
      .catch(function (e) { status("Couldn't save _hidden.txt in the library: " + e.message); });
  }
  function toggleHide(p) {
    var why = hiddenBy(p);
    if (why && why !== "hidden") { status(p.name + " is hidden by \"" + why + "\" in _hidden.txt: take that line out to bring it back."); return; }
    if (why) S.hide.lines = S.hide.lines.filter(function (l) { return l.trim().toLowerCase() !== p.path.toLowerCase(); });
    else S.hide.lines.push(p.path);
    readHide(S.hide.lines.join("\n"));
    saveHide(); renderPicker(); status(why ? p.name + " is back." : p.name + " hidden: it's left out once Hide parts is off.");
  }
  function candidates(sl, all) {
    var st = STEPS[sl.step];
    return S.parts.filter(function (p) { return st.types.indexOf(p.type) >= 0 && armourFits(p) && asFor(p, sl) && (all || S.showHidden || !hiddenBy(p)); });
  }

  // ------------------------------------------------------------------ placing a model
  function socketsOf(inst) {
    var out = {};
    (inst.as.data.sockets || []).forEach(function (s) { out[s.t] = inst.W.clone().multiply(M4(s.m)); });
    return out;
  }
  function fitMatrix(as, tname, stored) {
    var pe = !stored && S.adj && S.adj.pending;
    if (pe && as.pid === pe.id && as.v === pe.v) {            // an adjustment being tried out (Adjust), on every model showing the part
      if (!!as.mirror === pe.mirror && tname === pe.sock) return pe.F.clone();
      if (as.v == null && !!as.mirror !== pe.mirror && tname === swapSide(pe.sock) && tname !== pe.sock) return MX.clone().multiply(pe.F).multiply(MX);
    }
    var f = as.data.fits && as.data.fits[tname];
    if (f) return M4(f);
    var t = S.types[tname];
    return t && t.mat ? M4(t.mat) : null;
  }
  function onto(sockW, as, tname) {
    var off = fitMatrix(as, tname);
    if (!off) return null;
    var gap = (S.types[tname] || {}).gap || 0;
    return sockW.clone().multiply(T(0, 0, gap)).multiply(off);
  }
  /* A part with no fit for this socket yet: dropped with its middle on the socket, upright as its file is, and marked
     (inst.nofit, inst.dropF = that place as a fit). It is only a starting place for Adjust: nothing is saved until
     Save fit, and the part keeps its "no fit yet" tag until then. */
  function dropOn(inst, sockW, as, tname) {
    var Sg = sockW.clone().multiply(T(0, 0, (S.types[tname] || {}).gap || 0)), g = S.geo[as.pid], c = new THREE.Vector3();
    if (g && g.g.boundingBox) { g.g.boundingBox.getCenter(c); if (as.align) c.applyMatrix4(as.align); }
    else if (as.pid != null && !S.geoWait[as.pid]) geometry(as.pid).then(function (x) { if (x) redraw(); });
    var o = new THREE.Vector3().setFromMatrixPosition(Sg), U = as.data.upright ? rotOnly(M4(as.data.upright)) : new THREE.Matrix4();
    inst.W = T(o.x, o.y, o.z).multiply(U).multiply(T(-c.x, -c.y, -c.z));
    inst.dropF = Sg.clone().invert().multiply(inst.W); inst.nofit = true;
    inst.note = "no " + tname + " fit yet: dropped on its spot, place it with Adjust, then Save fit";
  }
  function seat(inst, sockW, tname, host) {   // where the part's fit hangs from (the socket with its gap): Adjust works in this frame
    inst.Sw = sockW.clone().multiply(T(0, 0, (S.types[tname] || {}).gap || 0)); inst.asock = tname; inst.host = host || null;
  }
  /* The printed connectors on a host's socket (Dec 1, Josh: "the arm adaptor doesnt seem to be being placed on the
     arm"): the shoulder spacer on a torso's Shoulder R / L, the pauldron guide on an arm's Pad R / L. Each socket's
     "conn" gives its own -> socket; a left socket's is the mirror image (the same rule TIOW Inbox uses). Shown with the
     part that sits on it; TIOW Inbox brings them in Blender itself, so they aren't sent. */
  function bringConnectors(out, host, sock, k, inst) {
    if (!host || !host.W || !inst.W) return;
    var e = (host.as.data.sockets || []).filter(function (q) { return q.t === sock; })[0];
    ((e && e.conn) || []).forEach(function (c, j) {
      var part = (S.conn || {})[c.k];
      if (!part) return;
      var left = / L$/.test(sock);
      out.push({slot: "conn:" + k + ":" + sock + ":" + j, part: part, conn: true,
        as: {data: part, v: null, mirror: left, align: left ? MX.clone() : null, name: part.name, pid: part.id},
        W: host.W.clone().multiply(M4(e.m)).multiply(M4(c.m)), note: part.name.toLowerCase() + ", brought by the " + (STEPS[SLOT[k].step].label.toLowerCase())});
    });
  }
  function natural(a, b) {
    var x = a.toLowerCase().split(/(\d+)/), y = b.toLowerCase().split(/(\d+)/);
    for (var i = 0; i < Math.min(x.length, y.length); i++) {
      if (x[i] === y[i]) continue;
      var nx = +x[i], ny = +y[i];
      return (i % 2 && !isNaN(nx) && !isNaN(ny)) ? nx - ny : (x[i] < y[i] ? -1 : 1);
    }
    return x.length - y.length;
  }
  function connectorOf(p) {      // the part a wing brings with it (its sockets file's "adaptor": a path in the library)
    var want = String(p.adaptor || "").toLowerCase();
    return want ? S.parts.filter(function (q) { return q.path.toLowerCase() === want; })[0] : null;
  }
  function adaptorPart() {      // the one TIOW Inbox brings: its Adaptor number, in folder order
    var ads = S.parts.filter(function (p) { return p.type === "Adapters"; }).sort(function (a, b) { return natural(a.path.split("\\").pop(), b.path.split("\\").pop()); });
    return ads[Math.min(Math.max(S.adaptor, 1), ads.length) - 1];
  }
  // ------------------------------------------------------------------ a base rises to meet the feet (TIOW Inbox 1.17.2's settle_base)
  var BASE = {cell: 0.5, step: 0.25, band: 1000.0, sink: 0.2, max: 25.0}, riseCache = {};
  function trisIn(g, M) {        // the preview's triangles through M, as flat [x0,y0,z0, x1,..] per triangle
    var a = g.g.attributes.position.array, ix = g.g.index.array, out = new Float64Array(ix.length * 3), v = new THREE.Vector3();
    for (var i = 0; i < ix.length; i++) { v.set(a[ix[i] * 3], a[ix[i] * 3 + 1], a[ix[i] * 3 + 2]).applyMatrix4(M); out[i * 3] = v.x; out[i * 3 + 1] = v.y; out[i * 3 + 2] = v.z; }
    return out;
  }
  function heightField(t, keep, lowest) {    // keep(i) picks triangles; min (lowest) or max z per 0.5 mm cell
    var f = new Map();
    for (var i = 0; i < t.length / 9; i++) {
      if (!keep(i)) continue;
      var o = i * 9, ax = t[o], ay = t[o + 1], az = t[o + 2], bx = t[o + 3], by = t[o + 4], bz = t[o + 5], cx = t[o + 6], cy = t[o + 7], cz = t[o + 8];
      var e = Math.max(Math.hypot(bx - ax, by - ay, bz - az), Math.hypot(cx - bx, cy - by, cz - bz), Math.hypot(ax - cx, ay - cy, az - cz));
      var k = Math.min(60, Math.max(1, Math.ceil(e / BASE.step)));
      for (var p = 0; p <= k; p++) for (var q = 0; q <= k - p; q++) {
        var u = p / k, w = q / k, x = ax + u * (bx - ax) + w * (cx - ax), y = ay + u * (by - ay) + w * (cy - ay), z = az + u * (bz - az) + w * (cz - az);
        var key = Math.floor(x / BASE.cell) * 100003 + Math.floor(y / BASE.cell), old = f.get(key);
        if (old === undefined || (lowest ? z < old : z > old)) f.set(key, z);
      }
    }
    return f;
  }
  function baseRise(legs, base, hs) {
    var key = legs.part.id + "|" + legs.as.v + "|" + legs.as.mirror + "|" + base.part.id;
    if (key in riseCache) return riseCache[key];
    var gl = S.geo[legs.part.id], gb = S.geo[base.part.id];
    if (!gl || !gb) {
      [legs.part.id, base.part.id].forEach(function (id) { if (!S.geo[id]) geometry(id).then(function (g) { if (g) redraw(); }); });
      return 0;
    }
    var inv = hs.clone().invert();
    var ML = inv.clone().multiply(legs.W); if (legs.as.align) ML.multiply(legs.as.align);
    var MB = inv.clone().multiply(base.W); if (base.as.align) MB.multiply(base.as.align);
    var tl = trisIn(gl, ML), tb = trisIn(gb, MB), zl = Infinity, i;
    for (i = 2; i < tl.length; i += 3) if (tl[i] < zl) zl = tl[i];
    var lo = [Infinity, Infinity], hi = [-Infinity, -Infinity];
    function lowTri(j) { var o = j * 9; return Math.min(tl[o + 2], tl[o + 5], tl[o + 8]) < zl + BASE.band; }
    for (i = 0; i < tl.length / 9; i++) if (lowTri(i)) for (var c = 0; c < 3; c++) {
      var x = tl[i * 9 + c * 3], y = tl[i * 9 + c * 3 + 1];
      lo[0] = Math.min(lo[0], x - 1); lo[1] = Math.min(lo[1], y - 1); hi[0] = Math.max(hi[0], x + 1); hi[1] = Math.max(hi[1], y + 1);
    }
    function nearTri(j) {
      var o = j * 9, x0 = Math.min(tb[o], tb[o + 3], tb[o + 6]), x1 = Math.max(tb[o], tb[o + 3], tb[o + 6]);
      var y0 = Math.min(tb[o + 1], tb[o + 4], tb[o + 7]), y1 = Math.max(tb[o + 1], tb[o + 4], tb[o + 7]);
      return x1 >= lo[0] && x0 <= hi[0] && y1 >= lo[1] && y0 <= hi[1];
    }
    var sole = heightField(tl, lowTri, true), top = heightField(tb, nearTri, false), gap = Infinity;
    sole.forEach(function (z, k) { var t = top.get(k); if (t !== undefined && z - t < gap) gap = z - t; });
    var rise = (gap === Infinity || gap <= -BASE.sink || gap > BASE.max) ? 0 : gap + BASE.sink;
    riseCache[key] = rise;
    return rise;
  }

  /* every part of model i placed: [{slot, part, as, W, note}] - with `try` = {slot, part} tried in a slot */
  function layout(i, tryPick) {
    var picks = Object.assign({}, S.models[i] || {});
    if (tryPick) {
      picks[tryPick.slot] = {id: tryPick.part.id};
      if (tryPick.slot === "arm2") { delete picks.armR; delete picks.armL; }        // trying a two-handed piece: it replaces both arms
      else if (tryPick.slot === "armR" || tryPick.slot === "armL") delete picks.arm2;
    }
    var out = [], by = {};
    var at = [-i * SPACING, 0, 0];
    ORDER.forEach(function (k) {
      var pk = picks[k];
      if (!pk) return;
      var p = S.byId[pk.id];
      if (!p) return;
      var sl = SLOT[k], as = asFor(p, sl, mirOf(picks, k));
      if (!as) return;
      as.pid = p.id;
      var inst = {slot: k, part: p, as: as, W: null, note: ""};
      if (k === "torso") {
        var U = as.data.upright ? rotOnly(M4(as.data.upright)) : new THREE.Matrix4();
        inst.W = T(at[0], at[1], at[2]).multiply(U);
      } else if (k === "legs") {
        var torso = by.torso;
        if (!torso) {           // picked before the torso: the legs stand on their own (on the base, if there is one)
          var UL = as.data.upright ? rotOnly(M4(as.data.upright)) : new THREE.Matrix4();
          inst.W = T(at[0], at[1], at[2]).multiply(UL); inst.free = true;
          out.push(inst); by.legs = inst; return;
        }
        var ts = socketsOf(torso), placed = false;
        ["Waist", "Flat Waist"].forEach(function (w) {
          if (!placed && ts[w] && as.data.fits[w]) { inst.W = onto(ts[w], as, w); inst.sock = w; placed = true; seat(inst, ts[w], w, torso); }
        });
        if (!placed && as.data.fits["Flat Waist"] && ts["Waist"]) {
          var ad = adaptorPart();
          if (ad) {
            var aas = {data: ad, v: null, mirror: false, align: null, name: ad.name};
            var aw = onto(ts["Waist"], aas, "Waist");
            if (aw) {
              var ainst = {slot: "adaptor", part: ad, as: aas, W: aw, note: "adaptor, brought by the legs"};
              out.push(ainst); by.adaptor = ainst;
              var as2 = socketsOf(ainst);
              if (as2["Flat Waist"]) { inst.W = onto(as2["Flat Waist"], as, "Flat Waist"); placed = !!inst.W; if (placed) seat(inst, as2["Flat Waist"], "Flat Waist", ainst); }
            }
          }
        }
        if (!inst.W && ts["Waist"]) { dropOn(inst, ts["Waist"], as, "Waist"); inst.sock = "Waist"; seat(inst, ts["Waist"], "Waist", torso); }
        else if (!inst.W) inst.note = "no waist fit yet, and no Waist on this torso: placed by eye in Blender";
      } else {
        if (covered(picks, k)) { inst.note = covered(picks, k); inst.covered = true; out.push(inst); return; }
        var hk = hostKey(picks, sl), host = by[hk];
        if (!host && k === "base") {      // picked first: the base on its own, on the grid
          inst.W = onto(T(at[0], at[1], at[2]), as, "Base") || T(at[0], at[1], at[2]); inst.free = true;
          out.push(inst); by.base = inst; return;
        }
        if (!host) { inst.note = "needs " + (SLOT[hk] ? STEPS[SLOT[hk].step].label.toLowerCase() : hk); inst.nospot = true; out.push(inst); return; }
        var sock = sl.sock;
        if (spec(p).spans) sock = as.mirror ? "Shoulder L" : "Shoulder R";
        var hs = socketsOf(host)[sock];
        var via = (spec(p).adaptor || {})[sock];
        if (!hs && via) {               // a wing: its connector goes on the pack's Wing Mount first, the wing on the connector
          var vs = socketsOf(host)[via], conn = connectorOf(p);
          if (!vs || !conn) { inst.note = !vs ? "no " + via + " on this back" : "its connector isn't in the library"; inst.nospot = !vs; out.push(inst); return; }
          var cas = asFor(conn, sl);
          var cw = cas && onto(vs, cas, via);
          if (cw) {
            var cinst = {slot: "mount" + (sl.side || ""), part: conn, as: cas, W: cw, note: "connector, brought by the wing"};
            out.push(cinst); by[cinst.slot] = cinst;
            hs = socketsOf(cinst)[sock];
          }
        }
        if (!hs) {
          // only a wrist, pad or shin spot can still be found in Blender (on parts Prepare hasn't anchored yet)
          var findable = !host.part.anchored && /^(Hand|Pad|Shin)( [RL])?$/.test(sock);
          inst.note = findable ? "Blender finds the " + sock + " socket" : "no " + sock + " on these " + STEPS[SLOT[hk].step].label.toLowerCase();
          inst.nospot = !findable;
          out.push(inst); return;
        }
        inst.W = onto(hs, as, sock);
        if (!inst.W) dropOn(inst, hs, as, sock);
        bringConnectors(out, host, sock, k, inst);
        if (spec(p).spans) bringConnectors(out, host, swapSide(sock), k, inst);    // a two-armed piece sits on both spacers
        seat(inst, hs, sock, by["mount" + (sl.side || "")] && via ? by["mount" + (sl.side || "")] : host);
        if (!inst.nofit && k === "base" && (as.data.exact || []).indexOf("Base") < 0) {   // rise to meet the feet, as the inbox does (not once corrected by hand)
          var rise = baseRise(host, inst, hs);
          if (rise) { var zax = new THREE.Vector3().setFromMatrixColumn(hs, 2).normalize().multiplyScalar(rise); inst.W = T(zax.x, zax.y, zax.z).multiply(inst.W); }
        }
        if (spec(p).spans) inst.spans = true;
      }
      out.push(inst);
      if (inst.W) by[k] = inst;
    });
    // stand on the base, as the inbox does
    var legs = by.legs, base = by.base;
    if (legs && base) {
      var bsock = socketsOf(legs)["Base"];
      if (bsock) {
        var up = new THREE.Vector3().setFromMatrixColumn(bsock, 2).normalize();
        var pp = new THREE.Vector3().setFromMatrixPosition(bsock);
        var q = new THREE.Quaternion().setFromUnitVectors(up, new THREE.Vector3(0, 0, 1));
        var turn = T(pp.x, pp.y, pp.z).multiply(new THREE.Matrix4().makeRotationFromQuaternion(q)).multiply(T(-pp.x, -pp.y, -pp.z));
        out.forEach(function (o) { if (o.W) o.W = turn.clone().multiply(o.W); if (o.Sw) o.Sw = turn.clone().multiply(o.Sw); });
        var low = new THREE.Vector3().setFromMatrixPosition(turn.clone().multiply(bsock)).z;
        var g = S.geo[base.part.id];
        if (g) {
          var M = base.W.clone(); if (base.as.align) M.multiply(base.as.align);
          var a = g.g.attributes.position.array, v = new THREE.Vector3();
          for (var j = 0; j < a.length; j += 3) { v.set(a[j], a[j + 1], a[j + 2]).applyMatrix4(M); if (v.z < low) low = v.z; }
        } else if (!S.geoWait[base.part.id]) {
          geometry(base.part.id).then(function (g) { if (g) redraw(); });
        }
        var drop = by.torso ? T(0, 0, -low) : T(at[0] - pp.x, at[1] - pp.y, -low);   // no torso yet: the legs stand on the model's spot
        out.forEach(function (o) { if (o.W) o.W = drop.clone().multiply(o.W); if (o.Sw) o.Sw = drop.clone().multiply(o.Sw); });
      }
    } else if (base && base.free) {
      var gb = S.geo[base.part.id];
      if (gb) {
        var Mb = base.W.clone(); if (base.as.align) Mb.multiply(base.as.align);
        var ab = gb.g.attributes.position.array, vb = new THREE.Vector3(), lowb = Infinity;
        for (var jb = 0; jb < ab.length; jb += 3) { vb.set(ab[jb], ab[jb + 1], ab[jb + 2]).applyMatrix4(Mb); if (vb.z < lowb) lowb = vb.z; }
        base.W = T(0, 0, -lowb).multiply(base.W);
      } else if (!S.geoWait[base.part.id]) geometry(base.part.id).then(function (g) { if (g) redraw(); });
    }
    return out;
  }

  // ------------------------------------------------------------------ the 3D view
  var view = $("view"), renderer, scene, camera, controls, groups = {model: new THREE.Group(), ghost: new THREE.Group()};
  var MAT = {
    part: new THREE.MeshStandardMaterial({color: 0xb9bcb6, roughness: 0.75, metalness: 0.05, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1}),
    cur: new THREE.MeshStandardMaterial({color: 0xd6cdb8, roughness: 0.7, metalness: 0.05, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1}),
    edge: new THREE.LineBasicMaterial({color: 0x23262a, transparent: true, opacity: 0.55}),
    conn: new THREE.MeshStandardMaterial({color: 0x9a6fd6, roughness: 0.6, metalness: 0.05, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1}),   // printed connectors: purple
    ghost: new THREE.MeshBasicMaterial({color: 0x5fb4ff, transparent: true, opacity: 0.18, depthWrite: false}),
    gedge: new THREE.LineBasicMaterial({color: 0x5fb4ff, transparent: true, opacity: 0.95, depthTest: false})
  };
  function initView() {
    renderer = new THREE.WebGLRenderer({antialias: true});
    renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
    renderer.setClearColor(0x15181b);
    view.insertBefore(renderer.domElement, view.firstChild);
    scene = new THREE.Scene();
    scene.add(new THREE.HemisphereLight(0xffffff, 0x30343a, 0.85));
    var d = new THREE.DirectionalLight(0xffffff, 0.75); d.position.set(60, 120, 160); scene.add(d);
    var grid = new THREE.GridHelper(400, 40, 0x2b3036, 0x22262b); grid.rotation.x = Math.PI / 2; scene.add(grid);
    scene.add(groups.model); scene.add(groups.ghost);
    camera = new THREE.PerspectiveCamera(32, 1, 1, 5000);
    camera.up.set(0, 0, 1);
    camera.position.set(40, 260, 90);
    controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 0, 30); controls.enableDamping = true;
    function size() {
      var r = view.getBoundingClientRect();
      renderer.setSize(r.width, r.height, false); camera.aspect = r.width / Math.max(1, r.height); camera.updateProjectionMatrix();
    }
    window.addEventListener("resize", size); size();
    adjInit();
    (function loop() { controls.update(); renderer.render(scene, camera); requestAnimationFrame(loop); })();
  }
  function meshFor(inst, ghost, current) {
    var g = S.geo[inst.part.id];
    if (!g) { geometry(inst.part.id).then(function (gg) { if (gg) redraw(); }); return null; }   // no preview: draw nothing, don't loop
    var M = inst.W.clone(); if (inst.as.align) M.multiply(inst.as.align);
    var obj = new THREE.Group();
    var m = new THREE.Mesh(g.g, ghost ? MAT.ghost : inst.conn ? MAT.conn : current ? MAT.cur : MAT.part);
    var e = new THREE.LineSegments(g.e, ghost ? MAT.gedge : MAT.edge);
    if (ghost) { m.renderOrder = 2; e.renderOrder = 3; }
    [m, e].forEach(function (o) { o.matrixAutoUpdate = false; o.matrix.copy(M); obj.add(o); });
    return obj;
  }
  function clear(g) { while (g.children.length) g.remove(g.children[0]); }
  var framed = 0;
  function redraw() {
    if (!scene) return;
    clear(groups.model); clear(groups.ghost);
    if (S.adj && S.adj.sel && !S.adj.dragging) setTimeout(adjSync, 0);
    var box = new THREE.Box3();
    S.models.forEach(function (_m, i) {
      layout(i).forEach(function (inst) {
        if (!inst.W) return;
        var picked = S.adj && S.adj.on && S.adj.sel && S.adj.sel.i === i && adjShown() === inst.slot;
        var o = meshFor(inst, false, picked || (!(S.adj && S.adj.on) && i === S.cur && S.models.length > 1));
        if (o) { o.userData = {i: i, slot: inst.slot}; groups.model.add(o); box.expandByObject(o); }
      });
    });
    if (S.hover) {
      var targets = S.same ? S.models.map(function (_m, i) { return i; }) : [S.cur];
      targets.forEach(function (i) {
        layout(i, S.hover).forEach(function (inst) {
          if (inst.slot !== S.hover.slot || !inst.W) return;
          var o = meshFor(inst, true);
          if (o) groups.ghost.add(o);
        });
      });
    }
    // frame the squad when a model starts or the squad size changes
    var started = S.models.filter(function (m) { return m.torso; }).length;
    if (started !== framed && !box.isEmpty()) {
      framed = started;
      var c = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3());
      var fov = camera.fov * Math.PI / 180, w = Math.max(sz.x / Math.max(camera.aspect, 0.3), sz.z, 40);
      var dist = w / (2 * Math.tan(fov / 2)) * 1.25 + sz.y / 2;
      controls.target.copy(c); camera.position.set(c.x - dist * 0.25, c.y + dist, c.z + dist * 0.28);
    }
  }

  // ------------------------------------------------------------------ outline drawings for the cards
  var thumbR = null, thumbQ = [], thumbBusy = false;
  function thumb(id, img) {
    if (S.thumbs[id]) { img.src = S.thumbs[id]; return; }
    thumbQ.push([id, img]); pump();
  }
  function pump() {
    if (thumbBusy || !thumbQ.length) return;
    thumbBusy = true;
    var job = thumbQ.shift();
    if (!job[1].isConnected) { thumbBusy = false; return pump(); }
    geometry(job[0]).then(function (g) {
      if (g) S.thumbs[job[0]] = drawThumb(S.byId[job[0]] || (S.lib && S.lib.byId[job[0]]) || {}, g);
      if (S.thumbs[job[0]]) job[1].src = S.thumbs[job[0]]; else job[1].replaceWith(Object.assign(document.createElement("span"), {textContent: "no preview", className: "tag"}));
      thumbBusy = false; pump();
    });
  }
  function drawThumb(p, g) {
    if (!thumbR) {
      thumbR = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true, alpha: true});
      thumbR.setSize(200, 200, false); thumbR.setClearColor(0x000000, 0);
    }
    var sc = new THREE.Scene();
    var U = p.upright ? rotOnly(M4(p.upright)) : new THREE.Matrix4();
    var fill = new THREE.Mesh(g.g, new THREE.MeshBasicMaterial({color: 0x1d2024, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1}));
    var lines = new THREE.LineSegments(g.e, new THREE.LineBasicMaterial({color: 0xd9dcd6}));
    [fill, lines].forEach(function (o) { o.matrixAutoUpdate = false; o.matrix.copy(U); sc.add(o); });
    var b = g.g.boundingBox.clone().applyMatrix4(U), c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3());
    var half = Math.max(s.x, s.z) * 0.56 + 0.5;
    var cam = new THREE.OrthographicCamera(-half, half, half, -half, 0.1, 2000);
    cam.up.set(0, 0, 1); cam.position.set(c.x - s.length() * 0.35, c.y + 500, c.z + s.length() * 0.2); cam.lookAt(c);
    thumbR.render(sc, cam);
    return thumbR.domElement.toDataURL("image/png");
  }

  // ------------------------------------------------------------------ the panels
  function pickOf(i, k) { return (S.models[i] || {})[k]; }
  // a fit the cuts found only near (a variant of the cut's shape: written, to be looked at; docs/PLAN.md): flagged
  // until it is corrected by hand (Save Correction makes it exact)
  function nearFit(as) {
    var d = (as && as.data) || {}, ex = d.exact || [];
    var c = (d.check || []).filter(function (t) { return ex.indexOf(t) < 0; });
    return c.length ? "near fit (" + c.join(", ") + "): check it" : "";
  }
  function renderSteps() {
    var m = S.cur, html = "", mdl = S.models[m] || {};
    STEPS.forEach(function (st, si) {
      var slots = st.slots.filter(function (sl) {      // arms: the two-handed piece, or the right and left arms
        return st.key !== "arms" || (mdl.arm2 ? sl.k === "arm2" : sl.k !== "arm2");
      });
      var lines = slots.map(function (sl) {
        var pk = pickOf(m, sl.k), p = pk && S.byId[pk.id], txt = "—", flag = false;
        if (covered(mdl, sl.k)) txt = covered(mdl, sl.k);
        else if (p) {
          var as = asFor(p, sl, mirOf(mdl, sl.k)); txt = as ? as.name : p.name;
          var inst = layout(m).filter(function (x) { return x.slot === sl.k; })[0];
          if (inst && (!inst.W || inst.nofit)) { flag = true; txt += " · " + inst.note; }
          else if (inst && nearFit(as)) { flag = true; txt += " · " + nearFit(as); }
        }
        var lab = sl.side || sl.lab;
        return '<div class="s' + (flag ? " flag" : "") + '">' + (lab ? '<span class="lab">' + lab + "</span>" : "") + "<b>" + esc(txt) + "</b></div>";
      }).join("");
      html += '<div class="step' + (si === S.step ? " on" : "") + '" data-i="' + si + '" tabindex="0"><div class="t">' + (si + 1) + ". " + esc(st.label) + "</div>" + lines + "</div>";
    });
    $("steps").innerHTML = html;
  }
  function renderModels() {
    if (S.models.length < 2) { $("models").innerHTML = ""; return; }
    var h = S.models.map(function (_m, i) { return '<button class="mtab' + (i === S.cur ? " on" : "") + '" data-m="' + i + '">Model ' + (i + 1) + "</button>"; }).join("");
    h += '<label class="same"><input type="checkbox" id="samechk"' + (S.same ? " checked" : "") + '> Same part for every model</label>';
    $("models").innerHTML = h;
  }
  function uniq(a) { return a.filter(function (v, i) { return v && a.indexOf(v) === i; }).sort(); }
  function renderPicker() {
    var st = STEPS[S.step], sl = SLOT[S.slot];
    $("ptitle").textContent = st.label;
    $("slotseg").innerHTML = st.slots.length > 1 ? st.slots.map(function (x) {
      return '<button data-s="' + x.k + '" class="' + (x.k === S.slot ? "on" : "") + '">' + (x.tab || (x.side === "R" ? "Right" : "Left")) + "</button>";
    }).join("") : "";
    var all = candidates(sl), nhid = candidates(sl, true).length - candidates(sl).length;
    if (S.showHidden) nhid = candidates(sl, true).filter(function (p) { return hiddenBy(p); }).length;
    var mk = $("fmaker").value, kt = $("fkit").value, q = $("fq").value.trim().toLowerCase();
    var makers = uniq(all.map(function (p) { return p.maker; }));
    if (makers.indexOf(mk) < 0) mk = "";          // a maker with nothing in this step: show everything
    $("fmaker").innerHTML = '<option value="">All makers</option>' + makers.map(function (x) { return '<option' + (x === mk ? " selected" : "") + ">" + esc(x) + "</option>"; }).join("");
    var kits = uniq(all.filter(function (p) { return !mk || p.maker === mk; }).map(function (p) { return p.kit; }));
    if (kits.indexOf(kt) < 0) kt = "";
    $("fkit").innerHTML = '<option value="">All kits</option>' + kits.map(function (x) { return '<option' + (x === kt ? " selected" : "") + ">" + esc(x) + "</option>"; }).join("");
    var list = all.filter(function (p) {
      return (!mk || p.maker === mk) && (!kt || p.kit === kt) && (!q || (p.name + " " + p.orig).toLowerCase().indexOf(q) >= 0);
    });
    var mdl = S.models[S.cur] || {}, hk = hostKey(mdl, sl);
    var host = hk && layout(S.cur).filter(function (x) { return x.slot === hk; })[0];
    var note = "";
    if (sl.k === "base") note = pickOf(S.cur, "legs") ? "" : "The legs you pick next stand on it.";
    else if (covered(mdl, sl.k)) note = /two-handed weapon$/.test(covered(mdl, sl.k)) ? HELD_NOTE : COVERED_NOTE[sl.k];
    else if (sl.k === "arm2" && (mdl.armR || mdl.armL)) note = "A two-handed piece has both arms and its weapon: picking one replaces the arms.";
    else if ((sl.k === "armR" || sl.k === "armL") && mdl.arm2) note = "Picking an arm replaces the two-handed piece.";
    else if (hk && !pickOf(S.cur, hk)) note = "Pick " + STEPS[SLOT[hk].step].label.toLowerCase() + " first to see these in place.";
    else if (st.key === "wings") note = host && host.W && socketsOf(host)[JOINTS.Wings.adaptor[sl.sock]]
      ? "Each wing brings its connector onto the pack's " + JOINTS.Wings.adaptor[sl.sock] + " and hangs from it."
      : "This back has no " + JOINTS.Wings.adaptor[sl.sock] + ": only packs with wing mounts take wings.";
    else if (needs(sl.k)) note = needs(sl.k);
    else if (st.key === "holsters") note = "Each holster or sheath hangs from that side's hip plate; the right ones are mirror images.";
    else if (st.key === "tabard") note = "Tabards hang from the buckle, so they follow its turn and tilt.";
    else if (st.key === "chestEq") note = "The right piece is the mirror image of the left one.";
    else if (st.key === "neckGuard") note = "These torsos come without a back collar: pick a guard, or the Collar for the original look.";
    else if (host && host.W && sl.sock && !socketsOf(host)[sl.sock] && !spec({type: st.types[0]}).spans)
      note = host.part.anchored ? "These " + STEPS[SLOT[hk].step].label.toLowerCase() + " have no " + sl.sock + ": Blender will leave the part beside the model for you to place."
                                : "No " + sl.sock + " saved for these " + STEPS[SLOT[hk].step].label.toLowerCase() + " yet: Blender will find it.";
    $("pnote").textContent = note;
    $("pcount").textContent = list.length + " of " + all.length + (nhid ? " · " + nhid + " hidden" : "");
    $("showhid").checked = S.showHidden;
    $("mirror2wrap").hidden = !mirrorable(sl); $("mirror2").checked = mirOf(S.models[S.cur], sl.k);
    var chosen = pickOf(S.cur, S.slot);
    var html = list.slice(0, 400).map(function (p) {
      var as = asFor(p, sl, mirOf(S.models[S.cur], sl.k));
      var tag = as.v != null ? (as.data.mirror ? "mirrored" : "maker's left copy") : as.mirror ? "mirrored" : sl.k === "arm2" ? p.kit + " · " + p.type.replace("Two-Handed ", "") : p.type === st.types[0] ? p.kit : p.type;
      var fitName = spec(p).spans ? (as.mirror ? "Shoulder L" : "Shoulder R") : sl.sock;
      var nofit = sl.k === "legs" ? !(as.data.fits["Waist"] || as.data.fits["Flat Waist"]) : fitName ? !fitMatrix(as, fitName) : false;
      if (nofit) tag = "no fit yet";
      var hid = hiddenBy(p);
      return '<div class="card' + (chosen && chosen.id === p.id ? " on" : "") + (hid ? " hid" : "") + '" tabindex="0" data-id="' + p.id + '" title="' + esc(p.path) + '">' +
        (S.showHidden ? '<button class="hide" data-hide="' + p.id + '" title="' + (hid ? (hid === "hidden" ? "Bring this part back" : esc("Hidden by " + hid + " in _hidden.txt")) : "Leave this part out of the builder (nothing is deleted)") + '">' + (hid ? "Unhide" : "Hide") + "</button>" : "") +
        '<div class="img">' + (p.prev ? '<img alt="" data-t="' + p.id + '">' : '<span class="tag">no preview</span>') + "</div>" +
        '<div class="nm">' + esc(as.name.replace(/^[^-]+ - /, "")) + '</div><div class="tag' + (nofit ? " flag" : "") + '">' + esc(tag) + "</div></div>";
    }).join("");
    if (!list.length) html = '<div class="empty">No parts here' + (all.length ? " match the filters." : " fit this slot.") + "</div>";
    if (list.length > 400) html += '<div class="empty">Showing 400 of ' + list.length + ": narrow it with the filters.</div>";
    $("cards").innerHTML = html;
    thumbQ = [];
    observe();
  }
  var io = null;
  function observe() {
    if (!io) io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); thumb(e.target.getAttribute("data-t"), e.target); } });
    }, {root: $("cards"), rootMargin: "200px"});
    document.querySelectorAll("#cards img[data-t]").forEach(function (im) { io.observe(im); });
  }
  function renderAll() { renderSteps(); renderModels(); renderPicker(); redraw(); updateSend(); }
  function updateSend() {
    var n = S.models.filter(function (m) { return m.torso; }).length;
    $("sendbtn").disabled = !n;
    $("sendbtn").textContent = SHARE ? (n > 1 ? "Send " + n + " models for printing" : "Send for printing") : n > 1 ? "Send " + n + " models to Blender" : "Send to Blender";
  }

  // ------------------------------------------------------------------ choosing
  function goSlot(k) {
    if (SLOT[k].step !== S.step) $("fq").value = "";   // a new step starts with no search
    S.slot = k; S.step = SLOT[k].step; S.hover = null; renderAll();
  }
  function skippable(k) {       // nothing can go in this slot on the current model
    var sl = SLOT[k], mdl = S.models[S.cur] || {}, hk = hostKey(mdl, sl);
    if (k === "arm2" && (mdl.armR || mdl.armL)) return true;               // arms picked: no two-handed piece
    if ((k === "armR" || k === "armL") && mdl.arm2) return true;           // a two-handed piece: no single arms
    if (covered(mdl, k)) return true;
    if (hk && hk !== "torso" && hk !== "legs" && !mdl[hk]) return true;
    if (needs(k)) return true;                // plates, buckle, trophy spots: only on legs that have them
    if (k === "wingR" || k === "wingL") {     // wings only on a back with a Wing Mount on that side
      var pk = layout(S.cur).filter(function (x) { return x.slot === "pack"; })[0];
      if (!pk || !pk.W || !socketsOf(pk)[JOINTS.Wings.adaptor[sl.sock]]) return true;
    }
    if (k === "handR" || k === "handL") {     // an arm with its weapon built in has no hand to fill
      var arm = layout(S.cur).filter(function (x) { return x.slot === hk; })[0];
      if (arm && arm.W && arm.part.anchored && !socketsOf(arm)[sl.sock]) return true;
    }
    return false;
  }
  function needs(k) {           // the slot's spot is missing on these legs ("" when the legs have it, or aren't placed yet)
    var sl = SLOT[k], need = sl.need || STEPS[sl.step].need;
    if (!need || (sl.host !== "legs" && sl.host !== "torso")) return "";
    var h = layout(S.cur).filter(function (x) { return x.slot === sl.host; })[0];
    if (!h || !h.W || socketsOf(h)[sl.sock]) return "";
    return sl.host === "legs" ? "These legs have no " + need + " yet (so far: Mar Fil Assault, Intercessor and Techmarine legs, and Turtle Ninja legs)."
                              : "This torso has no " + need + " (" + (STEPS[sl.step].who || "only the Old Style Space Knight MK8 torsos have them") + ").";
  }
  function nextSlot() {
    // picking model by model: the same slot on the next model first
    if (!S.same && S.models.length > 1 && S.cur < S.models.length - 1) { S.cur++; S.hover = null; renderAll(); return; }
    if (!S.same && S.models.length > 1) S.cur = 0;
    var i = PICK.indexOf(S.slot);
    for (var j = i + 1; j < PICK.length; j++) {
      if (skippable(PICK[j])) continue;
      return goSlot(PICK[j]);
    }
    S.hover = null; renderAll();
    status("Squad complete: Send to Blender when you're ready.");
  }
  function setPick(k, pick) {
    var targets = S.same ? S.models.map(function (_m, i) { return i; }) : [S.cur];
    targets.forEach(function (i) {
      if (pick) S.models[i][k] = pick; else delete S.models[i][k];
      if (pick && k === "arm2") { delete S.models[i].armR; delete S.models[i].armL; }    // both arms or one piece, not both
      if (pick && (k === "armR" || k === "armL")) delete S.models[i].arm2;
    });
  }
  function prune() {             // picks with nowhere to go on these models (left over after a torso, legs or arms swap, or
    var gone = [];               // from another armour) are dropped, so only parts that fit get sent
    S.models.forEach(function (m, i) {
      var again = true;
      while (again) {            // dropping a host can strand what hangs from it: repeat until nothing changes
        again = false;
        layout(i).forEach(function (x) {
          if (!m[x.slot] || x.slot === "torso" || x.slot === "legs" || x.slot === "base") {
            if (m[x.slot] && x.slot !== "base" && !armourFits(x.part)) { gone.push(x.part.name); delete m[x.slot]; again = true; }
            return;
          }
          if (x.nospot || !armourFits(x.part)) { gone.push(x.part.name); delete m[x.slot]; again = true; }
        });
      }
    });
    return gone.filter(function (n, j) { return gone.indexOf(n) === j; });
  }
  function choose(id) {          // a click picks; Next moves on, so you can try parts in place first
    setPick(S.slot, {id: id});
    var gone = prune();
    status(gone.length ? "Taken off (no spot for them now): " + gone.join(", ") : "");
    renderAll();
  }
  function setArmour(a) {
    if (ARMOURS.indexOf(a) < 0 || a === S.armour) return;
    S.armour = a; $("armour").value = a;
    var gone = prune();
    status(gone.length ? "Taken off (not " + a + "): " + gone.join(", ") : "");
    renderAll();
  }

  // ------------------------------------------------------------------ sending to Blender
  function requestsFor() {
    var out = [], stamp = Date.now();
    S.models.forEach(function (m, i) {
      if (!m.torso) return;
      var id = "squad-" + stamp + "-" + (i + 1);
      var placed = layout(i);
      ORDER.forEach(function (k) {
        var pk = m[k];
        if (!pk) return;
        var p = S.byId[pk.id];
        var inst = placed.filter(function (x) { return x.slot === k; })[0];
        if (!p || !inst || inst.covered || inst.nospot) return;      // nowhere to put it: not sent
        var sl = SLOT[k];
        var req = {schemaVersion: 1, path: S.libPath.replace(/[\\\/]+$/, "") + "\\" + p.path, name: p.name, title: p.name,
          category: p.type, tags: [], itemId: "", sentAt: new Date().toISOString(), model: id};
        if (k === "torso") req.at = [-i * SPACING, 0, 0];
        else if (k === "legs") { if (inst.sock) req.socket = inst.sock; }
        else req.socket = spec(p).spans ? (mirOf(m, k) ? "Shoulder L" : "Shoulder R") : sl.sock;   // mirrored two-handed: TIOW Inbox 1.17.11 brings its mirror image
        if (mirOf(m, k)) req.mirror = true;            // TIOW Inbox 1.17.11: comes in as its mirror image
        out.push(req);
      });
    });
    return out;
  }
  function send() {
    var reqs = requestsFor();
    if (!reqs.length) return;
    var nm = S.models.filter(function (m) { return m.torso; }).length, ms = nm + " model" + (nm > 1 ? "s" : "");
    if (SHARE) {                  // the server checks every part against the index and saves them for Blender on the owner's PC
      status("Sending…");
      return fetch("send", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({requests: reqs})})
        .then(function (r) { return r.ok ? r.json() : r.text().then(function (t) { throw new Error(t || ("error " + r.status)); }); })
        .then(function (j) { status("Sent " + j.parts + " parts for " + ms + ". They're saved for printing: you can close the page."); })
        .catch(function (e) { status("Couldn't send: " + e.message); });
    }
    var n = 0, stamp = Date.now();
    function write(req, i) {
      var name = "sb-" + stamp + "-" + String(i).padStart(3, "0") + ".json", body = JSON.stringify(req);
      if (!S.inbHandle) { S.sentLog.push({name: name, req: req}); return Promise.resolve(); }
      return S.inbHandle.getFileHandle(name, {create: true}).then(function (fh) { return fh.createWritable(); })
        .then(function (w) { return w.write(body).then(function () { return w.close(); }); });
    }
    var chain = Promise.resolve();
    reqs.forEach(function (r, i) { chain = chain.then(function () { return write(r, i).then(function () { n++; }); }); });
    chain.then(function () {
      var models = S.models.filter(function (m) { return m.torso; }).length;
      status(window.SB_DEMO ? "Demo: " + n + " parts for " + models + " model" + (models > 1 ? "s" : "") + " would go to Blender now, each on its own model."
        : "Sent " + n + " parts for " + models + " model" + (models > 1 ? "s" : "") + (S.inbHandle ? ": Blender builds them now." : " (test mode: nothing written)."));
    }).catch(function (e) { status("Could not write to the library's _builder\\inbox: " + e.message + ". Choose the library again (Folders…)."); });
  }

  // ------------------------------------------------------------------ folders
  function setupUI(show) { $("setup").hidden = !show; $("libpath").value = S.libPath; $("adaptorn").value = S.adaptor; }
  function pickLibrary() {
    return window.showDirectoryPicker({id: "kblibrary", mode: "readwrite"}).then(function (h) {
      S.libHandle = h; idbSet("lib", h);
      return loadIndex().then(openInbox).then(function () { $("libok").innerHTML = '<span class="ok">' + S.parts.length + " parts</span>"; });
    }).catch(function (e) { $("libok").innerHTML = '<span class="err">' + esc(e.name === "NotFoundError" ? "No _builder index in that folder: run Prepare Squad Builder.bat first." : e.message) + "</span>"; });
  }
  // Parts go to Blender through the library's own _builder\inbox: browsers won't let a page
  // write into AppData, where TIOW's inbox is. TIOW Inbox 1.17.1 watches both.
  function openInbox() {
    return S.libHandle.getDirectoryHandle("_builder").then(function (b) { return b.getDirectoryHandle("inbox", {create: true}); })
      .then(function (h) { S.inbHandle = h; listening(); })
      .catch(function (e) { S.inbHandle = null; $("inbtxt").textContent = "Can't write to the library: " + e.message; });
  }
  var listenTimer = null;
  function listening() {     // TIOW Inbox touches .listening every few seconds while Blender is open
    if (listenTimer) clearTimeout(listenTimer);
    if (!S.inbHandle) return;
    S.inbHandle.getFileHandle(".listening").then(function (fh) { return fh.getFile(); })
      .then(function (f) { return Date.now() - f.lastModified < 15000; }).catch(function () { return false; })
      .then(function (on) {
        $("inbdot").classList.toggle("on", on);
        $("inbtxt").textContent = on ? "Blender listening" : "Blender not listening (open Blender with TIOW Inbox 1.17.1)";
        listenTimer = setTimeout(listening, 4000);
      });
  }
  function reconnect() {     // the browser forgets permission between visits: one click to grant it again
    return idbGet("lib").then(function (h) {
      if (!h) return false;
      return h.requestPermission({mode: "readwrite"}).then(function (p) {
        if (p !== "granted") return false;
        S.libHandle = h;
        return loadIndex().then(openInbox).then(function () { return !!S.parts.length; });
      });
    }).catch(function () { return false; });
  }

  // ------------------------------------------------------------------ Adjust: move or turn a placed part, save it as its fit
  // A part sits at  socket x gap x fit.  Adjust changes the fit: the handle sits on the socket, the part follows it, and
  // Save writes the new fit into the part's sockets file (marked "exact", so Blender places it as left here, without
  // rocking or settling) and adds a line to _builder/corrections.jsonl. That log is replayed over the index when the
  // page loads, so a correction shows here before Prepare is run again, and it records what needed correcting.
  var CORR = "corrections.jsonl";
  var tc = null, pivot = null, ray = null;
  S.adj = {on: false, sel: null, pending: null, dragging: false, log: []};

  /* A sockets file is read and written without touching what isn't changed: numbers and strings keep their exact text. */
  function ljParse(text) {
    var i = 0, n = text.length;
    function ws() { while (i < n && " \t\r\n".indexOf(text[i]) >= 0) i++; }
    function str() { var a = i; i++; while (i < n && text[i] !== '"') i += text[i] === "\\" ? 2 : 1; i++; return text.slice(a, i); }
    function val() {
      ws();
      var c = text[i];
      if (c === "{") {
        var o = []; i++; ws();
        if (text[i] === "}") { i++; return {o: o}; }
        for (;;) { ws(); var k = str(); ws(); i++; var v = val(); o.push([k, v]); ws(); if (text[i] === ",") { i++; continue; } i++; return {o: o}; }
      }
      if (c === "[") {
        var a = []; i++; ws();
        if (text[i] === "]") { i++; return {a: a}; }
        for (;;) { a.push(val()); ws(); if (text[i] === ",") { i++; continue; } i++; return {a: a}; }
      }
      if (c === '"') return {r: str()};
      var s = i; while (i < n && ",]} \t\r\n".indexOf(text[i]) < 0) i++;
      return {r: text.slice(s, i)};
    }
    var root = val(); ws();
    if (i < n || !root.o) throw new Error("not a sockets file");
    return root;
  }
  function ljText(node, nl) {
    function out(v, d) {
      var pad = nl + new Array(d + 2).join(" ");
      if (v.o) return v.o.length ? "{" + v.o.map(function (kv) { return pad + kv[0] + ": " + out(kv[1], d + 1); }).join(",") + nl + new Array(d + 1).join(" ") + "}" : "{}";
      if (v.a) return v.a.length ? "[" + v.a.map(function (x) { return pad + out(x, d + 1); }).join(",") + nl + new Array(d + 1).join(" ") + "]" : "[]";
      return v.r;
    }
    return out(node, 0);
  }
  function ljGet(node, key) { var kv = (node.o || []).filter(function (x) { return JSON.parse(x[0]) === key; })[0]; return kv ? kv[1] : null; }
  function ljSet(node, key, v) { var kv = node.o.filter(function (x) { return JSON.parse(x[0]) === key; })[0]; if (kv) kv[1] = v; else node.o.push([JSON.stringify(key), v]); return v; }
  function pyFloat(x) {                // a number as Python's json writes a float, so the file reads the same from both
    x = Math.round(x * 1e9) / 1e9 + 0;
    if (!isFinite(x)) return "0.0";
    if (Number.isInteger(x)) return x.toFixed(1);
    if (Math.abs(x) >= 1e-4) return String(x);
    var e = x.toExponential().split("e"), k = +e[1];
    return e[0] + "e" + (k < 0 ? "-" : "+") + (Math.abs(k) < 10 ? "0" : "") + Math.abs(k);
  }
  function lj16(a) { return {a: a.map(function (x) { return {r: pyFloat(x)}; })}; }
  function sidecarPath(p) { return p.path.replace(/\.stl$/i, "") + ".sockets.json"; }
  function handleFor(rel, create) {
    var parts = rel.split(/[\\\/]/), d = Promise.resolve(S.libHandle);
    parts.slice(0, -1).forEach(function (q) { d = d.then(function (h) { return h.getDirectoryHandle(q, {create: !!create}); }); });
    return d.then(function (h) { return h.getFileHandle(parts[parts.length - 1], {create: !!create}); });
  }
  function writeText(rel, text) {
    return handleFor(rel, true).then(function (fh) { return fh.createWritable(); }).then(function (w) { return w.write(text).then(function () { return w.close(); }); });
  }
  /* the fit and "exact" written into a sockets file's text (v: the maker's-copy entry, or null for the part itself) */
  function sidecarWithFit(text, p, v, sock, fit16) {
    var bom = text.charCodeAt(0) === 0xFEFF ? "﻿" : "", body = bom ? text.slice(1) : text;
    var nl = body.indexOf("\r\n") >= 0 ? "\r\n" : "\n", end = /\n$/.test(body) ? nl : "";
    var root = body.trim() ? ljParse(body) : {o: [['"schemaVersion"', {r: "1"}], ['"part"', {r: JSON.stringify(p.name)}]]};
    var sub = root;
    if (v != null) {
      var vs = ljGet(root, "variants"), ve = vs && vs.a && vs.a[v];
      if (!ve || !ve.o) throw new Error("the sockets file has no copy " + v);
      sub = ljGet(ve, "sidecar") || ljSet(ve, "sidecar", {o: []});
    }
    var fits = ljGet(sub, "fits") || ljSet(sub, "fits", {o: []});
    var key = (fits.o.filter(function (kv) { return canon(JSON.parse(kv[0])) === sock; })[0] || [JSON.stringify(sock)])[0];
    ljSet(fits, JSON.parse(key), lj16(fit16));
    var ex = ljGet(sub, "exact") || ljSet(sub, "exact", {a: []});
    if (!ex.a.some(function (x) { return x.r === key; })) ex.a.push({r: key});
    return bom + ljText(root, nl) + end;
  }

  function near16(a, b) { if (!a || !b || a.length !== 16) return false; for (var i = 0; i < 16; i++) if (Math.abs(a[i] - b[i]) > 1e-6) return false; return true; }
  function dataFor(p, v) { return v == null ? p : (p.variants || []).filter(function (x) { return x.i === v; })[0]; }
  function applyCorrection(c) {       // onto the index in memory; false if the index has moved on since it was made
    var p = S.parts.filter(function (x) { return x.path === c.part; })[0], d = p && dataFor(p, c.v);
    if (!d) return false;
    var cur = d.fits && d.fits[c.sock];
    if (c.before && !near16(cur, c.before) && !near16(cur, c.after)) return false;
    if (!c.before && cur && !near16(cur, c.after)) return false;          // a first fit: not over one the part has gained since
    d.fits = d.fits || {}; d.fits[c.sock] = c.after.slice();
    if ((d.exact || []).indexOf(c.sock) < 0) d.exact = (d.exact || []).concat([c.sock]);
    return true;
  }
  function replayCorrections(text) {
    S.adj.log = text.split(/\r?\n/).filter(function (l) { return l.trim(); }).map(function (l) { try { return JSON.parse(l); } catch (e) { return null; } }).filter(Boolean);
    S.adj.log.forEach(applyCorrection);
  }

  function adjInst() {                 // the selected part as it is placed right now
    var s = S.adj.sel; if (!s) return null;
    return layout(s.i).filter(function (x) { return x.slot === s.slot && x.W && x.Sw; })[0] || null;
  }
  function adjDelta() {                // how far the try-out is from the stored fit: [mm, degrees]
    var pe = S.adj.pending; if (!pe) return [0, 0];
    var E = pe.F.clone().multiply(pe.F0.clone().invert()), t = new THREE.Vector3().setFromMatrixPosition(E);
    var q = new THREE.Quaternion().setFromRotationMatrix(E);
    return [t.length(), 2 * Math.acos(Math.min(1, Math.abs(q.w))) * 180 / Math.PI];
  }
  function adjPanel() {
    var box = $("adj"), s = S.adj.sel;
    $("adjbtn").classList.toggle("on", S.adj.on);
    box.hidden = !S.adj.on;
    if (!S.adj.on) return;
    var inst = adjInst(), d = adjDelta();
    $("adjname").textContent = !inst ? "Click a part in the view" : s.inv ? "Torso on the legs (saved as " + inst.as.name + " on " + inst.asock + ")" : inst.as.name + " on " + inst.asock;
    ["joint", "middle"].forEach(function (m) { $("adjat" + m).classList.toggle("on", (S.adj.at || "joint") === m); $("adjat" + m).disabled = !inst; });
    $("adjdelta").textContent = inst ? (S.adj.pending ? "moved " + d[0].toFixed(2) + " mm, turned " + d[1].toFixed(1) + "°" : "as saved") : "";
    $("adjsave").disabled = $("adjreset").disabled = !S.adj.pending;
    ["move", "turn"].forEach(function (m) { $("adj" + m).classList.toggle("on", S.adj.mode === m); $("adj" + m).disabled = !inst; });
    $("adjsnap").disabled = $("adjseat").disabled = $("adjaround").disabled = !inst || !!s.inv;
    $("adjlock").classList.toggle("on", S.adj.lock !== false); $("adjlock").textContent = S.adj.lock !== false ? "View locked" : "View free"; $("adjsnap").classList.toggle("on", !!S.adj.snap);
  }
  /* While a part is being adjusted the view holds still: a drag that misses the handle must not spin the camera.
     Right-drag (two fingers on a touch screen) still turns the view and the wheel (pinch) still zooms. */
  function adjLock() {
    var lock = !!(S.adj.on && S.adj.sel && S.adj.lock !== false);
    controls.mouseButtons = lock ? {LEFT: -1, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.ROTATE} : {LEFT: THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.PAN};
    controls.touches = lock ? {ONE: -1, TWO: THREE.TOUCH.DOLLY_ROTATE} : {ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_PAN};
    controls.enableDamping = !lock;             // no coasting on after the view is locked
    return lock;
  }
  function adjShown() { var s = S.adj.sel; return s ? s.show || s.slot : null; }     // the part the handle is drawn for
  function adjSync() {                 // put the handle on the selected part: at its joint, or in its own middle
    var inst = adjInst(), s = S.adj.sel;
    if (!tc) return;
    adjLock();
    if (!S.adj.on || !inst) { tc.detach(); tc.visible = false; adjPanel(); return; }
    var pe = S.adj.pending, L = pe && pe.id === inst.part.id && pe.sock === inst.asock ? pe.F.clone().multiply(pe.F0.clone().invert()) : new THREE.Matrix4();
    // D: how the fit has moved, in the world. U: what the handle shows (the other way round when the torso is the one being turned)
    var D = inst.Sw.clone().multiply(L).multiply(inst.Sw.clone().invert()), U = s.inv ? D.clone().invert() : D;
    var P = U.clone().multiply(inst.Sw);
    if (S.adj.at === "middle") {
      var m = adjMeshes().filter(function (o) { return o.parent.userData.i === s.i && o.parent.userData.slot === adjShown(); })[0];
      if (m) { m.geometry.computeBoundingBox(); P.setPosition(m.geometry.boundingBox.getCenter(new THREE.Vector3()).applyMatrix4(m.matrixWorld)); }
    }
    S.adj.Sw0 = inst.Sw.clone(); S.adj.P0 = U.clone().invert().multiply(P);
    P.decompose(pivot.position, pivot.quaternion, pivot.scale);
    pivot.scale.set(1, 1, 1); pivot.updateMatrixWorld(true);
    tc.attach(pivot); tc.visible = true; tc.setMode(S.adj.mode === "turn" ? "rotate" : "translate");
    adjPanel();
  }
  function adjSelect(i, slot) {
    var old = S.adj.sel;
    // everything hangs off the torso, so turning the torso is saved as the legs' fit, the other way round, about the waist
    S.adj.sel = slot === "torso" ? {i: i, slot: "legs", inv: true, show: "torso"} : {i: i, slot: slot};
    var inst = adjInst();
    if (!inst) { S.adj.sel = old; status(slot === "torso" ? "Pick legs first: the torso is adjusted where it meets them." : "That part has no socket fit to adjust (a part brought along)."); return; }
    var pe = S.adj.pending;
    if (pe && !(pe.id === inst.part.id && pe.v === inst.as.v && pe.mirror === !!inst.as.mirror && pe.sock === inst.asock)) {
      S.adj.pending = null; status("The adjustment you hadn't saved was dropped."); redraw();
    }
    adjSync();
  }
  function adjChanged() {              // the handle moved: the part's fit, in the socket's frame, follows it
    var inst = adjInst(); if (!inst) return;
    pivot.updateMatrix();
    var F0 = S.adj.pending ? S.adj.pending.F0 : (fitMatrix(inst.as, inst.asock, true) || (inst.dropF && inst.dropF.clone()));
    if (!F0) return;
    var first = S.adj.pending ? S.adj.pending.first : !fitMatrix(inst.as, inst.asock, true);
    var U = pivot.matrix.clone().multiply(S.adj.P0.clone().invert()), D = S.adj.sel.inv ? U.invert() : U;
    var L = S.adj.Sw0.clone().invert().multiply(D).multiply(S.adj.Sw0);
    S.adj.pending = {id: inst.part.id, v: inst.as.v, mirror: !!inst.as.mirror, sock: inst.asock, F0: F0, F: L.multiply(F0), first: first};
    redraw(); adjPanel();
  }
  function adjReset() { S.adj.pending = null; redraw(); adjSync(); status("Back to the saved fit."); }
  function adjAround() {               // on the wrong way round: half a turn about the joint's own axis (the socket's Z), through the part's middle
    var inst = adjInst(), s = S.adj.sel; if (!inst || s.inv) return;
    var F0 = S.adj.pending ? S.adj.pending.F0 : (fitMatrix(inst.as, inst.asock, true) || (inst.dropF && inst.dropF.clone()));
    if (!F0) return;
    var first = S.adj.pending ? S.adj.pending.first : !fitMatrix(inst.as, inst.asock, true);
    var F = S.adj.pending ? S.adj.pending.F : F0, c = new THREE.Vector3(), mine = adjMeshes().filter(isSel)[0];
    if (mine) { mine.geometry.computeBoundingBox(); mine.geometry.boundingBox.getCenter(c).applyMatrix4(mine.matrixWorld).applyMatrix4(inst.Sw.clone().invert()); }
    var T = new THREE.Matrix4().makeTranslation(c.x, c.y, 0).multiply(new THREE.Matrix4().makeRotationZ(Math.PI)).multiply(new THREE.Matrix4().makeTranslation(-c.x, -c.y, 0));
    S.adj.pending = {id: inst.part.id, v: inst.as.v, mirror: !!inst.as.mirror, sock: inst.asock, F0: F0, F: T.multiply(F), first: first};
    redraw(); adjSync(); status("Turned the other way round: Save fit to keep it.");
  }
  function adjSave() {
    var pe = S.adj.pending, inst = adjInst();
    if (!pe || !inst) return;
    var p = inst.part, d = adjDelta();
    // a part shown mirrored has no fit of its own: the fit it mirrors is the one saved, so both sides move together
    var sock = pe.mirror ? swapSide(pe.sock) : pe.sock;
    var F = pe.mirror ? MX.clone().multiply(pe.F).multiply(MX) : pe.F, F0 = pe.mirror ? MX.clone().multiply(pe.F0).multiply(MX) : pe.F0;
    var c = {at: new Date().toISOString(), by: "page", part: p.path, name: inst.as.name, v: pe.v, sock: sock,
      host: inst.host && inst.host.part ? inst.host.part.path : null, before: pe.first ? null : flat(F0), after: flat(F), mm: +d[0].toFixed(3), deg: +d[1].toFixed(2)};
    var rel = sidecarPath(p);
    var done = function (where) {
      applyCorrection(c); S.adj.log.push(c); S.adj.pending = null;
      redraw(); adjSync();
      status("Saved: " + inst.as.name + " on " + sock + " (" + c.mm.toFixed(2) + " mm, " + c.deg.toFixed(1) + "°)" + where);
    };
    if (SHARE) {                 // the PC writes the sockets file and the log, for the owner's sign-in only
      return fetch("correct", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(c)}).then(function (r) {
        if (r.ok) { done(", saved to the library on the PC. Blender will place it the same way."); return c; }
        if (r.status === 403) { done(" for this visit only: saving fits needs the owner's sign-in."); return c; }
        return r.text().then(function (t) { status("Couldn't save the fit: " + (t || "error " + r.status)); });
      }).catch(function (e) { status("Couldn't save the fit: " + e.message); });
    }
    if (!S.libHandle) { done(" for this visit only (no library folder connected)."); return Promise.resolve(c); }
    return handleFor(rel, false).then(function (fh) { return fh.getFile(); }).then(function (f) { return f.text(); }, function () { return ""; })
      .then(function (text) { return writeText(rel, sidecarWithFit(text, p, pe.v, sock, c.after)); })
      .then(function () { return handleFor(BDIR() + CORR, false).then(function (fh) { return fh.getFile(); }).then(function (f) { return f.text(); }, function () { return ""; }); })
      .then(function (log) { return writeText(BDIR() + CORR, log + (log && !/\n$/.test(log) ? "\n" : "") + JSON.stringify(c) + "\n"); })
      .then(function () { done(". Blender will place it the same way."); return c; })
      .catch(function (e) { status("Couldn't save the fit: " + e.message + ". Choose the library again (Folders…)."); });
  }
  /* Snap: click a spot on the part, then the spot on the model it should meet: the part moves so the two touch.
     Seat: slide the part straight onto what it hangs from until they touch (0.1 mm in). Both work on the light preview
     meshes, so they are quick and good to about 0.15 mm: a rough fit to finish with the handle. */
  function adjMeshes() {
    var out = []; groups.model.children.forEach(function (g) { g.children.forEach(function (o) { if (o.isMesh) { o.updateMatrixWorld(true); out.push(o); } }); });
    return out;
  }
  function isSel(o) { var s = S.adj.sel, u = o.parent.userData; return !!s && u.i === s.i && u.slot === s.slot; }      // the part whose fit changes
  function adjNudge(v) { pivot.position.add(v); adjChanged(); adjSync(); }
  function adjSnap() {
    if (!adjInst()) return;
    S.adj.snap = {p1: null}; status("Snap: click a spot on the part…"); adjPanel();
  }
  function adjSnapClick(hit) {
    var sn = S.adj.snap;
    if (!sn.p1) {
      if (!isSel(hit.object)) { status("Snap: click a spot on the selected part first."); return; }
      sn.p1 = hit.point.clone(); status("Snap: now click where that spot should go."); return;
    }
    if (isSel(hit.object)) { status("Snap: click the spot on the model it should meet (not the part itself)."); return; }
    S.adj.snap = null; adjNudge(hit.point.clone().sub(sn.p1)); status("Snapped. Drag the handle to finish, then Save fit.");
  }
  function adjSeat() {
    var inst = adjInst(), s = S.adj.sel; if (!inst) return;
    var all = adjMeshes(), mine = all.filter(isSel)[0];
    var others = all.filter(function (o) { return o.parent.userData.i === s.i && !isSel(o) && (!inst.host || o.parent.userData.slot === inst.host.slot); });
    if (!mine || !others.length) { status("Nothing to seat it on yet."); return; }
    var DS = new THREE.MeshBasicMaterial({side: THREE.DoubleSide});
    function copy(o) { var m = new THREE.Mesh(o.geometry, DS); m.matrixAutoUpdate = false; m.matrix.copy(o.matrix); m.matrixWorld.copy(o.matrixWorld); return m; }
    function verts(o, n) {
      var a = o.geometry.attributes.position.array, step = Math.max(1, Math.floor(a.length / 3 / n)), out = [];
      for (var i = 0; i < a.length; i += 3 * step) out.push(new THREE.Vector3(a[i], a[i + 1], a[i + 2]).applyMatrix4(o.matrixWorld));
      return out;
    }
    var P = verts(mine, 500), c = new THREE.Vector3(); P.forEach(function (v) { c.add(v); }); c.multiplyScalar(1 / P.length);
    var H = []; others.forEach(function (o) { H = H.concat(verts(o, 3000)); });
    var best = null, bd = Infinity; H.forEach(function (u) { var d2 = u.distanceToSquared(c); if (d2 < bd) { bd = d2; best = u; } });
    var d = best.clone().sub(c); if (d.length() < 1e-6) { status("Can't tell which way to seat it."); return; }
    d.normalize();
    var B = 0; P.forEach(function (v) { B = Math.max(B, v.distanceTo(c)); }); B *= 2;
    var tmin = Infinity, rc = new THREE.Raycaster(), tg = others.map(copy), me = [copy(mine)], back = d.clone().multiplyScalar(-B), nd = d.clone().negate();
    rc.far = 3 * B + 30;
    P.forEach(function (v) { rc.set(v.clone().add(back), d); var h = rc.intersectObjects(tg, false)[0]; if (h && h.distance < tmin) tmin = h.distance; });
    H.forEach(function (u) {                      // the host's own points against the part, for bits that poke between the part's points
      if (u.distanceTo(c) > 1.5 * B) return;
      rc.set(u.clone().sub(back), nd); var h = rc.intersectObjects(me, false)[0]; if (h && h.distance < tmin) tmin = h.distance;
    });
    if (!isFinite(tmin)) { status("Nothing to seat it on in that direction: use Snap."); return; }
    var shift = Math.max(-15, Math.min(15, tmin - B + 0.1));
    adjNudge(d.multiplyScalar(shift)); status("Seated (" + (shift >= 0 ? "moved in " : "backed out ") + Math.abs(shift).toFixed(2) + " mm). Check it, then Save fit.");
  }
  function adjToggle(on) {
    S.adj.on = on == null ? !S.adj.on : on; S.adj.mode = S.adj.mode || "move";
    S.adj.snap = null;
    if (!S.adj.on) { S.adj.sel = null; if (S.adj.pending) { S.adj.pending = null; redraw(); } }
    adjSync();
    if (S.adj.on) status("Adjust: click a part, drag the handle, then Save fit. The view holds still while a part is selected: right-drag or two fingers turns it.");
  }
  function adjInit() {
    if (!THREE.TransformControls) return;
    pivot = new THREE.Object3D(); scene.add(pivot);
    tc = new THREE.TransformControls(camera, renderer.domElement);
    tc.setSpace("local"); tc.setSize(0.9); tc.visible = false; scene.add(tc);
    tc.addEventListener("dragging-changed", function (e) { S.adj.dragging = e.value; controls.enabled = !e.value; if (!e.value) adjSync(); });
    tc.addEventListener("objectChange", adjChanged);
    ray = new THREE.Raycaster();
    var down = null;
    renderer.domElement.addEventListener("pointerdown", function (e) { down = [e.clientX, e.clientY]; });
    renderer.domElement.addEventListener("pointerup", function (e) {
      if (!S.adj.on || !down || S.adj.dragging || tc.axis || Math.abs(e.clientX - down[0]) + Math.abs(e.clientY - down[1]) > 5) return;
      var r = renderer.domElement.getBoundingClientRect();
      ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1), camera);
      var hit = ray.intersectObjects(adjMeshes(), false)[0];
      if (hit && S.adj.snap) adjSnapClick(hit);
      else if (hit) adjSelect(hit.object.parent.userData.i, hit.object.parent.userData.slot);
    });
  }

  // ------------------------------------------------------------------ Library: every part, by type or by folder (notes 179)
  // Josh, Nov 29: "an additional section in the squad builder that works as the filing cabinet but allows for retagging
  // parts". The folders stay as they are; a part's type is its sidecar's category. Retags go into the library's
  // _retype.txt (one line each: "<library path> | <type>"); tools/library_types.py apply writes them into the sidecars
  // (and drops the fits that only belonged to the old type). The list is _builder/catalog.json (every part); without it,
  // the builder's own index.
  var RE_HEAD = ["# Parts filed under the wrong type: the Squad Builder's Library section writes these. One line each:",
    "# <library path>.stl | <its real type>. Nothing changes until tools/library_types.py apply is run; take a",
    "# line out to forget it."];
  function libLoad() {
    if (S.lib) return Promise.resolve(S.lib);
    var L = {parts: [], byId: {}, types: [], lines: RE_HEAD.slice(), re: {}, group: "type", sel: "", note: "", picked: {}, shown: [], last: -1};
    return readBytes(BDIR() + "catalog.json").then(function (b) {
      var c = JSON.parse(new TextDecoder().decode(b)); L.parts = c.parts; L.types = c.types || [];
      L.note = "Every part in the library (" + c.parts.length + ", listed " + c.built + ").";
    }, function () {
      L.parts = S.parts.map(function (p) { var f = p.path.split("\\"); return {id: p.id, path: p.path, name: p.name, type: p.type, maker: f[0],
        kit: f.length > 2 ? f[1] : "", folder: f.slice(0, -1).join("\\"), prev: p.prev}; });
      L.note = "Only the builder's own parts: run tools/library_types.py catalog to list the whole library.";
    }).then(function () {
      L.parts.forEach(function (p) { L.byId[p.id] = p; });
      var t = {}; L.types.concat(Object.keys(JOINTS)).concat(L.parts.map(function (p) { return p.type; })).forEach(function (x) { if (x) t[x] = 1; });
      L.types = Object.keys(t).sort();
      return readBytes("_retype.txt").then(function (b) { libReadRe(L, new TextDecoder().decode(b)); }, function () {});
    }).then(function () {
      return readBytes("_wrist.txt").then(function (b) { libReadWr(L, new TextDecoder().decode(b)); }, function () { L.wr = {}; });
    }).then(function () { S.lib = L; return L; });
  }
  function libReadRe(L, txt) {
    var lines = txt.replace(/^﻿/, "").split(/\r?\n/); L.re = {};
    if (!txt.trim()) lines = RE_HEAD.slice();
    lines.forEach(function (l) { var t = l.trim(), i = t.indexOf("|"); if (t && t[0] !== "#" && i > 0) L.re[t.slice(0, i).trim().toLowerCase()] = t.slice(i + 1).trim(); });
    L.lines = lines.filter(function (l) { return l.trim(); });
  }
  function libType(p) { return S.lib.re[p.path.toLowerCase()] || p.type; }

  // Wrist tags (Josh, Nov 29: "the three wrist types or if it's bionic. If I can batch tag them I'm fine to do that";
  // notes 183). The library's _wrist.txt, one line each: "<library path>.stl | <adapter> | <fitting> | <bionic> | <by>". Adapter:
  // which of his wrist adapters the hand sits on (hands only); fitting: the maker's wrist the hand or arm fits; bionic:
  // "Bionic" or "-"; by: "guess" (tools/wrist_tags.py) or "Josh" (set here). Saved straight away; the hand carry reads it.
  var WR_HEAD = ["# Wrist tags: the Squad Builder's Library section writes these (tools/wrist_tags.py adds guesses). One line each:",
    "# <library path>.stl | <adapter: Flat, Pointing, Relaxed, Pistol or -> | <fitting> | <Bionic or -> | <guess or Josh>"];
  var WR_GRIPS = ["Flat", "Pointing", "Relaxed", "Pistol"];
  var WR_FITS = ["Flat wrist", "Springles", "BBoosty", "Redwarden"];
  var WR_HANDS = {"Melee": 1, "Pistols": 1, "Hands": 1, "Shields": 1}, WR_ARMS = {"Arms": 1};
  function wrKind(p) { var t = libType(p); return WR_HANDS[t] ? "hand" : WR_ARMS[t] ? "arm" : ""; }
  function libReadWr(L, txt) {
    L.wr = {};
    txt.replace(/^﻿/, "").split(/\r?\n/).forEach(function (l) {
      var t = l.trim(); if (!t || t[0] === "#") return;
      var f = t.split("|").map(function (x) { return x.trim(); }); if (f.length < 5) return;
      L.wr[f[0].toLowerCase()] = {path: f[0], grip: f[1] === "-" ? "" : f[1], fit: f[2] === "-" ? "" : f[2], bio: f[3] === "Bionic", by: f[4] || "Josh"};
    });
  }
  function libSaveWr() {
    var L = S.lib, ks = Object.keys(L.wr).sort();
    var body = WR_HEAD.concat(ks.map(function (k) { var e = L.wr[k]; return e.path + " | " + (e.grip || "-") + " | " + (e.fit || "-") + " | " + (e.bio ? "Bionic" : "-") + " | " + e.by; })).join("\r\n") + "\r\n";
    if (!S.libHandle) return Promise.resolve();
    return S.libHandle.getFileHandle("_wrist.txt", {create: true}).then(function (fh) { return fh.createWritable(); })
      .then(function (w) { return w.write(body).then(function () { return w.close(); }); })
      .catch(function (e) { status("Couldn't save _wrist.txt in the library: " + e.message); });
  }
  function libWristMany(ps, grip, fit, bio) {   // grip / fit / bio: a value, "-" to clear, "" to keep; everything set here is Josh's
    var L = S.lib, n = 0, skip = 0;
    ps.forEach(function (p) {
      var kind = wrKind(p); if (!kind) { skip++; return; }
      var k = p.path.toLowerCase(), e = L.wr[k] || {path: p.path, grip: "", fit: "", bio: false};
      if (grip && kind === "hand") e.grip = grip === "-" ? "" : grip;
      if (fit) e.fit = fit === "-" ? "" : fit;
      if (bio) e.bio = bio === "Bionic";
      e.by = "Josh"; L.wr[k] = e;
      n++;
    });
    libSaveWr(); libRender();
    status(n + (n === 1 ? " part's" : " parts'") + " wrist set (saved in _wrist.txt)" + (skip ? "; " + skip + " skipped: not a hand or arm" : "") + ".");
  }
  function libSaveRe() {
    var body = S.lib.lines.join("\r\n") + "\r\n";
    if (!S.libHandle) return Promise.resolve();          // a test or a shared page: kept for this visit
    return S.libHandle.getFileHandle("_retype.txt", {create: true}).then(function (fh) { return fh.createWritable(); })
      .then(function (w) { return w.write(body).then(function () { return w.close(); }); })
      .catch(function (e) { status("Couldn't save _retype.txt in the library: " + e.message); });
  }
  function libRetype(p, typ) { libRetypeMany([p], typ); }
  function libRetypeMany(ps, typ) {      // one save for a whole selection (Josh, Nov 29: "batch retag")
    var L = S.lib, keys = {};
    ps.forEach(function (p) { keys[p.path.toLowerCase()] = 1; });
    L.lines = L.lines.filter(function (l) { var t = l.trim(), i = t.indexOf("|"); return !(t && t[0] !== "#" && i > 0 && keys[t.slice(0, i).trim().toLowerCase()]); });
    var moved = 0;
    ps.forEach(function (p) { if (typ && typ !== p.type) { L.lines.push(p.path + " | " + typ); moved++; } });
    libReadRe(L, L.lines.join("\n")); libSaveRe(); libRender();
    if (ps.length === 1) status(moved ? ps[0].name + ": " + ps[0].type + " -> " + typ + " (saved in _retype.txt; tools/library_types.py apply writes it)" : ps[0].name + " is back to " + ps[0].type + ".");
    else status(ps.length + " parts set to " + typ + (moved < ps.length ? " (" + (ps.length - moved) + " were " + typ + " already)" : "") + ": saved in _retype.txt; tools/library_types.py apply writes it.");
  }
  function libPicked() { var L = S.lib; return Object.keys(L.picked).map(function (id) { return L.byId[id]; }).filter(Boolean); }
  function libHideMany(ps, hide) {       // one save of _hidden.txt for a whole selection
    var n = 0, cant = 0;
    ps.forEach(function (p) {
      var why = hiddenBy(p);
      if (hide && !why) { S.hide.lines.push(p.path); n++; }
      else if (!hide && why === "hidden") { var k = p.path.toLowerCase(); S.hide.lines = S.hide.lines.filter(function (l) { return l.trim().toLowerCase() !== k; }); n++; }
      else if (!hide && why) cant++;
    });
    readHide(S.hide.lines.join("\n")); saveHide(); renderPicker(); libRender();
    status((hide ? n + " hidden" : n + " brought back") + (cant ? "; " + cant + " are hidden by a word or type rule in _hidden.txt" : "") + ".");
  }
  function libSelBar() {
    var L = S.lib, n = Object.keys(L.picked).length;
    $("lselcount").textContent = n ? n + " selected" : "Tick parts (shift-click for a run) to retag or hide them together";
    ["lselgo", "lselhide", "lselshow", "lselwr"].forEach(function (id) { $(id).disabled = !n; });
    if (!$("lseltype").options.length) $("lseltype").innerHTML = L.types.map(function (t) { return "<option>" + esc(t) + "</option>"; }).join("");
    if (!$("lselgrip").options.length) {
      $("lselgrip").innerHTML = '<option value="">Adapter: keep</option>' + WR_GRIPS.map(function (g) { return "<option>" + g + "</option>"; }).join("") + '<option value="-">Adapter: none</option>';
      $("lselfit").innerHTML = '<option value="">Fitting: keep</option>' + WR_FITS.map(function (g) { return "<option>" + g + "</option>"; }).join("") + '<option value="-">Fitting: none</option>';
      $("lselbio").innerHTML = '<option value="">Bionic: keep</option><option>Bionic</option><option value="-">Not bionic</option>';
    }
  }
  function libShow(on) {
    $("lib").hidden = !on; $("libbtn").classList.toggle("on", on);
    if (on) libLoad().then(libRender).catch(function (e) { status("Couldn't read the library list: " + e.message); });
  }
  function libRender() {
    var L = S.lib; if (!L) return;
    var q = $("lq").value.trim().toLowerCase(), pend = $("lpend").checked, wg = $("lwguess").checked, list = [], h = "";
    var all = L.parts.filter(function (p) { return (!q || (p.name + " " + p.path).toLowerCase().indexOf(q) >= 0) && (!pend || L.re[p.path.toLowerCase()]) &&
      (!wg || (wrKind(p) && (L.wr[p.path.toLowerCase()] || {}).by !== "Josh")); });
    $("lgroup").querySelectorAll("button").forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-g") === L.group); });
    var nre = Object.keys(L.re).length;
    if (L.group === "type") {
      var by = {}; all.forEach(function (p) { var t = libType(p); (by[t] = by[t] || []).push(p); });
      var ts = Object.keys(by).sort(); if (L.sel && !by[L.sel]) L.sel = "";
      if (!L.sel && ts.length) L.sel = ts[0];
      h = ts.map(function (t) {
        var np = by[t].filter(function (p) { return L.re[p.path.toLowerCase()]; }).length;
        return '<div class="g' + (t === L.sel ? " on" : "") + '" data-sel="' + esc(t) + '">' + esc(t) + (np ? ' <span class="p">+' + np + "</span>" : "") + '<span class="n">' + by[t].length + "</span></div>";
      }).join("");
      list = by[L.sel] || [];
    } else {
      var mk = {}; all.forEach(function (p) { var m = p.maker, k = p.kit || "(top)"; mk[m] = mk[m] || {}; (mk[m][k] = mk[m][k] || []).push(p); });
      var keys = [];
      Object.keys(mk).sort().forEach(function (m) { keys.push(m); Object.keys(mk[m]).sort().forEach(function (k) { keys.push(m + "\\" + k); }); });
      if (L.sel && keys.indexOf(L.sel) < 0) L.sel = "";
      if (!L.sel && keys.length) L.sel = keys[0];
      h = Object.keys(mk).sort().map(function (m) {
        var n = 0; Object.keys(mk[m]).forEach(function (k) { n += mk[m][k].length; });
        return '<div class="mk' + (L.sel === m ? " on" : "") + '" data-sel="' + esc(m) + '">' + esc(m) + " · " + n + "</div>" + Object.keys(mk[m]).sort().map(function (k) {
          var key = m + "\\" + k; return '<div class="g kit' + (L.sel === key ? " on" : "") + '" data-sel="' + esc(key) + '">' + esc(k) + '<span class="n">' + mk[m][k].length + "</span></div>";
        }).join("");
      }).join("");
      var sm = L.sel.split("\\")[0], sk = L.sel.split("\\")[1];
      list = all.filter(function (p) { return p.maker === sm && (!sk || (p.kit || "(top)") === sk); });
    }
    $("lgroups").innerHTML = h || '<div class="empty">Nothing matches.</div>';
    $("lcount").textContent = list.length + " here · " + all.length + (q || pend ? " found" : " parts") + (nre ? " · " + nre + " retagged, not applied" : "");
    $("lnote").textContent = L.note + (nre ? " Retags are saved in _retype.txt; tools/library_types.py apply writes them into the parts." : "");
    L.shown = list;
    var html = list.slice(0, 600).map(function (p, n) {
      var t = libType(p), re = L.re[p.path.toLowerCase()], hid = hiddenBy(p), on = !!L.picked[p.id];
      var opts = L.types.map(function (x) { return "<option" + (x === t ? " selected" : "") + ">" + esc(x) + "</option>"; }).join("");
      return '<div class="card' + (re ? " re" : "") + (hid ? " hid" : "") + (on ? " sel" : "") + '" data-lid="' + p.id + '" title="' + esc(p.path) + '">' +
        '<input type="checkbox" class="lchk" data-lchk="' + p.id + '" data-n="' + n + '"' + (on ? " checked" : "") + ' aria-label="Select ' + esc(p.name) + '">' +
        '<button class="hide" data-lhide="' + p.id + '" title="' + (hid ? "Bring this part back into the builder" : "Leave this part out of the builder (nothing is deleted)") + '">' + (hid ? "Unhide" : "Hide") + "</button>" +
        '<div class="img">' + (p.prev ? '<img alt="" data-t="' + p.id + '">' : '<span class="tag">no preview</span>') + "</div>" +
        '<div class="nm">' + esc(p.name) + "</div>" +
        '<div class="tag' + (re ? " re" : "") + '">' + esc(re ? "was " + p.type : L.group === "type" ? p.maker + " · " + p.kit : p.type) + "</div>" +
        '<select data-lre="' + p.id + '" aria-label="Type">' + opts + "</select>" + wrRow(p) + "</div>";
    }).join("");
    if (list.length > 600) html += '<div class="empty">Showing 600 of ' + list.length + ": narrow it with the search.</div>";
    $("lcards").innerHTML = html || '<div class="empty">Nothing here.</div>';
    document.querySelectorAll("#lcards img[data-t]").forEach(function (im) { libIO.observe(im); });
    libSelBar();
  }
  function wrRow(p) {                    // a hand's adapter and fitting, an arm's fitting; a guess shows as one
    var kind = wrKind(p); if (!kind) return "";
    var e = S.lib.wr[p.path.toLowerCase()] || {}, g = e.by === "guess";
    function sel(attr, vals, v, lab) {
      return '<select data-' + attr + '="' + p.id + '" aria-label="' + lab + '"><option value="-"' + (v ? "" : " selected") + ">" + lab + ": ?</option>" +
        vals.map(function (x) { return "<option" + (x === v ? " selected" : "") + ">" + x + "</option>"; }).join("") + "</select>";
    }
    return '<div class="wr' + (g ? " guess" : "") + '" title="' + (g ? "A guess: change it, or Set wrist to confirm it" : "Wrist tags (saved in _wrist.txt)") + '">' +
      (kind === "hand" ? sel("lwg", WR_GRIPS, e.grip, "Adapter") : "") + sel("lwf", WR_FITS, e.fit, "Fitting") +
      '<label class="bio"><input type="checkbox" data-lwb="' + p.id + '"' + (e.bio ? " checked" : "") + "> Bionic</label></div>";
  }
  var libIO = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { libIO.unobserve(e.target); thumb(e.target.getAttribute("data-t"), e.target); } });
  }, {rootMargin: "200px"});

  // ------------------------------------------------------------------ events
  function bind() {
    $("steps").addEventListener("click", function (e) {
      var el = e.target.closest(".step"); if (!el) return;
      var st = STEPS[+el.getAttribute("data-i")];
      goSlot(st.key === "arms" && (S.models[S.cur] || {}).arm2 ? "arm2" : st.slots[0].k);   // a two-handed model opens on its tab
    });
    $("slotseg").addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) goSlot(b.getAttribute("data-s")); });
    $("models").addEventListener("click", function (e) {
      var b = e.target.closest(".mtab"); if (b) { S.cur = +b.getAttribute("data-m"); renderAll(); }
    });
    $("models").addEventListener("change", function (e) { if (e.target.id === "samechk") { S.same = e.target.checked; } });
    $("cards").addEventListener("click", function (e) {
      var h = e.target.closest(".hide"); if (h) { e.stopPropagation(); toggleHide(S.byId[h.getAttribute("data-hide")]); return; }
      var c = e.target.closest(".card"); if (c) choose(c.getAttribute("data-id"));
    });
    $("mirror2").addEventListener("change", function () {      // the two-handed piece mirrored, onto the left shoulder (Josh, Nov 20)
      var m = S.models[S.cur]; if (!m) return;
      m.mir = m.mir || {}; if ($("mirror2").checked) m.mir[S.slot] = true; else delete m.mir[S.slot];
      renderAll();
    });
    $("showhid").addEventListener("change", function () {
      S.showHidden = $("showhid").checked;      // hiding mode: Hide / Unhide on the cards, hidden parts shown dimmed
      renderPicker();
    });
    $("cards").addEventListener("keydown", function (e) { if (e.key === "Enter") { var c = e.target.closest(".card"); if (c) choose(c.getAttribute("data-id")); } });
    $("cards").addEventListener("mouseover", function (e) {
      var c = e.target.closest(".card"); if (!c) return;
      var p = S.byId[c.getAttribute("data-id")];
      if (S.hover && S.hover.part === p) return;
      S.hover = {slot: S.slot, part: p};
      geometry(p.id).then(function (g) { if (g && S.hover && S.hover.part === p) redraw(); });
      redraw();
    });
    $("cards").addEventListener("mouseleave", function () { S.hover = null; redraw(); });
    ["fmaker", "fkit"].forEach(function (id) { $(id).addEventListener("change", renderPicker); });
    $("fq").addEventListener("input", renderPicker);
    $("nextbtn").addEventListener("click", nextSlot);
    $("nonebtn").addEventListener("click", function () { setPick(S.slot, null); renderAll(); });
    $("squadn").addEventListener("change", function () {
      var n = Math.max(1, Math.min(10, +$("squadn").value || 1)); $("squadn").value = n;
      if (n === S.models.length) return;      // the box fires again when it loses focus: re-drawing then would eat that click
      while (S.models.length < n) S.models.push(Object.assign({}, S.models[0]));
      S.models.length = n; if (S.cur >= n) S.cur = n - 1; framed = -1; renderAll();
    });
    $("armour").addEventListener("change", function () { setArmour($("armour").value); });
    $("clearbtn").addEventListener("click", function () { S.models = S.models.map(function () { return {}; }); S.cur = 0; goSlot("base"); framed = -1; status(""); });
    $("sendbtn").addEventListener("click", send);
    $("adjbtn").addEventListener("click", function () { adjToggle(); });
    $("adjmove").addEventListener("click", function () { S.adj.mode = "move"; adjSync(); });
    $("adjturn").addEventListener("click", function () { S.adj.mode = "turn"; adjSync(); });
    $("adjatjoint").addEventListener("click", function () { S.adj.at = "joint"; adjSync(); });
    $("adjatmiddle").addEventListener("click", function () { S.adj.at = "middle"; adjSync(); });
    $("adjlock").addEventListener("click", function () { S.adj.lock = S.adj.lock === false; adjSync(); });
    $("adjsnap").addEventListener("click", adjSnap);
    $("adjseat").addEventListener("click", adjSeat);
    $("adjaround").addEventListener("click", adjAround);
    $("adjreset").addEventListener("click", adjReset);
    $("adjsave").addEventListener("click", adjSave);
    $("adjdone").addEventListener("click", function () { adjToggle(false); });
    $("setupbtn").addEventListener("click", function () { setupUI(true); });
    $("libbtn").addEventListener("click", function () { libShow($("lib").hidden); });
    $("libdone").addEventListener("click", function () { libShow(false); });
    $("lgroup").addEventListener("click", function (e) { var b = e.target.closest("button"); if (b && S.lib) { S.lib.group = b.getAttribute("data-g"); S.lib.sel = ""; libRender(); } });
    $("lgroups").addEventListener("click", function (e) { var g = e.target.closest("[data-sel]"); if (g && S.lib) { S.lib.sel = g.getAttribute("data-sel"); libRender(); $("lcards").scrollTop = 0; } });
    $("lq").addEventListener("input", libRender);
    $("lpend").addEventListener("change", libRender);
    $("lcards").addEventListener("change", function (e) {
      var sel = e.target.closest("select[data-lre]"); if (sel) { libRetype(S.lib.byId[sel.getAttribute("data-lre")], sel.value); return; }
      var b = e.target.closest("input[data-lwb]"); if (b) { libWristMany([S.lib.byId[b.getAttribute("data-lwb")]], "", "", b.checked ? "Bionic" : "-"); return; }
      var w = e.target.closest("select[data-lwg], select[data-lwf]"); if (!w) return;
      var g = w.hasAttribute("data-lwg"), p = S.lib.byId[w.getAttribute(g ? "data-lwg" : "data-lwf")];
      libWristMany([p], g ? w.value : "", g ? "" : w.value, "");
    });
    $("lwguess").addEventListener("change", libRender);
    $("lselwr").addEventListener("click", function () { var ps = libPicked(); if (ps.length) { libWristMany(ps, $("lselgrip").value, $("lselfit").value, $("lselbio").value); S.lib.picked = {}; libRender(); } });
    $("lcards").addEventListener("click", function (e) {
      var h = e.target.closest("[data-lhide]"); if (h) { toggleHide(S.lib.byId[h.getAttribute("data-lhide")]); libRender(); return; }
      var c = e.target.closest(".lchk"); if (!c) return;
      var L = S.lib, n = +c.getAttribute("data-n"), on = c.checked;
      if (e.shiftKey && L.last >= 0) L.shown.slice(Math.min(L.last, n), Math.max(L.last, n) + 1).forEach(function (p) { if (on) L.picked[p.id] = 1; else delete L.picked[p.id]; });
      else if (on) L.picked[c.getAttribute("data-lchk")] = 1; else delete L.picked[c.getAttribute("data-lchk")];
      L.last = n; libRender();
    });
    $("lselall").addEventListener("click", function () { var L = S.lib; if (!L) return; L.shown.forEach(function (p) { L.picked[p.id] = 1; }); libRender(); });
    $("lselnone").addEventListener("click", function () { var L = S.lib; if (!L) return; L.picked = {}; L.last = -1; libRender(); });
    $("lselgo").addEventListener("click", function () { var ps = libPicked(); if (ps.length) { libRetypeMany(ps, $("lseltype").value); S.lib.picked = {}; libRender(); } });
    $("lselhide").addEventListener("click", function () { var ps = libPicked(); if (ps.length) { libHideMany(ps, true); S.lib.picked = {}; libRender(); } });
    $("lselshow").addEventListener("click", function () { var ps = libPicked(); if (ps.length) { libHideMany(ps, false); S.lib.picked = {}; libRender(); } });
    $("picklib").addEventListener("click", pickLibrary);
    $("setupdone").addEventListener("click", function () {
      S.libPath = $("libpath").value.trim() || S.libPath;
      S.adaptor = Math.max(1, +$("adaptorn").value || 3);
      try { localStorage.setItem("sb.libpath", S.libPath); localStorage.setItem("sb.adaptor", String(S.adaptor)); } catch (e) { /* storage blocked: kept for this visit */ }
      renderAll();
      setupUI(false);
    });
  }

  // ------------------------------------------------------------------ start
  initView(); bind();
  window.__sb = {S: S, adj: {toggle: adjToggle, select: adjSelect, save: adjSave, reset: adjReset, around: adjAround, inst: adjInst, seat: adjSeat, nudge: adjNudge, meshes: adjMeshes, replay: replayCorrections, cam: function () { return camera.position.toArray(); }, snapClick: adjSnapClick, snap: adjSnap, sidecarWithFit: sidecarWithFit, ljParse: ljParse, ljText: ljText, pivot: function () { return pivot; }, changed: adjChanged}, setArmour: setArmour, armourOf: armourOf, prune: prune, layout: layout, requestsFor: requestsFor, asFor: asFor, candidates: candidates, SLOT: SLOT, choose: choose, goSlot: goSlot, redraw: redraw, nextSlot: nextSlot, skippable: skippable, renderAll: renderAll, hiddenBy: hiddenBy, toggleHide: toggleHide, lib: {show: libShow, load: libLoad, retype: libRetype, retypeMany: libRetypeMany, hideMany: libHideMany, render: libRender, type: libType}};
  if (window.SB_DEMO) {                                       // the online demo: its own files, nothing sent
    S.source = "./";
    $("setupbtn").hidden = true; $("libbtn").hidden = true;
    $("inbtxt").textContent = "Demo: Send shows what would go to Blender";
    loadIndex().catch(function (e) { status("Could not read the demo index: " + e.message); });
  } else if (params.get("lib")) {                              // served for a test or shared (share_server.py): read over HTTP
    S.source = params.get("lib").replace(/\/?$/, "/");
    if (SHARE) {
      $("setupbtn").hidden = true;
      $("showhid").closest("label").hidden = true;            // they can't change the owner's hidden parts
      $("libbtn").hidden = true;                                // nor retag the owner's parts
      $("inbtxt").textContent = "Shared: Send saves your models for printing";
    }
    loadIndex().catch(function (e) { status("Could not read the index: " + e.message); });
  } else if (!window.showDirectoryPicker) {
    setupUI(true);
    $("libok").innerHTML = '<span class="err">This browser can\'t open folders: use Chrome or Edge.</span>';
  } else {
    idbGet("lib").then(function (h) {
      if (!h) { setupUI(true); return; }
      status("Click anywhere to reconnect your library.");
      document.addEventListener("click", function once() {
        document.removeEventListener("click", once, true);
        reconnect().then(function (ok) { status(ok ? "" : "Choose your folders again (Folders…)."); if (!ok) setupUI(true); });
      }, true);
    });
  }
  renderAll();
})();
