/**
 * compact-1d-lab-model.js — PURE MODEL for the Lab 06 "1-D compaction (X pass)" browser lab.
 * No DOM and no UI text: importable from Node (tests/test_model_vs_checker.py drives it with
 * node) and from the UI (compact-1d.js), which takes all labels from compact-1d-strings.js.
 * This file holds the rules, the instance derivation, the lab state machine and the 9 challenge
 * CHECKS (pure functions of the state — the challenge texts live in the strings file).
 *
 * The rules implemented here are the canonical PYTHON rules R1–R13 of the Stage 2 module checker
 * courses/learn_compaction/module02-05-compact-1d/examples/compact_1d_check.py (docstring,
 * printed by --show). The shipped platform/assets/compaction-core.js diverges from them
 * (cells-only bbox, Math.round half-up, hardcoded MIN_GAP/CHIP/STARTER/GOLDENS incl. the stale
 * xConstraintMin=8; see tools/lab06-notes/GATE0_AUDIT.md), and the upgrade rules forbid editing
 * platform/assets/, so the canonical rules are re-implemented in this tool folder. This IS the
 * canonical JS core of the Lab 06 rebuild (UPGRADE_NOTES.md decisions D6/D7/D9):
 *   - D6: bbox/span over ALL objects (wire included; a zero-height wire counts as height 1 in
 *     object_area) — the Python twin's semantics, closing the largest Gate 0 DELTA class (P1).
 *   - D7: NO hardcoded MIN_GAP/CHIP/STARTER/GOLDENS anywhere — every expected value is derived
 *     at runtime from the canonical JSON (copied into this folder) by deriveInstance().
 *   - D9: Python int() truncation (Math.trunc) and round-HALF-EVEN on applied positions;
 *     applyAxisPositions is EXPORTED so the parity suite can probe it (upstream JS does not
 *     export its equivalent — Gate 0 probe a could not reach it).
 * Scope (Lab 06 boundary, X-only, D5): the 1-D X pass as a whole. Graph construction (Lab 04)
 * and longest-path relaxation (Lab 05) are prerequisites — implemented here only so the model
 * runs standalone, referenced in one sentence in the teaching material, never re-taught.
 * N+1 ban: no Y pass, no 2-D run, no jog/stretch, no shear, no sequential pipeline anywhere.
 *
 * tests/test_model_vs_checker.py proves this model equals the checker on every instance, rule
 * probe and golden, and that the challenge checks never pass on a fresh state, a preset, or the
 * study reveal (anti-gaming invariants D8: pure read-only checks behind a userActed gate set
 * only by learner actions; setup never runs the task; checks never mutate, never test constants,
 * never compute the answer; all expectations JSON-derived; null state guarded).
 */

// ---------------- R6/R8 primitives ----------------

/** R6: Python int() truncates toward zero. */
export const trunc = (v) => Math.trunc(v);

/** R8: Python round() is half-EVEN. Math.round is half-up (0.5->1, 2.5->3) — do not use it. */
export function roundHalfEven(x) {
  const floor = Math.floor(x);
  const diff = x - floor;
  if (diff > 0.5) return floor + 1;
  if (diff < 0.5) return floor;
  return floor % 2 === 0 ? floor : floor + 1; // exactly .5: round to even
}

export const cloneLayout = (o) => JSON.parse(JSON.stringify(o));

// ---------------- R1: bbox / stats over ALL objects ----------------

function bboxOf(objs) {
  if (objs.length === 0) return { x0: 0, y0: 0, x1: 0, y1: 0 };
  return {
    x0: Math.min(...objs.map((o) => trunc(o.x0))),
    y0: Math.min(...objs.map((o) => trunc(o.y0))),
    x1: Math.max(...objs.map((o) => trunc(o.x1))),
    y1: Math.max(...objs.map((o) => trunc(o.y1))),
  };
}

/** R1: zero-HEIGHT object counts as height 1 (zero width counts as 0). */
function objectArea(objs) {
  let total = 0;
  for (const o of objs) {
    const w = trunc(o.x1) - trunc(o.x0);
    let h = trunc(o.y1) - trunc(o.y0);
    if (h === 0) h = 1;
    total += w * h;
  }
  return total;
}

/** R1: bbox/span over ALL objects (cells AND wires); whitespace = chip_area - object_area. */
export function layoutStats(data) {
  const objs = data.objects.map((o) => ({ ...o }));
  const bb = bboxOf(objs);
  const chip = data.chip || {};
  const chipW = trunc(chip.x1 ?? bb.x1) - trunc(chip.x0 ?? bb.x0);
  const chipH = trunc(chip.y1 ?? bb.y1) - trunc(chip.y0 ?? bb.y0);
  const chipArea = Math.max(chipW * chipH, 1);
  const objArea = objectArea(objs);
  return {
    bbox: bb,
    width: bb.x1 - bb.x0,
    height: bb.y1 - bb.y0,
    chip_width: chipW,
    chip_height: chipH,
    object_area: objArea,
    whitespace: chipArea - objArea,
    object_count: objs.length,
  };
}

// ---------------- R2–R6 + R13: constraint graph (Lab 04 prerequisite, written exactly) ----------------

/** R2: L_<id>/R_<id> on x, B_<id>/T_<id> on y. */
function edgeNodes(id, axis) {
  return axis === "x" ? [`L_${id}`, `R_${id}`] : [`B_${id}`, `T_${id}`];
}

/** R6: int-cast [lo, hi] on the axis. */
function interval(o, axis) {
  return axis === "x" ? [trunc(o.x0), trunc(o.x1)] : [trunc(o.y0), trunc(o.y1)];
}

/** R4: STRICT overlap of the projections on the orthogonal axis (int-cast). */
function projectsOverlap(a, b, axis) {
  if (axis === "x") return trunc(a.y0) < trunc(b.y1) && trunc(b.y0) < trunc(a.y1);
  return trunc(a.x0) < trunc(b.x1) && trunc(b.x0) < trunc(a.x1);
}

/**
 * R2–R6 + R13: nodes, size edges, gap edges (first-overlap-only break), chip anchor.
 * Wires are kept ONLY when axis == "x" (R2). The anchor is added ONLY when the layout has a
 * "chip" key (R5). Touching pairs still get the gap edge (R4). Each left object contributes at
 * most one gap edge — the first-overlap-only break (R13, shared quirk, Lab 04 owns the fix).
 */
export function buildConstraintGraph(data, axis = "x") {
  const objs = data.objects.filter((o) => o.kind !== "wire" || axis === "x").map((o) => ({ ...o }));
  const gap = trunc(data.min_gap ?? 1);
  const edges = [];
  const nodes = new Set();
  for (const o of objs) {
    // R3 size edges, file order; size clamped to >= 1
    const [lo, hi] = edgeNodes(o.id, axis);
    nodes.add(lo);
    nodes.add(hi);
    let size = axis === "x" ? trunc(o.x1) - trunc(o.x0) : trunc(o.y1) - trunc(o.y0);
    if (size <= 0) size = 1;
    edges.push([hi, lo, size]);
  }
  // R4: stable sort by lo (explicit tie-break by file index, like Python's stable sorted)
  const ordered = objs
    .map((o, i) => [o, i])
    .sort((a, b) => {
      const d = interval(a[0], axis)[0] - interval(b[0], axis)[0];
      return d !== 0 ? d : a[1] - b[1];
    })
    .map(([o]) => o);
  for (let i = 0; i < ordered.length; i++) {
    const left = ordered[i];
    for (let j = i + 1; j < ordered.length; j++) {
      const right = ordered[j];
      if (!projectsOverlap(left, right, axis)) continue;
      const [loL, hiL] = edgeNodes(left.id, axis);
      const [loR, hiR] = edgeNodes(right.id, axis);
      if (interval(left, axis)[1] <= interval(right, axis)[0]) {
        edges.push([loR, hiL, gap]); // touching pairs still get the edge
      } else if (interval(right, axis)[1] <= interval(left, axis)[0]) {
        edges.push([loL, hiR, gap]);
      }
      break; // R13: first-overlap-only — later candidates are never examined
    }
  }
  if (data.chip) {
    // R5: anchor only when a chip is present
    const anchor = axis === "x" ? "SRC_X" : "SRC_Y";
    nodes.add(anchor);
    for (const o of objs) {
      const [lo] = edgeNodes(o.id, axis);
      edges.push([lo, anchor, 0]);
    }
  }
  return { axis, nodes: [...nodes].sort(), edges, min_gap: gap };
}

// ---------------- R7: longest path (Lab 05 prerequisite, written exactly) ----------------

/** R7: Bellman-Ford longest paths; epsilon 1e-12; cap len(edges)+len(nodes)+1; SRC_* forced to 0. */
export function longestPathCompact(graph) {
  const nodes = [...graph.nodes];
  const edges = graph.edges.map((e) => [e[0], e[1], trunc(e[2])]); // R6 weight cast
  const pos = {};
  for (const n of nodes) pos[n] = 0.0;
  const sources = nodes.filter((n) => n.startsWith("SRC_"));
  const cap = edges.length + nodes.length + 1;
  for (let pass = 0; pass < cap; pass++) {
    let changed = false;
    for (const [dst, src, w] of edges) {
      const cand = (pos[src] ?? 0.0) + w;
      if (cand > (pos[dst] ?? 0.0) + 1e-12) {
        pos[dst] = cand;
        changed = true;
      }
    }
    if (!changed) break;
  }
  for (const s of sources) pos[s] = 0.0;
  return pos;
}

// ---------------- R8: coordinate rewrite (OWNED, parity-critical; EXPORTED per D9) ----------------

/**
 * R8: return a NEW layout with the chosen axis rewritten; int(round()) is HALF-EVEN.
 * The input layout is never modified. Objects whose edge nodes are missing from `positions`
 * are skipped. Only the chosen axis' coordinates change (R11: a pure X pass never touches y).
 */
export function applyAxisPositions(layout, axis, positions) {
  const data = cloneLayout(layout);
  for (const o of data.objects) {
    const [lo, hi] = edgeNodes(o.id, axis);
    if (!(lo in positions) || !(hi in positions)) continue;
    const loV = roundHalfEven(positions[lo]);
    const hiV = roundHalfEven(positions[hi]);
    if (axis === "x") {
      o.x0 = loV;
      o.x1 = hiV;
    } else {
      o.y0 = loV;
      o.y1 = hiV;
    }
  }
  return data;
}

// ---------------- the 1-D pass as a whole (OWNED) ----------------

/** The 1-D pass: graph -> longest path -> rewrite -> before/after span -> improved (R9 strict). */
export function compact1d(layout, axis = "x") {
  let data = cloneLayout(layout);
  const before = layoutStats(data);
  const graph = buildConstraintGraph(data, axis);
  const positions = longestPathCompact(graph);
  data = applyAxisPositions(data, axis, positions);
  const after = layoutStats(data);
  const key = axis === "x" ? "width" : "height";
  return {
    layout: data,
    axis,
    graph,
    positions,
    constraint_count: graph.edges.length,
    before_span: before[key],
    after_span: after[key],
    improved: after[key] < before[key], // R9: STRICT
  };
}

// ---------------- R10/R12: gaps and legality ----------------

/** R10: separation between two objects on an axis: max(0, max(b.lo - a.hi, a.lo - b.hi)). */
export function gapBetween(layout, aId, bId, axis = "x") {
  const objs = Object.fromEntries(layout.objects.map((o) => [o.id, o]));
  const a = objs[aId];
  const b = objs[bId];
  if (axis === "x") return Math.max(0, Math.max(trunc(b.x0) - trunc(a.x1), trunc(a.x0) - trunc(b.x1)));
  return Math.max(0, Math.max(trunc(b.y0) - trunc(a.y1), trunc(a.y0) - trunc(b.y1)));
}

/** The object pairs that received a gap edge, in edge order: [[left_id, right_id], ...]. */
export function gapPairs(graph, axis = "x") {
  const [loP, hiP] = axis === "x" ? ["L_", "R_"] : ["B_", "T_"];
  const pairs = [];
  for (const [dst, src] of graph.edges) {
    if (dst.startsWith(loP) && src.startsWith(hiP)) {
      pairs.push([src.slice(hiP.length), dst.slice(loP.length)]);
    }
  }
  return pairs;
}

/**
 * R12: pairwise over NON-wire rects; equality at exactly min_gap passes; wires exempt.
 * Known blind spot (shared by both twins, documented, Lab 03 owns the rule): the diagonal
 * near-miss (0 < dx < gap AND 0 < dy < gap simultaneously) is NOT caught.
 */
export function isLegal(layout, minGap = null) {
  const gap = trunc(minGap !== null && minGap !== undefined ? minGap : layout.min_gap ?? 1);
  const rects = layout.objects.filter((o) => o.kind !== "wire");
  for (let i = 0; i < rects.length; i++) {
    for (let j = i + 1; j < rects.length; j++) {
      const a = rects[i];
      const b = rects[j];
      const dx = Math.max(0, Math.max(trunc(a.x0) - trunc(b.x1), trunc(b.x0) - trunc(a.x1)));
      const dy = Math.max(0, Math.max(trunc(a.y0) - trunc(b.y1), trunc(b.y0) - trunc(a.y1)));
      if (dx === 0 && dy === 0) return false;
      if (dx === 0 && 0 < dy && dy < gap) return false;
      if (dy === 0 && 0 < dx && dx < gap) return false;
    }
  }
  return true;
}

// ---------------- instance derivation (D7: everything derived from the JSON at runtime) ----------------

const objMap = (layout) => Object.fromEntries(layout.objects.map((o) => [o.id, o]));

/**
 * compactPrefixes: the Compact-X replay of the pass on the starter, one object at a time (the
 * lab's owned replay stepper). Step k rewrites the first k objects (file order) to their
 * after-pass x coordinates and keeps the rest at the starter; y never moves (R11). The final
 * step equals the full pass result (tests assert it).
 */
export function compactPrefixes(inst) {
  const objs = inst.data.objects;
  const after = objMap(inst.run.layout);
  const steps = [];
  for (let k = 0; k <= objs.length; k++) {
    const layout = cloneLayout(inst.data);
    for (let i = 0; i < k; i++) {
      const o = layout.objects[i];
      const a = after[o.id];
      if (a) {
        o.x0 = a.x0;
        o.x1 = a.x1;
      }
    }
    steps.push({
      k,
      placed: k > 0 ? objs[k - 1].id : null,
      layout,
      span: layoutStats(layout).width,
      gaps: inst.gapPairs.map(([a, b]) => gapBetween(layout, a, b, "x")),
    });
  }
  return steps;
}

/** gapTradeoff: what the pass would do on this instance if min_gap were g (the slider widget). */
export function gapTradeoff(data, g) {
  const mod = cloneLayout(data);
  mod.min_gap = g;
  const r = compact1d(mod, "x");
  const pairs = gapPairs(buildConstraintGraph(mod, "x"), "x");
  return {
    g,
    beforeSpan: r.before_span,
    afterSpan: r.after_span,
    improved: r.improved,
    winner: r.after_span < r.before_span ? "pass" : r.after_span > r.before_span ? "starter" : "tie",
    gaps: pairs.map(([a, b]) => gapBetween(r.layout, a, b, "x")),
  };
}

/** traceRows: the pass trace on the starter — per object: before x, applied label, after x, delta. */
function traceRows(inst) {
  const before = objMap(inst.data);
  const after = objMap(inst.run.layout);
  return inst.data.objects.map((o) => ({
    id: o.id,
    kind: o.kind ?? "cell",
    before: [before[o.id].x0, before[o.id].x1],
    label: [inst.lp[`L_${o.id}`] ?? null, inst.lp[`R_${o.id}`] ?? null],
    after: [after[o.id].x0, after[o.id].x1],
    delta: after[o.id].x0 - before[o.id].x0,
  }));
}

/**
 * deriveInstance(name, data): every expectation the lab checks, derived from the canonical JSON
 * at runtime (D7 — no hardcoded GOLDENS). Holds the stats, the x graph, the longest-path
 * positions, the full pass result, the gap pairs with before/after values, the cells-only span
 * (cells compacted, wire still at the starter — R1 span over ALL objects), the re-run of the
 * pass on its own result (R9 strictness / idempotence), the replay prefixes, the min_gap
 * trade-off table and the trace rows.
 */
export function deriveInstance(name, data) {
  const d = cloneLayout(data);
  const stats = layoutStats(d);
  const graph = buildConstraintGraph(d, "x");
  const lp = longestPathCompact(graph);
  const run = compact1d(d, "x");
  const pairs = gapPairs(graph, "x");
  const gaps = pairs.map(([a, b]) => ({
    pair: [a, b],
    before: gapBetween(d, a, b, "x"),
    after: gapBetween(run.layout, a, b, "x"),
  }));
  const before = objMap(d);
  const after = objMap(run.layout);
  const yUntouched = Object.keys(before).every(
    (id) => before[id].y0 === after[id].y0 && before[id].y1 === after[id].y1,
  );
  // cells-only view: cells at their after-pass x, wires still at the starter (R1: the span is
  // measured over ALL objects, so an unmoved wire keeps the old extent)
  const cellsOnly = cloneLayout(d);
  for (const o of cellsOnly.objects) {
    if (o.kind === "wire") continue;
    const a = after[o.id];
    if (a) {
      o.x0 = a.x0;
      o.x1 = a.x1;
    }
  }
  const inst = {
    name,
    data: d,
    minGap: trunc(d.min_gap ?? 1),
    chip: d.chip ? { ...d.chip } : null,
    viewChip: d.chip ? { ...d.chip } : { ...stats.bbox },
    stats,
    graph,
    lp,
    run,
    gapPairs: pairs,
    gaps,
    yUntouched,
    legalBefore: isLegal(d),
    legalAfter: isLegal(run.layout),
    cellsOnlySpan: layoutStats(cellsOnly).width,
    rerun: compact1d(run.layout, "x"),
  };
  inst.prefixes = compactPrefixes(inst);
  inst.tradeoff = [1, 2, 3, 4, 5, 6].map((g) => gapTradeoff(d, g));
  inst.trace = traceRows(inst);
  return inst;
}

// ---------------- live rule checklist (pure view of a layout vs its starter) ----------------

/**
 * ruleChecks(layout, starter, chip): the lab's live rule badges.
 *   BOUNDS      — every object inside the chip rectangle (int-cast).
 *   OVERLAP     — no non-wire pair with dx == 0 && dy == 0 (R12 overlap clause).
 *   MIN_GAP     — isLegal(layout) in full (R12: equality at exactly min_gap passes).
 *   Y_UNTOUCHED — every object's y0/y1 identical to the starter (R11).
 */
export function ruleChecks(layout, starter, chip) {
  const st = objMap(starter);
  let bounds = true;
  let yOk = true;
  for (const o of layout.objects) {
    if (
      chip &&
      !(trunc(o.x0) >= trunc(chip.x0) &&
        trunc(o.x1) <= trunc(chip.x1) &&
        trunc(o.y0) >= trunc(chip.y0) &&
        trunc(o.y1) <= trunc(chip.y1))
    ) {
      bounds = false;
    }
    const s = st[o.id];
    if (!s || o.y0 !== s.y0 || o.y1 !== s.y1) yOk = false;
  }
  const rects = layout.objects.filter((o) => o.kind !== "wire");
  let overlap = true;
  for (let i = 0; i < rects.length; i++) {
    for (let j = i + 1; j < rects.length; j++) {
      const a = rects[i];
      const b = rects[j];
      const dx = Math.max(0, Math.max(trunc(a.x0) - trunc(b.x1), trunc(b.x0) - trunc(a.x1)));
      const dy = Math.max(0, Math.max(trunc(a.y0) - trunc(b.y1), trunc(b.y0) - trunc(a.y1)));
      if (dx === 0 && dy === 0) overlap = false;
    }
  }
  return { BOUNDS: bounds, OVERLAP: overlap, MIN_GAP: isLegal(layout), Y_UNTOUCHED: yOk };
}

// ---------------- canvas mapping (pure; chip coords are lower-left origin) ----------------

export const CANVAS_PAD = 28;

export function canvasScales(chip, W, H) {
  const cw = Math.max(1, chip.x1 - chip.x0);
  const ch = Math.max(1, chip.y1 - chip.y0);
  return { scaleX: (W - 2 * CANVAS_PAD) / cw, scaleY: (H - 2 * CANVAS_PAD) / ch };
}

/** chip coords -> CSS-pixel point inside the canvas. */
export function chipToCanvas(x, y, W, H, chip) {
  const { scaleX, scaleY } = canvasScales(chip, W, H);
  return { px: CANVAS_PAD + (x - chip.x0) * scaleX, py: H - CANVAS_PAD - (y - chip.y0) * scaleY };
}

/** CSS-pixel point inside the canvas -> chip coords (inverse of chipToCanvas). */
export function canvasToChip(mx, my, W, H, chip) {
  const { scaleX, scaleY } = canvasScales(chip, W, H);
  return { x: chip.x0 + (mx - CANVAS_PAD) / scaleX, y: chip.y0 + (H - CANVAS_PAD - my) / scaleY };
}

/** Topmost object whose rectangle contains the chip point (wires get a +/-0.6 y tolerance). */
export function hitObject(layout, x, y) {
  const objs = layout.objects;
  for (let i = objs.length - 1; i >= 0; i--) {
    const o = objs[i];
    if (o.kind === "wire") {
      if (x >= Math.min(o.x0, o.x1) && x <= Math.max(o.x0, o.x1) && Math.abs(y - o.y0) <= 0.6) return o.id;
    } else if (x >= o.x0 && x <= o.x1 && y >= o.y0 && y <= o.y1) {
      return o.id;
    }
  }
  return null;
}

// ---------------- lab state and learner actions (D8 anti-gaming state machine) ----------------

/**
 * Lab state. Flags:
 *  - userActed:  set ONLY by real learner actions (slide/nudge/pin/method) — never by setup,
 *                Start or Reset; every challenge check requires it (0/N on load/Start/Reset).
 *  - touched:    object ids moved by the learner since the last reset (the "built" objects).
 *  - pinned:     object ids the learner pinned fixed (cannot be moved; drawn as forbidden zones;
 *                they block the method button — the pass itself has no fixed-object semantics).
 *  - revealed:   sticky once the study Reveal is used; only Reset/Start clears it.
 *  - dirty:      sticky once any edit happens after a study view or a method button.
 *  - methodUsed: set by the Compact X method button; ANY learner edit cancels it (set to null).
 *  - lastRun:    null or {beforeSpan, afterSpan, improved, constraintCount} of the last method run.
 */
export function createState(instance) {
  const s = {
    instance: null,
    layout: null,
    selected: null,
    touched: [],
    pinned: [],
    revealed: false,
    dirty: false,
    methodUsed: null,
    userActed: false,
    lastRun: null,
  };
  resetState(s, instance);
  return s;
}

export function resetState(s, instance) {
  s.instance = instance;
  s.layout = cloneLayout(instance.data);
  s.selected = instance.data.objects[0] ? instance.data.objects[0].id : null;
  s.touched = [];
  s.pinned = [];
  s.revealed = false;
  s.dirty = false;
  s.methodUsed = null;
  s.userActed = false;
  s.lastRun = null;
}

export function selectObject(s, id) {
  if (s.layout.objects.some((o) => o.id === id)) s.selected = id;
}

function learnerEdit(s, id, mut) {
  if (s.pinned.includes(id)) return false; // pinned objects cannot be moved
  const o = s.layout.objects.find((x) => x.id === id);
  if (!o) return false;
  if (s.methodUsed || s.revealed) s.dirty = true; // edit after a method/study view cancels it
  s.methodUsed = null;
  s.userActed = true;
  if (!s.touched.includes(id)) s.touched.push(id);
  mut(o);
  return true;
}

/** Learner clicks empty floor: slide the selected object along X (lower-left x = round-half-even
 * of the clicked x, width preserved, y untouched — the X-pass interaction). */
export function slideSelectedToX(s, chipX) {
  const id = s.selected;
  if (!id) return false;
  const nx = roundHalfEven(chipX);
  return learnerEdit(s, id, (o) => {
    const w = o.x1 - o.x0;
    o.x0 = nx;
    o.x1 = nx + w;
  });
}

/** Learner nudges the selected object by whole units (arrows); refused while pinned. */
export function nudgeSelected(s, dx, dy) {
  const id = s.selected;
  if (!id) return false;
  return learnerEdit(s, id, (o) => {
    o.x0 += dx;
    o.x1 += dx;
    o.y0 += dy;
    o.y1 += dy;
  });
}

/** Learner pins/unpins an object (fixed object: immovable, hatched forbidden zone). */
export function togglePin(s, id) {
  if (!s.layout.objects.some((o) => o.id === id)) return false;
  const i = s.pinned.indexOf(id);
  if (i >= 0) s.pinned.splice(i, 1);
  else s.pinned.push(id);
  s.userActed = true;
  return true;
}

export const METHOD_ID = "compact-x";

/**
 * Method button: run the 1-D X pass on the current layout. Refused while any object is pinned
 * (the UI disables the button too — the canonical pass has no fixed-object semantics, R1–R13).
 * Records lastRun; any later learner edit cancels methodUsed and marks dirty.
 */
export function applyMethod(s) {
  if (s.pinned.length) return false;
  const r = compact1d(s.layout, "x");
  s.layout = r.layout;
  s.lastRun = {
    beforeSpan: r.before_span,
    afterSpan: r.after_span,
    improved: r.improved,
    constraintCount: r.constraint_count,
  };
  s.methodUsed = METHOD_ID;
  s.userActed = true;
  return true;
}

/** Study reveal: show the pass result; taints the attempt until Reset (never counts as a build). */
export function applyReveal(s) {
  s.layout = cloneLayout(s.instance.run.layout);
  s.revealed = true;
  s.dirty = true;
  s.methodUsed = null;
  s.lastRun = null;
}

// ---------------- challenges (pure read-only checks; texts live in compact-1d-strings.js) ----------------

const sameObj = (a, b) => !!a && !!b && a.x0 === b.x0 && a.y0 === b.y0 && a.x1 === b.x1 && a.y1 === b.y1;

const layoutMatches = (layout, want) => {
  const a = objMap(layout);
  const b = objMap(want);
  const ka = Object.keys(a);
  const kb = Object.keys(b);
  return ka.length === kb.length && kb.every((id) => sameObj(a[id], b[id]));
};

/** Hand-built challenges: learner acted, no study view, no edit after a method. */
const clean = (s) => s.userActed && !s.revealed && !s.dirty;

/** Method-run challenges: additionally the unedited Compact X run with its recorded result. */
const cleanRun = (s) => clean(s) && s.methodUsed === METHOD_ID && s.lastRun != null;

const unmoved = (s, ids) => {
  const cur = objMap(s.layout);
  const st = objMap(s.instance.data);
  return ids.every((id) => sameObj(cur[id], st[id]));
};

const yUnchanged = (s, ids) => {
  const cur = objMap(s.layout);
  const st = objMap(s.instance.data);
  return ids.every((id) => cur[id] && st[id] && cur[id].y0 === st[id].y0 && cur[id].y1 === st[id].y1);
};

const widthKept = (s, ids) => {
  const cur = objMap(s.layout);
  const st = objMap(s.instance.data);
  return ids.every((id) => cur[id] && st[id] && cur[id].x1 - cur[id].x0 === st[id].x1 - st[id].x0);
};

const runFieldsMatch = (lastRun, r) =>
  !!lastRun &&
  lastRun.beforeSpan === r.before_span &&
  lastRun.afterSpan === r.after_span &&
  lastRun.improved === r.improved &&
  lastRun.constraintCount === r.constraint_count;

/**
 * 9 challenges (3 Intro / 4 Practice / 2 Stretch) on two JSON-derived instances
 * (tiny_compact = the canonical Lab 02 instance; touching = the flip instance where the pass
 * GROWS the span). Nothing passes on page load, on Start (preset) or after the study reveal:
 * every check requires userActed plus learner-touched objects with a clean state, or an
 * unedited method run. Every expected value is derived from the instance JSON at runtime
 * (D7) — no constant checks, no state mutation, no answer computation inside check().
 * Object ids below are verified against each instance's JSON gap pairs by the tests.
 */
export const CHALLENGES = [
  {
    id: "first-slide",
    level: "Initiation",
    mode: "tiny_compact",
    check: (s) => {
      const d = s.instance;
      const cur = objMap(s.layout);
      return (
        clean(s) &&
        s.touched.includes("B") &&
        unmoved(s, ["A", "C", "W"]) &&
        gapBetween(s.layout, "A", "B", "x") === d.minGap &&
        cur.B.x0 >= cur.A.x1 &&
        widthKept(s, ["B"]) &&
        yUnchanged(s, ["B"]) &&
        isLegal(s.layout)
      );
    },
  },
  {
    id: "wire-slides",
    level: "Initiation",
    mode: "tiny_compact",
    check: (s) => {
      const d = s.instance;
      const afterW = objMap(d.run.layout).W;
      return (
        clean(s) &&
        s.touched.includes("W") &&
        unmoved(s, ["A", "B", "C"]) &&
        sameObj(objMap(s.layout).W, afterW) &&
        isLegal(s.layout)
      );
    },
  },
  {
    id: "compact-row-by-hand",
    level: "Initiation",
    mode: "tiny_compact",
    check: (s) => {
      const d = s.instance;
      const cur = objMap(s.layout);
      return (
        clean(s) &&
        s.touched.includes("B") &&
        s.touched.includes("C") &&
        unmoved(s, ["A", "W"]) &&
        gapBetween(s.layout, "A", "B", "x") === d.minGap &&
        gapBetween(s.layout, "B", "C", "x") === d.minGap &&
        cur.B.x0 >= cur.A.x1 &&
        cur.C.x0 >= cur.B.x1 &&
        widthKept(s, ["B", "C"]) &&
        yUnchanged(s, ["A", "B", "C", "W"]) &&
        isLegal(s.layout) &&
        layoutStats(s.layout).width === d.cellsOnlySpan
      );
    },
  },
  {
    id: "full-pass-by-hand",
    level: "Pratique",
    mode: "tiny_compact",
    check: (s) => {
      const d = s.instance;
      const ids = d.data.objects.map((o) => o.id);
      return (
        clean(s) &&
        ["B", "C", "W"].every((id) => s.touched.includes(id)) &&
        unmoved(s, ["A"]) &&
        layoutMatches(s.layout, d.run.layout) &&
        layoutStats(s.layout).width === d.run.after_span &&
        d.run.after_span < d.run.before_span &&
        yUnchanged(s, ids) &&
        isLegal(s.layout)
      );
    },
  },
  {
    id: "run-compact-x",
    level: "Pratique",
    mode: "tiny_compact",
    check: (s) =>
      cleanRun(s) && runFieldsMatch(s.lastRun, s.instance.run) && layoutMatches(s.layout, s.instance.run.layout),
  },
  {
    id: "run-twice-no-gain",
    level: "Pratique",
    mode: "tiny_compact",
    check: (s) =>
      cleanRun(s) && runFieldsMatch(s.lastRun, s.instance.rerun) && layoutMatches(s.layout, s.instance.run.layout),
  },
  {
    id: "pin-and-build",
    level: "Pratique",
    mode: "tiny_compact",
    check: (s) =>
      clean(s) &&
      s.pinned.includes("A") &&
      unmoved(s, ["A"]) &&
      ["B", "C", "W"].every((id) => s.touched.includes(id)) &&
      layoutMatches(s.layout, s.instance.run.layout) &&
      isLegal(s.layout),
  },
  {
    id: "touching-by-hand",
    level: "Approfondissement",
    mode: "touching",
    check: (s) => {
      const d = s.instance;
      const cur = objMap(s.layout);
      return (
        clean(s) &&
        s.touched.includes("B") &&
        unmoved(s, ["A"]) &&
        gapBetween(s.layout, "A", "B", "x") === d.minGap &&
        cur.B.x0 >= cur.A.x1 &&
        widthKept(s, ["B"]) &&
        yUnchanged(s, ["B"]) &&
        isLegal(s.layout) &&
        layoutStats(s.layout).width === d.run.after_span &&
        d.run.after_span > d.run.before_span
      );
    },
  },
  {
    id: "run-touching",
    level: "Approfondissement",
    mode: "touching",
    check: (s) =>
      cleanRun(s) &&
      runFieldsMatch(s.lastRun, s.instance.run) &&
      layoutMatches(s.layout, s.instance.run.layout) &&
      isLegal(s.layout) &&
      gapBetween(s.layout, "A", "B", "x") === s.instance.minGap,
  },
];

export const CHALLENGE_IDS = CHALLENGES.map((c) => c.id);
