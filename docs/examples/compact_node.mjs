// Helper of compact_1d_check.py --vs-node: a faithful JavaScript port of the written rules R1-R13
// in examples/compact_1d_check.py (NOT the upstream platform/assets/compaction-core.js, which has
// known DELTAs vs the Python twin — wire-bbox, half-up rounding, hardcoded constants; see
// tools/lab06-notes/GATE0_AUDIT.md). This port proves the written rules are unambiguous and
// portable: --vs-node deep-diffs this dump against the Python reference dump, exit 0 only at 0 DELTA.
//
//   node compact_node.mjs < request.json > answer.json
// request:  { instances: [{name, data}], probes: {rounding_values, handfed, quirk_b,
//             is_legal_cases, e4_graph} }        (built by build_vs_node_request in the checker)
// answer:   { instances: {name: golden}, probes: {...} }  — same shape as build_reference_dump.
//
// Porting notes (parity-critical):
//   - Python int() truncates toward zero  -> Math.trunc
//   - Python round() is half-EVEN         -> roundHalfEven below (Math.round is half-up: WRONG)
//   - Python sorted() is stable           -> explicit tie-break by file index (JS sort is stable
//                                             since ES2019, but the tie-break makes it explicit)
//   - edge order: size edges in file order, then gap edges in pair-loop order, then anchor edges
//     in file order — identical on both sides, compared as an ordered list.
import fs from "node:fs";

// R8: Python round() half-even. Math.round(-0.5) is -0 and Math.round(2.5) is 3 (half-up) — do not use.
function roundHalfEven(x) {
  const floor = Math.floor(x);
  const diff = x - floor;
  if (diff > 0.5) return floor + 1;
  if (diff < 0.5) return floor;
  return floor % 2 === 0 ? floor : floor + 1; // exactly .5: round to even
}

// R6: Python int() truncates toward zero.
const trunc = (v) => Math.trunc(v);

const clone = (o) => JSON.parse(JSON.stringify(o));

function bboxOf(objs) {
  if (objs.length === 0) return { x0: 0, y0: 0, x1: 0, y1: 0 };
  return {
    x0: Math.min(...objs.map((o) => trunc(o.x0))),
    y0: Math.min(...objs.map((o) => trunc(o.y0))),
    x1: Math.max(...objs.map((o) => trunc(o.x1))),
    y1: Math.max(...objs.map((o) => trunc(o.y1))),
  };
}

// R1: zero-HEIGHT object counts as height 1 (zero width counts as 0).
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

// R1: bbox/span over ALL objects (cells and wires).
function layoutStats(data) {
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

// R2: L_<id>/R_<id> on x, B_<id>/T_<id> on y.
function edgeNodes(id, axis) {
  return axis === "x" ? [`L_${id}`, `R_${id}`] : [`B_${id}`, `T_${id}`];
}

// R6: int-cast [lo, hi] on the axis.
function interval(o, axis) {
  return axis === "x" ? [trunc(o.x0), trunc(o.x1)] : [trunc(o.y0), trunc(o.y1)];
}

// R4: STRICT overlap of the projections on the orthogonal axis.
function projectsOverlap(a, b, axis) {
  if (axis === "x") return trunc(a.y0) < trunc(b.y1) && trunc(b.y0) < trunc(a.y1);
  return trunc(a.x0) < trunc(b.x1) && trunc(b.x0) < trunc(a.x1);
}

// R2-R6 + R13: nodes, size edges, gap edges (first-overlap-only break), chip anchor.
function buildConstraintGraph(data, axis = "x") {
  const objs = data.objects.filter((o) => o.kind !== "wire" || axis === "x").map((o) => ({ ...o }));
  const gap = trunc(data.min_gap ?? 1);
  const edges = [];
  const nodes = new Set();
  for (const o of objs) {
    // R3 size edges, file order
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

// R7: Bellman-Ford longest paths; epsilon 1e-12; cap len(edges)+len(nodes)+1; SRC_* forced to 0.
function longestPathCompact(graph) {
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

// R8: return a NEW layout with the chosen axis rewritten; round-HALF-EVEN; input never modified.
function applyAxisPositions(layout, axis, positions) {
  const data = clone(layout);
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

// The 1-D pass as a whole: graph -> longest path -> rewrite -> before/after span -> improved (R9 strict).
function compact1d(layout, axis = "x") {
  let data = clone(layout);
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
    improved: after[key] < before[key],
  };
}

// R10: separation between two objects on an axis.
function gapBetween(layout, aId, bId, axis = "x") {
  const objs = Object.fromEntries(layout.objects.map((o) => [o.id, o]));
  const a = objs[aId];
  const b = objs[bId];
  if (axis === "x") return Math.max(0, Math.max(trunc(b.x0) - trunc(a.x1), trunc(a.x0) - trunc(b.x1)));
  return Math.max(0, Math.max(trunc(b.y0) - trunc(a.y1), trunc(a.y0) - trunc(b.y1)));
}

// R12: pairwise over NON-wire rects; equality at exactly min_gap passes; diagonal near-miss not caught.
function isLegal(layout, minGap = null) {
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

// The object pairs that received a gap edge, in edge order: [[left_id, right_id], ...].
function gapPairs(graph, axis = "x") {
  const [loP, hiP] = axis === "x" ? ["L_", "R_"] : ["B_", "T_"];
  const pairs = [];
  for (const [dst, src] of graph.edges) {
    if (dst.startsWith(loP) && src.startsWith(hiP)) {
      pairs.push([src.slice(hiP.length), dst.slice(loP.length)]);
    }
  }
  return pairs;
}

function pickObj(o) {
  const r = { id: o.id, x0: o.x0, y0: o.y0, x1: o.x1, y1: o.y1, kind: o.kind };
  if (o.layer !== undefined) r.layer = o.layer;
  return r;
}

function normPositions(p) {
  return Object.fromEntries(Object.keys(p).sort().map((k) => [k, p[k]]));
}

// ---- dump builders: same shape as compute_instance_golden / compute_probes_golden in the checker ----
function computeInstanceGolden(inst) {
  const data = inst.data;
  const stats = layoutStats(data);
  const graph = buildConstraintGraph(data, "x");
  const lp = longestPathCompact(graph);
  const r = compact1d(data, "x");
  const beforeObjs = Object.fromEntries(data.objects.map((o) => [o.id, o]));
  const afterObjs = Object.fromEntries(r.layout.objects.map((o) => [o.id, o]));
  const gaps = gapPairs(graph, "x").map(([a, b]) => ({
    pair: [a, b],
    before: gapBetween(data, a, b, "x"),
    after: gapBetween(r.layout, a, b, "x"),
  }));
  const yUntouched = Object.keys(beforeObjs).every(
    (i) => beforeObjs[i].y0 === afterObjs[i].y0 && beforeObjs[i].y1 === afterObjs[i].y1,
  );
  return {
    stats: {
      bbox: { ...stats.bbox },
      width: stats.width,
      height: stats.height,
      chip_width: stats.chip_width,
      chip_height: stats.chip_height,
      object_area: stats.object_area,
      whitespace: stats.whitespace,
      object_count: stats.object_count,
    },
    graph_x: {
      nodes: [...graph.nodes],
      edges: graph.edges.map((e) => [e[0], e[1], e[2]]),
      constraint_count: graph.edges.length,
      min_gap: graph.min_gap,
    },
    longest_path_x: normPositions(lp),
    compact_x: {
      before_span: r.before_span,
      after_span: r.after_span,
      improved: r.improved,
      constraint_count: r.constraint_count,
      positions: normPositions(r.positions),
      objects: r.layout.objects.map(pickObj),
    },
    gaps,
    y_untouched: yUntouched,
    legal_before: isLegal(data),
    legal_after: isLegal(r.layout),
  };
}

function computeProbesGolden(probes) {
  const hand = applyAxisPositions(probes.handfed.layout, "x", probes.handfed.positions);
  const handfed = Object.fromEntries(hand.objects.map((o) => [o.id, [o.x0, o.x1]]));
  const qb = probes.quirk_b.layout;
  const gQb = buildConstraintGraph(qb, "x");
  const rQb = compact1d(qb, "x");
  const qbGapEdges = gQb.edges
    .filter((e) => e[0].startsWith("L_") && e[1].startsWith("R_"))
    .map((e) => [e[0], e[1], e[2]]);
  const il = {};
  for (const [name, objs] of Object.entries(probes.is_legal_cases.cases)) {
    il[name] = isLegal({ min_gap: 1, objects: objs }, probes.is_legal_cases.gap);
  }
  const e4 = longestPathCompact(probes.e4_graph);
  return {
    rounding: probes.rounding_values.map(roundHalfEven),
    handfed,
    quirk_b: {
      gap_edges: qbGapEdges,
      edge_count: gQb.edges.length,
      before_span: rQb.before_span,
      after_span: rQb.after_span,
      improved: rQb.improved,
      legal_after: isLegal(rQb.layout),
      objects: rQb.layout.objects.map(pickObj),
    },
    is_legal: il,
    e4: normPositions(e4),
  };
}

const req = JSON.parse(fs.readFileSync(0, "utf8"));
const out = { instances: {}, probes: computeProbesGolden(req.probes) };
for (const inst of req.instances || []) {
  out.instances[inst.name] = computeInstanceGolden(inst);
}
process.stdout.write(JSON.stringify(out));
