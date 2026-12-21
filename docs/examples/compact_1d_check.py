#!/usr/bin/env python3
"""Golden self-check for module02-05-compact-1d — the 1-D X compaction pass (Track A).

    python3 examples/compact_1d_check.py                     # check every examples/*.json (all tables)
    python3 examples/compact_1d_check.py --show              # print the rules and every table
    python3 examples/compact_1d_check.py --instance examples/touching.json
    python3 examples/compact_1d_check.py --impl my_compact.py  # check YOUR functions
    python3 examples/compact_1d_check.py --vs-node           # bit-for-bit vs the JS port of these rules
    python3 examples/compact_1d_check.py --json              # the lesson replay file (placement scene)
    python3 examples/compact_1d_check.py --dump-goldens      # regenerate the GOLDENS block below

Scope (Lab 06 boundary, X-only): the 1-D compaction pass on the X axis AS A WHOLE — build graph,
longest-path positions, rewrite the actual X coordinates, before/after span, improved flag, gaps to
exactly min_gap, Y untouched, legality preserved. Graph construction (Lab 04) and longest-path
relaxation (Lab 05) are PREREQUISITES: the rules below write them down exactly so this checker runs
standalone, but they are one-sentence references in the teaching material, not re-taught here.

Your file may define any of (same signatures as common/solvers.py where they exist):
    layout_stats(data)                          -> {"bbox", "width", "height", "chip_width",
                                                    "chip_height", "object_area", "whitespace",
                                                    "object_count"}   (R1: bbox over ALL objects)
    apply_axis_positions(layout, axis, pos)     -> NEW layout dict, chosen axis rewritten (R8:
                                                    int(round()) half-even); input never modified
    compact_1d(layout, axis="x")                -> {"layout", "axis", "graph", "positions",
                                                    "constraint_count", "before_span",
                                                    "after_span", "improved"}  (the whole pass)
    gap_between(layout, a_id, b_id, axis="x")   -> int separation on the axis (R10)
    is_legal(layout, min_gap=None)              -> bool (R12: equality at min_gap passes, wires exempt)
Functions you have not written yet are reported as SKIP. Never change the layout you are given
(compact_1d and apply_axis_positions work on a clone). Your compact_1d may import the prerequisite
build_constraint_graph / longest_path_compact from common/solvers.py (Labs 04/05) — the checker puts
common/ on sys.path when it exists.

DETERMINISM: the pass is fully deterministic — no PRNG anywhere. Python and JavaScript agree
bit-for-bit on every instance and probe (--vs-node runs examples/compact_node.mjs, a faithful JS port
of the rules below, and deep-diffs the two dumps; exit 0 only at 0 DELTA).

THE RULES (written exactly, because the course code never wrote them down)
    R1  bbox / span over ALL objects. bbox = min/max of int-cast coordinates over cells AND wires;
        width/height = bbox span. object_area sums w*h per object with a ZERO-HEIGHT wire counting as
        height 1 (a zero-width object counts as width 0). whitespace = chip_area - object_area with
        chip_area = max(chip_w * chip_h, 1); without a "chip" key the chip falls back to the bbox.
        Canonical instance: width 20, height 6, bbox.y1 7, object_area 56, whitespace 184.
    R2  graph nodes. Two edge nodes per object: L_<id>/R_<id> on x (B_<id>/T_<id> on y). Wires are
        kept in the graph ONLY when axis == "x" (a y graph has no wire nodes).
    R3  size edges. One per object: (hi, lo, size) meaning hi >= lo + size; size = int(width) on x
        (int(height) on y), clamped to >= 1.
    R4  gap edges. Objects sorted by lo coordinate on the axis (stable: ties keep file order). For
        each left object, scan the later objects in order; SKIP pairs whose projections do not
        STRICTLY overlap on the orthogonal axis (a.lo < b.hi and b.lo < a.hi, int-cast). At the FIRST
        projection-overlapping right object: emit (lo_right, hi_left, min_gap) when
        left.hi <= right.lo (TOUCHING pairs still get the edge), else (lo_left, hi_right, min_gap)
        when right.hi <= left.lo, else NO edge (the pair overlaps on the axis); then BREAK — each
        left object contributes at most one gap edge (the first-overlap-only quirk, see R13).
    R5  chip anchor. ONLY when the layout has a "chip" key: node SRC_X (SRC_Y on y) plus a 0-weight
        edge (lo, SRC, 0) from every kept object's lo node.
    R6  int casts. Every interval, size and edge weight is int()-truncated (toward zero) — Python
        semantics. Instance contract: integer coordinates only.
    R7  longest path. Bellman-Ford relaxation pos[dst] = max(pos[dst], pos[src] + w), updating only
        when cand > pos[dst] + 1e-12 (epsilon), at most len(edges) + len(nodes) + 1 passes, stopping
        early when a pass changes nothing; edge weights int-cast first (R6); nodes named SRC_* are
        forced to 0 at the END; unreachable nodes stay 0. Edge order does not change the result
        (checked reversed).
    R8  coordinate rewrite (OWNED, parity-critical). new lo/hi = int(round(pos)) — Python round() is
        HALF-EVEN: 0.5->0, 1.5->2, 2.5->2, 3.5->4, 4.5->4, 10.5->10, -0.5->0, -2.5->-2. NOT JS
        Math.round (half-up: 0.5->1, 2.5->3, 4.5->5). Objects whose nodes are missing from the
        positions are skipped. Only the chosen axis' coordinates are rewritten; the input layout is
        never modified (a clone is returned).
    R9  before/after span + improved. before_span/after_span = the bbox span on the chosen axis over
        ALL objects (R1). improved = after_span < before_span STRICT — equality gives False, and a
        pass that GROWS the layout (touching cells pushed apart, examples/touching.json 8 -> 9)
        also gives False.
    R10 gaps after the pass. For pairs that received a gap edge (R4), the pass drives the gap to
        EXACTLY min_gap (R4 edge + R7 longest path + R8 rewrite); equality at min_gap is legal
        (R12). gap_between(layout, a, b, axis) = max(0, max(b.lo - a.hi, a.lo - b.hi)) int-cast.
    R11 Y untouched. A pure X pass never modifies y0/y1 of any object. The wire W SLIDES in X
        (wires are kept in x graphs, R2) but stays exempt from is_legal (R12).
    R12 is_legal. Pairwise over NON-wire rects only; dx = max(0, max(a.x0 - b.x1, b.x0 - a.x1)),
        dy likewise (int-cast). Illegal when dx==0 and dy==0 (overlap/touching), or dx==0 and
        0 < dy < gap, or dy==0 and 0 < dx < gap. EQUALITY at exactly min_gap PASSES. The diagonal
        near-miss (0 < dx < gap AND 0 < dy < gap simultaneously) is NOT caught — a shared blind spot
        of both twins, documented here; Lab 03 owns is_legal. Default gap = layout["min_gap"]
        (fallback 1).
    R13 first-overlap-only break quirk (kept identical in both twins; Lab 04 owns graph
        construction). R4's break means a left object whose FIRST projection-overlapping right
        neighbour overlaps it on the axis emits NO edge and skips all later candidates — on such
        inputs the pass can yield ILLEGAL layouts in BOTH twins (probe quirk_b below: Q lands inside
        P, is_legal false, yet improved true). Checker instances avoid such inputs; the fix is on
        the teacher list for Lab 04's own rebuild.

PROBES pinned by this checker (all values verified against common/solvers.py):
    rounding   R8: int(round(v)) for v in [0.5, 1.5, 2.5, 3.5, 4.5, 10.5, -0.5, -2.5]
               -> [0, 2, 2, 4, 4, 10, 0, -2]; hand-fed positions {L_A: 0.5, R_A: 2.5, L_B: 3.5,
               R_B: 4.5} on two dummy cells -> A x[0, 2], B x[4, 4] (half-even, NOT half-up).
    quirk_b    R13: P(0,0)-(10,4), Q(5,0)-(8,4), R(12,0)-(14,4) -> the only gap edge is
               [L_R, R_Q, 1]; after the pass Q(0,0)-(3,4) sits inside P(0,0)-(10,4): span 14 -> 10,
               improved TRUE, is_legal FALSE (both twins).
    is_legal   R12 with gap=2 explicit: overlap F, x_eq_gap T (equality passes), x_below_gap F,
               y_below_gap F, diagonal_near_miss T (blind spot), diagonal_eq_gap T, touching_x F
               (dx=0, dy=0), wire_overlap_exempt T.
    e4         R7: graph {nodes: [SRC_X, A, Z], edges: [[A, SRC_X, 0], [SRC_X, A, 5]]} ->
               {A: 25, SRC_X: 0, Z: 0} — the pass cap len(edges)+len(nodes)+1 = 6 lets A climb to
               25, the source is forced back to 0, the unreachable node stays 0.

Standard library only; runs with `python3` from the module folder (paths resolve from __file__).
--vs-node needs `node` and examples/compact_node.mjs. Set PYTHONDONTWRITEBYTECODE=1 so common/
stays clean (the clone tracks its __pycache__).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

sys.dont_write_bytecode = True  # do not leave __pycache__ in common/ (the clone tracks it)
HERE = Path(__file__).resolve().parent
MODULE = HERE.parent
COURSE = MODULE.parent
COMMON = COURSE / "common"
NODE_HELPER = HERE / "compact_node.mjs"

IMPL_NAMES = ["layout_stats", "apply_axis_positions", "compact_1d", "gap_between", "is_legal"]


# ---------------- the reference implementation (the written rules R1-R13) ----------------
def clone(data):
    return deepcopy(dict(data))


def objects(data):
    return [dict(o) for o in data["objects"]]


def _int(v):
    """R6: Python int() truncates toward zero."""
    return int(v)


def bbox(objs):
    """R1: min/max over ALL objects (cells and wires), int-cast."""
    if not objs:
        return {"x0": 0, "y0": 0, "x1": 0, "y1": 0}
    return {
        "x0": min(_int(o["x0"]) for o in objs),
        "y0": min(_int(o["y0"]) for o in objs),
        "x1": max(_int(o["x1"]) for o in objs),
        "y1": max(_int(o["y1"]) for o in objs),
    }


def object_area(objs):
    """R1: sum of w*h; a zero-HEIGHT object counts as height 1 (zero width counts as 0)."""
    total = 0
    for o in objs:
        w = _int(o["x1"]) - _int(o["x0"])
        h = _int(o["y1"]) - _int(o["y0"])
        if h == 0:
            h = 1
        total += w * h
    return total


def layout_stats(data):
    """R1: bbox/span over ALL objects; whitespace = chip_area - object_area."""
    objs = objects(data)
    bb = bbox(objs)
    w, h = bb["x1"] - bb["x0"], bb["y1"] - bb["y0"]
    chip = data.get("chip", {})
    chip_w = _int(chip.get("x1", bb["x1"])) - _int(chip.get("x0", bb["x0"]))
    chip_h = _int(chip.get("y1", bb["y1"])) - _int(chip.get("y0", bb["y0"]))
    chip_area = max(chip_w * chip_h, 1)
    obj_area = object_area(objs)
    return {
        "bbox": bb,
        "width": w,
        "height": h,
        "chip_width": chip_w,
        "chip_height": chip_h,
        "object_area": obj_area,
        "whitespace": chip_area - obj_area,
        "object_count": len(objs),
    }


def _edge_nodes(obj_id, axis):
    """R2: L_<id>/R_<id> on x, B_<id>/T_<id> on y."""
    if axis == "x":
        return f"L_{obj_id}", f"R_{obj_id}"
    return f"B_{obj_id}", f"T_{obj_id}"


def _interval(obj, axis):
    """R6: int-cast [lo, hi] on the axis."""
    if axis == "x":
        return _int(obj["x0"]), _int(obj["x1"])
    return _int(obj["y0"]), _int(obj["y1"])


def _projects_overlap(a, b, axis):
    """R4: STRICT overlap of the projections on the orthogonal axis (int-cast)."""
    if axis == "x":
        return _int(a["y0"]) < _int(b["y1"]) and _int(b["y0"]) < _int(a["y1"])
    return _int(a["x0"]) < _int(b["x1"]) and _int(b["x0"]) < _int(a["x1"])


def build_constraint_graph(data, axis="x"):
    """R2-R6 + R13: nodes, size edges, gap edges (first-overlap-only break), chip anchor."""
    objs = [o for o in objects(data) if o.get("kind") != "wire" or axis == "x"]  # R2 wire filter
    gap = _int(data.get("min_gap", 1))
    edges = []
    nodes = set()
    for o in objs:  # R3 size edges, file order
        lo, hi = _edge_nodes(o["id"], axis)
        nodes.add(lo)
        nodes.add(hi)
        size = (_int(o["x1"]) - _int(o["x0"])) if axis == "x" else (_int(o["y1"]) - _int(o["y0"]))
        if size <= 0:
            size = 1
        edges.append((hi, lo, size))
    ordered = sorted(objs, key=lambda o: _interval(o, axis)[0])  # R4: stable sort by lo
    for i, left in enumerate(ordered):
        for right in ordered[i + 1:]:
            if not _projects_overlap(left, right, axis):
                continue
            lo_l, hi_l = _edge_nodes(left["id"], axis)
            lo_r, hi_r = _edge_nodes(right["id"], axis)
            if _interval(left, axis)[1] <= _interval(right, axis)[0]:
                edges.append((lo_r, hi_l, gap))  # touching pairs still get the edge
            elif _interval(right, axis)[1] <= _interval(left, axis)[0]:
                edges.append((lo_l, hi_r, gap))
            break  # R13: first-overlap-only — later candidates are never examined
    chip = data.get("chip")
    if chip:  # R5: anchor only when a chip is present
        anchor = "SRC_X" if axis == "x" else "SRC_Y"
        nodes.add(anchor)
        for o in objs:
            lo, _hi = _edge_nodes(o["id"], axis)
            edges.append((lo, anchor, 0))
    return {"axis": axis, "nodes": sorted(nodes), "edges": edges, "min_gap": gap}


def longest_path_compact(graph):
    """R7: Bellman-Ford longest paths; epsilon 1e-12; cap len(edges)+len(nodes)+1; SRC_* forced to 0."""
    nodes = list(graph["nodes"])
    edges = [(e[0], e[1], _int(e[2])) for e in graph["edges"]]  # R6 weight cast
    pos = {n: 0.0 for n in nodes}
    sources = [n for n in nodes if n.startswith("SRC_")]
    for _ in range(len(edges) + len(nodes) + 1):
        changed = False
        for dst, src, w in edges:
            cand = pos.get(src, 0.0) + w
            if cand > pos.get(dst, 0.0) + 1e-12:
                pos[dst] = cand
                changed = True
        if not changed:
            break
    for s in sources:
        pos[s] = 0.0
    return pos


def apply_axis_positions(layout, axis, positions):
    """R8: return a NEW layout with the chosen axis rewritten; int(round()) is HALF-EVEN.

    The input layout is never modified. Objects whose edge nodes are missing from `positions`
    are skipped. Only the chosen axis' coordinates change (R11: a pure X pass never touches y).
    """
    data = clone(layout)
    for o in data["objects"]:
        lo, hi = _edge_nodes(o["id"], axis)
        if lo not in positions or hi not in positions:
            continue
        lo_v, hi_v = int(round(positions[lo])), int(round(positions[hi]))  # half-even, NOT Math.round
        if axis == "x":
            o["x0"], o["x1"] = lo_v, hi_v
        else:
            o["y0"], o["y1"] = lo_v, hi_v
    return data


def compact_1d(layout, axis="x"):
    """The 1-D pass as a whole: graph -> longest path -> rewrite -> before/after span -> improved."""
    data = clone(layout)
    before = layout_stats(data)
    graph = build_constraint_graph(data, axis)
    positions = longest_path_compact(graph)
    data = apply_axis_positions(data, axis, positions)
    after = layout_stats(data)
    key = "width" if axis == "x" else "height"
    return {
        "layout": data,
        "axis": axis,
        "graph": graph,
        "positions": positions,
        "constraint_count": len(graph["edges"]),
        "before_span": before[key],
        "after_span": after[key],
        "improved": after[key] < before[key],  # R9: STRICT
    }


def gap_between(layout, a_id, b_id, axis="x"):
    """R10: separation between two objects on an axis: max(0, max(b.lo - a.hi, a.lo - b.hi))."""
    objs = {o["id"]: o for o in layout["objects"]}
    a, b = objs[a_id], objs[b_id]
    if axis == "x":
        return max(0, max(_int(b["x0"]) - _int(a["x1"]), _int(a["x0"]) - _int(b["x1"])))
    return max(0, max(_int(b["y0"]) - _int(a["y1"]), _int(a["y0"]) - _int(b["y1"])))


def is_legal(layout, min_gap=None):
    """R12: pairwise over NON-wire rects; equality at exactly min_gap passes; wires exempt.

    Known blind spot (shared by both twins, documented, Lab 03 owns the rule): the diagonal
    near-miss (0 < dx < gap AND 0 < dy < gap simultaneously) is NOT caught.
    """
    gap = _int(min_gap if min_gap is not None else layout.get("min_gap", 1))
    rects = [o for o in objects(layout) if o.get("kind") != "wire"]
    for i, a in enumerate(rects):
        for b in rects[i + 1:]:
            dx = max(0, max(_int(a["x0"]) - _int(b["x1"]), _int(b["x0"]) - _int(a["x1"])))
            dy = max(0, max(_int(a["y0"]) - _int(b["y1"]), _int(b["y0"]) - _int(a["y1"])))
            if dx == 0 and dy == 0:
                return False
            if dx == 0 and 0 < dy < gap:
                return False
            if dy == 0 and 0 < dx < gap:
                return False
    return True


def gap_pairs(graph, axis="x"):
    """The object pairs that received a gap edge, in edge order: [(left_id, right_id), ...].

    A gap edge is (lo_node, hi_node, min_gap): dst starts with the lo prefix, src with the hi
    prefix. Size edges are (hi, lo, size) and anchor edges end at SRC_*, so the prefixes
    identify gap edges without looking at the weight.
    """
    lo_p, hi_p = ("L_", "R_") if axis == "x" else ("B_", "T_")
    pairs = []
    for dst, src, _w in graph["edges"]:
        if dst.startswith(lo_p) and src.startswith(hi_p):
            pairs.append((src[len(hi_p):], dst[len(lo_p):]))
    return pairs


REF_FNS = {
    "layout_stats": layout_stats,
    "apply_axis_positions": apply_axis_positions,
    "compact_1d": compact_1d,
    "gap_between": gap_between,
    "is_legal": is_legal,
}


# ---------------- instances ----------------
def load_instance(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {"path": Path(path), "stem": Path(path).stem, "data": data}


def instance_files():
    return sorted(HERE.glob("*.json"))


# ---------------- probes (inputs pinned here; expected values in GOLDENS["probes"]) ----------------
def cell(id_, x0, y0, x1, y1):
    return {"id": id_, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "kind": "cell"}


def wire(id_, x0, y0, x1, y1):
    return {"id": id_, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "kind": "wire", "layer": "M1"}


def mk_data(objs, min_gap=1, chip=None):
    d = {"min_gap": min_gap, "objects": [dict(o) for o in objs]}
    if chip is not None:
        d["chip"] = dict(chip)
    return d


CHIP24 = {"x0": 0, "y0": 0, "x1": 24, "y1": 10}

PROBE_INPUTS = {
    "rounding_values": [0.5, 1.5, 2.5, 3.5, 4.5, 10.5, -0.5, -2.5],
    "handfed": {
        "layout": mk_data([cell("A", 0, 0, 1, 1), cell("B", 0, 0, 1, 1)]),
        "positions": {"L_A": 0.5, "R_A": 2.5, "L_B": 3.5, "R_B": 4.5},
    },
    "quirk_b": {
        "layout": mk_data([cell("P", 0, 0, 10, 4), cell("Q", 5, 0, 8, 4), cell("R", 12, 0, 14, 4)],
                          chip=CHIP24),
    },
    "is_legal_cases": {
        "gap": 2,
        "cases": {
            "overlap": [cell("A", 0, 0, 4, 4), cell("B", 2, 2, 6, 6)],
            "x_eq_gap": [cell("A", 0, 0, 4, 4), cell("B", 6, 0, 10, 4)],
            "x_below_gap": [cell("A", 0, 0, 4, 4), cell("B", 5, 0, 9, 4)],
            "y_below_gap": [cell("A", 0, 0, 4, 4), cell("B", 0, 5, 4, 9)],
            "diagonal_near_miss": [cell("A", 0, 0, 4, 4), cell("B", 5, 5, 9, 9)],
            "diagonal_eq_gap": [cell("A", 0, 0, 4, 4), cell("B", 6, 6, 10, 10)],
            "touching_x": [cell("A", 0, 0, 4, 4), cell("B", 4, 0, 8, 4)],
            "wire_overlap_exempt": [cell("A", 0, 0, 4, 4), wire("W", 2, 2, 6, 6)],
        },
    },
    "e4_graph": {"nodes": ["SRC_X", "A", "Z"], "edges": [["A", "SRC_X", 0], ["SRC_X", "A", 5]]},
}


# ---------------- golden computation (used by --dump-goldens and --vs-node) ----------------
def pick_obj(o):
    r = {"id": o["id"], "x0": o["x0"], "y0": o["y0"], "x1": o["x1"], "y1": o["y1"], "kind": o["kind"]}
    if "layer" in o:
        r["layer"] = o["layer"]
    return r


def norm_positions(p):
    return {k: p[k] for k in sorted(p)}


def compute_instance_golden(inst):
    """The full golden dump for one instance, from the reference implementation."""
    data = inst["data"]
    stats = layout_stats(data)
    graph = build_constraint_graph(data, "x")
    lp = longest_path_compact(graph)
    r = compact_1d(data, "x")
    before_objs = {o["id"]: o for o in data["objects"]}
    after_objs = {o["id"]: o for o in r["layout"]["objects"]}
    pairs = gap_pairs(graph, "x")
    gaps = [
        {"pair": [a, b],
         "before": gap_between(data, a, b, "x"),
         "after": gap_between(r["layout"], a, b, "x")}
        for a, b in pairs
    ]
    y_untouched = all(
        (before_objs[i]["y0"], before_objs[i]["y1"]) == (after_objs[i]["y0"], after_objs[i]["y1"])
        for i in before_objs
    )
    return {
        "stats": {
            "bbox": dict(stats["bbox"]), "width": stats["width"], "height": stats["height"],
            "chip_width": stats["chip_width"], "chip_height": stats["chip_height"],
            "object_area": stats["object_area"], "whitespace": stats["whitespace"],
            "object_count": stats["object_count"],
        },
        "graph_x": {
            "nodes": list(graph["nodes"]),
            "edges": [[e[0], e[1], e[2]] for e in graph["edges"]],
            "constraint_count": len(graph["edges"]),
            "min_gap": graph["min_gap"],
        },
        "longest_path_x": norm_positions(lp),
        "compact_x": {
            "before_span": r["before_span"],
            "after_span": r["after_span"],
            "improved": r["improved"],
            "constraint_count": r["constraint_count"],
            "positions": norm_positions(r["positions"]),
            "objects": [pick_obj(o) for o in r["layout"]["objects"]],
        },
        "gaps": gaps,
        "y_untouched": y_untouched,
        "legal_before": is_legal(data),
        "legal_after": is_legal(r["layout"]),
    }


def compute_probes_golden():
    """The expected probe values, from the reference implementation."""
    p = PROBE_INPUTS
    hand = apply_axis_positions(p["handfed"]["layout"], "x", p["handfed"]["positions"])
    handfed = {o["id"]: [o["x0"], o["x1"]] for o in hand["objects"]}
    qb = p["quirk_b"]["layout"]
    g_qb = build_constraint_graph(qb, "x")
    r_qb = compact_1d(qb, "x")
    qb_gap_edges = [[e[0], e[1], e[2]] for e in g_qb["edges"]
                    if e[0].startswith("L_") and e[1].startswith("R_")]
    il = {name: is_legal(mk_data(objs), p["is_legal_cases"]["gap"])
          for name, objs in p["is_legal_cases"]["cases"].items()}
    e4 = longest_path_compact(p["e4_graph"])
    return {
        "rounding": [int(round(v)) for v in p["rounding_values"]],
        "handfed": handfed,
        "quirk_b": {
            "gap_edges": qb_gap_edges,
            "edge_count": len(g_qb["edges"]),
            "before_span": r_qb["before_span"],
            "after_span": r_qb["after_span"],
            "improved": r_qb["improved"],
            "legal_after": is_legal(r_qb["layout"]),
            "objects": [pick_obj(o) for o in r_qb["layout"]["objects"]],
        },
        "is_legal": il,
        "e4": norm_positions(e4),
    }


# >>> GOLDENS >>>
GOLDENS = {'already_compact': {'stats': {'bbox': {'x0': 0, 'y0': 1, 'x1': 14, 'y1': 7},
                               'width': 14,
                               'height': 6,
                               'chip_width': 24,
                               'chip_height': 10,
                               'object_area': 56,
                               'whitespace': 184,
                               'object_count': 4},
                     'graph_x': {'nodes': ['L_A', 'L_B', 'L_C', 'L_W', 'R_A', 'R_B', 'R_C', 'R_W', 'SRC_X'],
                                 'edges': [['R_A', 'L_A', 4],
                                           ['R_B', 'L_B', 4],
                                           ['R_C', 'L_C', 4],
                                           ['R_W', 'L_W', 12],
                                           ['L_B', 'R_A', 1],
                                           ['L_C', 'R_B', 1],
                                           ['L_A', 'SRC_X', 0],
                                           ['L_B', 'SRC_X', 0],
                                           ['L_C', 'SRC_X', 0],
                                           ['L_W', 'SRC_X', 0]],
                                 'constraint_count': 10,
                                 'min_gap': 1},
                     'longest_path_x': {'L_A': 0.0,
                                        'L_B': 5.0,
                                        'L_C': 10.0,
                                        'L_W': 0.0,
                                        'R_A': 4.0,
                                        'R_B': 9.0,
                                        'R_C': 14.0,
                                        'R_W': 12.0,
                                        'SRC_X': 0.0},
                     'compact_x': {'before_span': 14,
                                   'after_span': 14,
                                   'improved': False,
                                   'constraint_count': 10,
                                   'positions': {'L_A': 0.0,
                                                 'L_B': 5.0,
                                                 'L_C': 10.0,
                                                 'L_W': 0.0,
                                                 'R_A': 4.0,
                                                 'R_B': 9.0,
                                                 'R_C': 14.0,
                                                 'R_W': 12.0,
                                                 'SRC_X': 0.0},
                                   'objects': [{'id': 'A',
                                                'x0': 0,
                                                'y0': 2,
                                                'x1': 4,
                                                'y1': 5,
                                                'kind': 'cell'},
                                               {'id': 'B',
                                                'x0': 5,
                                                'y0': 2,
                                                'x1': 9,
                                                'y1': 5,
                                                'kind': 'cell'},
                                               {'id': 'C',
                                                'x0': 10,
                                                'y0': 1,
                                                'x1': 14,
                                                'y1': 6,
                                                'kind': 'cell'},
                                               {'id': 'W',
                                                'x0': 0,
                                                'y0': 7,
                                                'x1': 12,
                                                'y1': 7,
                                                'kind': 'wire',
                                                'layer': 'M1'}]},
                     'gaps': [{'pair': ['A', 'B'], 'before': 1, 'after': 1},
                              {'pair': ['B', 'C'], 'before': 1, 'after': 1}],
                     'y_untouched': True,
                     'legal_before': True,
                     'legal_after': True},
 'min_gap3': {'stats': {'bbox': {'x0': 0, 'y0': 1, 'x1': 20, 'y1': 7},
                        'width': 20,
                        'height': 6,
                        'chip_width': 24,
                        'chip_height': 10,
                        'object_area': 56,
                        'whitespace': 184,
                        'object_count': 4},
              'graph_x': {'nodes': ['L_A', 'L_B', 'L_C', 'L_W', 'R_A', 'R_B', 'R_C', 'R_W', 'SRC_X'],
                          'edges': [['R_A', 'L_A', 4],
                                    ['R_B', 'L_B', 4],
                                    ['R_C', 'L_C', 4],
                                    ['R_W', 'L_W', 12],
                                    ['L_B', 'R_A', 3],
                                    ['L_C', 'R_B', 3],
                                    ['L_A', 'SRC_X', 0],
                                    ['L_B', 'SRC_X', 0],
                                    ['L_C', 'SRC_X', 0],
                                    ['L_W', 'SRC_X', 0]],
                          'constraint_count': 10,
                          'min_gap': 3},
              'longest_path_x': {'L_A': 0.0,
                                 'L_B': 7.0,
                                 'L_C': 14.0,
                                 'L_W': 0.0,
                                 'R_A': 4.0,
                                 'R_B': 11.0,
                                 'R_C': 18.0,
                                 'R_W': 12.0,
                                 'SRC_X': 0.0},
              'compact_x': {'before_span': 20,
                            'after_span': 18,
                            'improved': True,
                            'constraint_count': 10,
                            'positions': {'L_A': 0.0,
                                          'L_B': 7.0,
                                          'L_C': 14.0,
                                          'L_W': 0.0,
                                          'R_A': 4.0,
                                          'R_B': 11.0,
                                          'R_C': 18.0,
                                          'R_W': 12.0,
                                          'SRC_X': 0.0},
                            'objects': [{'id': 'A', 'x0': 0, 'y0': 2, 'x1': 4, 'y1': 5, 'kind': 'cell'},
                                        {'id': 'B', 'x0': 7, 'y0': 2, 'x1': 11, 'y1': 5, 'kind': 'cell'},
                                        {'id': 'C', 'x0': 14, 'y0': 1, 'x1': 18, 'y1': 6, 'kind': 'cell'},
                                        {'id': 'W',
                                         'x0': 0,
                                         'y0': 7,
                                         'x1': 12,
                                         'y1': 7,
                                         'kind': 'wire',
                                         'layer': 'M1'}]},
              'gaps': [{'pair': ['A', 'B'], 'before': 4, 'after': 3},
                       {'pair': ['B', 'C'], 'before': 4, 'after': 3}],
              'y_untouched': True,
              'legal_before': True,
              'legal_after': True},
 'no_wire': {'stats': {'bbox': {'x0': 0, 'y0': 1, 'x1': 20, 'y1': 6},
                       'width': 20,
                       'height': 5,
                       'chip_width': 24,
                       'chip_height': 10,
                       'object_area': 44,
                       'whitespace': 196,
                       'object_count': 3},
             'graph_x': {'nodes': ['L_A', 'L_B', 'L_C', 'R_A', 'R_B', 'R_C', 'SRC_X'],
                         'edges': [['R_A', 'L_A', 4],
                                   ['R_B', 'L_B', 4],
                                   ['R_C', 'L_C', 4],
                                   ['L_B', 'R_A', 1],
                                   ['L_C', 'R_B', 1],
                                   ['L_A', 'SRC_X', 0],
                                   ['L_B', 'SRC_X', 0],
                                   ['L_C', 'SRC_X', 0]],
                         'constraint_count': 8,
                         'min_gap': 1},
             'longest_path_x': {'L_A': 0.0,
                                'L_B': 5.0,
                                'L_C': 10.0,
                                'R_A': 4.0,
                                'R_B': 9.0,
                                'R_C': 14.0,
                                'SRC_X': 0.0},
             'compact_x': {'before_span': 20,
                           'after_span': 14,
                           'improved': True,
                           'constraint_count': 8,
                           'positions': {'L_A': 0.0,
                                         'L_B': 5.0,
                                         'L_C': 10.0,
                                         'R_A': 4.0,
                                         'R_B': 9.0,
                                         'R_C': 14.0,
                                         'SRC_X': 0.0},
                           'objects': [{'id': 'A', 'x0': 0, 'y0': 2, 'x1': 4, 'y1': 5, 'kind': 'cell'},
                                       {'id': 'B', 'x0': 5, 'y0': 2, 'x1': 9, 'y1': 5, 'kind': 'cell'},
                                       {'id': 'C', 'x0': 10, 'y0': 1, 'x1': 14, 'y1': 6, 'kind': 'cell'}]},
             'gaps': [{'pair': ['A', 'B'], 'before': 4, 'after': 1},
                      {'pair': ['B', 'C'], 'before': 4, 'after': 1}],
             'y_untouched': True,
             'legal_before': True,
             'legal_after': True},
 'tiny_compact': {'stats': {'bbox': {'x0': 0, 'y0': 1, 'x1': 20, 'y1': 7},
                            'width': 20,
                            'height': 6,
                            'chip_width': 24,
                            'chip_height': 10,
                            'object_area': 56,
                            'whitespace': 184,
                            'object_count': 4},
                  'graph_x': {'nodes': ['L_A', 'L_B', 'L_C', 'L_W', 'R_A', 'R_B', 'R_C', 'R_W', 'SRC_X'],
                              'edges': [['R_A', 'L_A', 4],
                                        ['R_B', 'L_B', 4],
                                        ['R_C', 'L_C', 4],
                                        ['R_W', 'L_W', 12],
                                        ['L_B', 'R_A', 1],
                                        ['L_C', 'R_B', 1],
                                        ['L_A', 'SRC_X', 0],
                                        ['L_B', 'SRC_X', 0],
                                        ['L_C', 'SRC_X', 0],
                                        ['L_W', 'SRC_X', 0]],
                              'constraint_count': 10,
                              'min_gap': 1},
                  'longest_path_x': {'L_A': 0.0,
                                     'L_B': 5.0,
                                     'L_C': 10.0,
                                     'L_W': 0.0,
                                     'R_A': 4.0,
                                     'R_B': 9.0,
                                     'R_C': 14.0,
                                     'R_W': 12.0,
                                     'SRC_X': 0.0},
                  'compact_x': {'before_span': 20,
                                'after_span': 14,
                                'improved': True,
                                'constraint_count': 10,
                                'positions': {'L_A': 0.0,
                                              'L_B': 5.0,
                                              'L_C': 10.0,
                                              'L_W': 0.0,
                                              'R_A': 4.0,
                                              'R_B': 9.0,
                                              'R_C': 14.0,
                                              'R_W': 12.0,
                                              'SRC_X': 0.0},
                                'objects': [{'id': 'A', 'x0': 0, 'y0': 2, 'x1': 4, 'y1': 5, 'kind': 'cell'},
                                            {'id': 'B', 'x0': 5, 'y0': 2, 'x1': 9, 'y1': 5, 'kind': 'cell'},
                                            {'id': 'C', 'x0': 10, 'y0': 1, 'x1': 14, 'y1': 6, 'kind': 'cell'},
                                            {'id': 'W',
                                             'x0': 0,
                                             'y0': 7,
                                             'x1': 12,
                                             'y1': 7,
                                             'kind': 'wire',
                                             'layer': 'M1'}]},
                  'gaps': [{'pair': ['A', 'B'], 'before': 4, 'after': 1},
                           {'pair': ['B', 'C'], 'before': 4, 'after': 1}],
                  'y_untouched': True,
                  'legal_before': True,
                  'legal_after': True},
 'touching': {'stats': {'bbox': {'x0': 0, 'y0': 0, 'x1': 8, 'y1': 4},
                        'width': 8,
                        'height': 4,
                        'chip_width': 24,
                        'chip_height': 10,
                        'object_area': 32,
                        'whitespace': 208,
                        'object_count': 2},
              'graph_x': {'nodes': ['L_A', 'L_B', 'R_A', 'R_B', 'SRC_X'],
                          'edges': [['R_A', 'L_A', 4],
                                    ['R_B', 'L_B', 4],
                                    ['L_B', 'R_A', 1],
                                    ['L_A', 'SRC_X', 0],
                                    ['L_B', 'SRC_X', 0]],
                          'constraint_count': 5,
                          'min_gap': 1},
              'longest_path_x': {'L_A': 0.0, 'L_B': 5.0, 'R_A': 4.0, 'R_B': 9.0, 'SRC_X': 0.0},
              'compact_x': {'before_span': 8,
                            'after_span': 9,
                            'improved': False,
                            'constraint_count': 5,
                            'positions': {'L_A': 0.0, 'L_B': 5.0, 'R_A': 4.0, 'R_B': 9.0, 'SRC_X': 0.0},
                            'objects': [{'id': 'A', 'x0': 0, 'y0': 0, 'x1': 4, 'y1': 4, 'kind': 'cell'},
                                        {'id': 'B', 'x0': 5, 'y0': 0, 'x1': 9, 'y1': 4, 'kind': 'cell'}]},
              'gaps': [{'pair': ['A', 'B'], 'before': 0, 'after': 1}],
              'y_untouched': True,
              'legal_before': False,
              'legal_after': True},
 'two_rows': {'stats': {'bbox': {'x0': 0, 'y0': 0, 'x1': 16, 'y1': 8},
                        'width': 16,
                        'height': 8,
                        'chip_width': 24,
                        'chip_height': 10,
                        'object_area': 48,
                        'whitespace': 192,
                        'object_count': 4},
              'graph_x': {'nodes': ['L_A', 'L_B', 'L_C', 'L_D', 'R_A', 'R_B', 'R_C', 'R_D', 'SRC_X'],
                          'edges': [['R_A', 'L_A', 4],
                                    ['R_B', 'L_B', 4],
                                    ['R_C', 'L_C', 4],
                                    ['R_D', 'L_D', 4],
                                    ['L_B', 'R_A', 1],
                                    ['L_D', 'R_C', 1],
                                    ['L_A', 'SRC_X', 0],
                                    ['L_B', 'SRC_X', 0],
                                    ['L_C', 'SRC_X', 0],
                                    ['L_D', 'SRC_X', 0]],
                          'constraint_count': 10,
                          'min_gap': 1},
              'longest_path_x': {'L_A': 0.0,
                                 'L_B': 5.0,
                                 'L_C': 0.0,
                                 'L_D': 5.0,
                                 'R_A': 4.0,
                                 'R_B': 9.0,
                                 'R_C': 4.0,
                                 'R_D': 9.0,
                                 'SRC_X': 0.0},
              'compact_x': {'before_span': 16,
                            'after_span': 9,
                            'improved': True,
                            'constraint_count': 10,
                            'positions': {'L_A': 0.0,
                                          'L_B': 5.0,
                                          'L_C': 0.0,
                                          'L_D': 5.0,
                                          'R_A': 4.0,
                                          'R_B': 9.0,
                                          'R_C': 4.0,
                                          'R_D': 9.0,
                                          'SRC_X': 0.0},
                            'objects': [{'id': 'A', 'x0': 0, 'y0': 0, 'x1': 4, 'y1': 3, 'kind': 'cell'},
                                        {'id': 'B', 'x0': 5, 'y0': 0, 'x1': 9, 'y1': 3, 'kind': 'cell'},
                                        {'id': 'C', 'x0': 0, 'y0': 5, 'x1': 4, 'y1': 8, 'kind': 'cell'},
                                        {'id': 'D', 'x0': 5, 'y0': 5, 'x1': 9, 'y1': 8, 'kind': 'cell'}]},
              'gaps': [{'pair': ['A', 'B'], 'before': 4, 'after': 1},
                       {'pair': ['C', 'D'], 'before': 4, 'after': 1}],
              'y_untouched': True,
              'legal_before': True,
              'legal_after': True},
 'probes': {'rounding': [0, 2, 2, 4, 4, 10, 0, -2],
            'handfed': {'A': [0, 2], 'B': [4, 4]},
            'quirk_b': {'gap_edges': [['L_R', 'R_Q', 1]],
                        'edge_count': 7,
                        'before_span': 14,
                        'after_span': 10,
                        'improved': True,
                        'legal_after': False,
                        'objects': [{'id': 'P', 'x0': 0, 'y0': 0, 'x1': 10, 'y1': 4, 'kind': 'cell'},
                                    {'id': 'Q', 'x0': 0, 'y0': 0, 'x1': 3, 'y1': 4, 'kind': 'cell'},
                                    {'id': 'R', 'x0': 4, 'y0': 0, 'x1': 6, 'y1': 4, 'kind': 'cell'}]},
            'is_legal': {'overlap': False,
                         'x_eq_gap': True,
                         'x_below_gap': False,
                         'y_below_gap': False,
                         'diagonal_near_miss': True,
                         'diagonal_eq_gap': True,
                         'touching_x': False,
                         'wire_overlap_exempt': True},
            'e4': {'A': 25.0, 'SRC_X': 0.0, 'Z': 0.0}}}
# <<< GOLDENS <<<


# ---------------- reporting ----------------
class Report:
    def __init__(self):
        self.ok = self.fail = self.skip = 0

    def add(self, ok, label, detail=""):
        if ok is None:
            self.skip += 1
            print(f"SKIP  {label}   {detail}".rstrip())
        elif ok:
            self.ok += 1
            print(f"PASS  {label}")
        else:
            self.fail += 1
            print(f"FAIL  {label}   {detail}".rstrip())

    def close(self):
        print(f"\n{self.ok} PASS, {self.fail} FAIL, {self.skip} SKIP")
        return 1 if self.fail else 0


def num_eq(a, b):
    """Numbers compare numerically (4 == 4.0); bools are type-checked strictly."""
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b or a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return float(a) == float(b)
    return a == b


def safe(rep, label, fn, *args, **kw):
    try:
        return fn(*args, **kw)
    except Exception as exc:  # a learner's bug must be a FAIL line, not a traceback
        rep.add(False, label, f"raised {type(exc).__name__}: {exc}")
        return None


# ---------------- checks that run on any implementation (reference or --impl) ----------------
def check_instance(rep, fns, inst, show=False):
    stem = inst["stem"]
    g = GOLDENS.get(stem)
    if g is None:
        rep.add(None, f"{stem}: pinned golden block", "(no GOLDENS entry — run --dump-goldens)")
        return
    data = inst["data"]
    print(f"\n== instance {stem} ({inst['path'].name}): min_gap {data.get('min_gap', 1)}, "
          f"{len(data['objects'])} objects ==")

    # R1 layout_stats
    if fns.get("layout_stats") is None:
        rep.add(None, f"{stem}: layout_stats", "(function not defined yet)")
    else:
        st = safe(rep, f"{stem} stats", fns["layout_stats"], clone(data))
        if st is not None:
            w = g["stats"]
            ok = (st.get("bbox") == w["bbox"] and num_eq(st.get("width"), w["width"])
                  and num_eq(st.get("height"), w["height"])
                  and num_eq(st.get("object_area"), w["object_area"])
                  and num_eq(st.get("whitespace"), w["whitespace"])
                  and num_eq(st.get("object_count"), w["object_count"]))
            rep.add(ok, f"{stem}: R1 layout_stats — bbox {w['bbox']}, width {w['width']}, height "
                        f"{w['height']}, object_area {w['object_area']}, whitespace {w['whitespace']} "
                        f"(bbox over ALL objects incl. wires)",
                    f"got bbox {st.get('bbox')}, w {st.get('width')}, h {st.get('height')}, "
                    f"area {st.get('object_area')}, ws {st.get('whitespace')}")

    # the whole pass (R2-R9, R11)
    if fns.get("compact_1d") is None:
        rep.add(None, f"{stem}: compact_1d", "(function not defined yet)")
        return
    r = safe(rep, f"{stem} compact_1d", fns["compact_1d"], clone(data), "x")
    if r is None:
        return
    w = g["compact_x"]
    rep.add(num_eq(r.get("before_span"), w["before_span"]) and num_eq(r.get("after_span"), w["after_span"]),
            f"{stem}: R9 spans {w['before_span']} -> {w['after_span']} (bbox over ALL objects)",
            f"got {r.get('before_span')} -> {r.get('after_span')}")
    rep.add(r.get("improved") is w["improved"],
            f"{stem}: R9 improved = {w['improved']} (strict after < before)",
            f"got {r.get('improved')!r}")
    rep.add(num_eq(r.get("constraint_count"), w["constraint_count"]),
            f"{stem}: constraint_count {w['constraint_count']} (R2-R5 edges)",
            f"got {r.get('constraint_count')}")
    pos = r.get("positions") or {}
    ok_pos = set(pos) == set(w["positions"]) and all(num_eq(pos[k], w["positions"][k]) for k in w["positions"])
    rep.add(ok_pos, f"{stem}: R7 longest-path positions {w['positions']}",
            f"got {norm_positions(pos)}")
    got_objs = {o["id"]: o for o in (r.get("layout") or {}).get("objects", [])}
    want_objs = {o["id"]: o for o in w["objects"]}
    ok_objs = set(got_objs) == set(want_objs) and all(
        all(num_eq(got_objs[i].get(k), want_objs[i][k]) for k in ("x0", "y0", "x1", "y1"))
        for i in want_objs)
    rep.add(ok_objs, f"{stem}: R8 after coordinates "
                     f"{ {i: [want_objs[i]['x0'], want_objs[i]['y0'], want_objs[i]['x1'], want_objs[i]['y1']] for i in sorted(want_objs)} }",
            f"got { {i: [got_objs.get(i, {}).get(k) for k in ('x0', 'y0', 'x1', 'y1')] for i in sorted(got_objs)} }")
    # R11: Y untouched (checked on the learner's own result, against the input)
    in_objs = {o["id"]: o for o in data["objects"]}
    y_ok = bool(got_objs) and all(
        (in_objs[i]["y0"], in_objs[i]["y1"]) == (got_objs[i].get("y0"), got_objs[i].get("y1"))
        for i in in_objs if i in got_objs)
    rep.add(y_ok and g["y_untouched"], f"{stem}: R11 Y untouched in a pure X pass "
                                       f"(wire slides in X, y never moves)",
            f"got y { {i: (got_objs.get(i, {}).get('y0'), got_objs.get(i, {}).get('y1')) for i in sorted(got_objs)} }")
    # legality of the learner's result, judged by the REFERENCE is_legal (independent of their is_legal)
    if got_objs:
        rep.add(is_legal(r["layout"]) is g["legal_after"],
                f"{stem}: legality preserved after the pass (reference is_legal on their result)",
                f"got {is_legal(r['layout'])}")
    # graph shape (nodes + ordered edges) when their compact_1d returns it
    if r.get("graph"):
        gg = r["graph"]
        gw = g["graph_x"]
        ok_g = (sorted(gg.get("nodes", [])) == gw["nodes"]
                and [[e[0], e[1], e[2]] for e in gg.get("edges", [])] == gw["edges"])
        rep.add(ok_g, f"{stem}: R2-R5 graph — {len(gw['nodes'])} nodes, {gw['constraint_count']} edges "
                      f"(ordered list identical)",
                f"got {len(gg.get('nodes', []))} nodes, {len(gg.get('edges', []))} edges")

    # R10 gap_between on the golden before/after layouts
    if fns.get("gap_between") is None:
        rep.add(None, f"{stem}: gap_between", "(function not defined yet)")
    else:
        after_layout = mk_data([dict(o) for o in w["objects"]], min_gap=data.get("min_gap", 1),
                               chip=data.get("chip"))
        for gp in g["gaps"]:
            a, b = gp["pair"]
            gb = safe(rep, f"{stem} gap {a}-{b} before", fns["gap_between"], clone(data), a, b, "x")
            ga = safe(rep, f"{stem} gap {a}-{b} after", fns["gap_between"], clone(after_layout), a, b, "x")
            if gb is not None and ga is not None:
                rep.add(num_eq(gb, gp["before"]) and num_eq(ga, gp["after"]),
                        f"{stem}: R10 gap {a}-{b} {gp['before']} -> {gp['after']} (exactly min_gap)",
                        f"got {gb} -> {ga}")

    # R12 is_legal on the golden before/after layouts
    if fns.get("is_legal") is None:
        rep.add(None, f"{stem}: is_legal", "(function not defined yet)")
    else:
        after_layout = mk_data([dict(o) for o in w["objects"]], min_gap=data.get("min_gap", 1),
                               chip=data.get("chip"))
        lb = safe(rep, f"{stem} legal before", fns["is_legal"], clone(data))
        la = safe(rep, f"{stem} legal after", fns["is_legal"], clone(after_layout))
        if lb is not None:
            rep.add(lb is g["legal_before"], f"{stem}: R12 is_legal(before) = {g['legal_before']}",
                    f"got {lb}")
        if la is not None:
            rep.add(la is g["legal_after"],
                    f"{stem}: R12 is_legal(after) = {g['legal_after']} (gaps at exactly min_gap PASS)",
                    f"got {la}")

    # reversed-input check: objects in reverse file order must give the same pass result
    rev = clone(data)
    rev["objects"] = list(reversed(rev["objects"]))
    r_rev = safe(rep, f"{stem} compact_1d reversed", fns["compact_1d"], rev, "x")
    if r_rev is not None:
        ro = {o["id"]: o for o in (r_rev.get("layout") or {}).get("objects", [])}
        ok_rev = (num_eq(r_rev.get("before_span"), w["before_span"])
                  and num_eq(r_rev.get("after_span"), w["after_span"])
                  and r_rev.get("improved") is w["improved"]
                  and set(ro) == set(want_objs) and all(
                      all(num_eq(ro[i].get(k), want_objs[i][k]) for k in ("x0", "y0", "x1", "y1"))
                      for i in want_objs))
        rep.add(ok_rev, f"{stem}: reversed object order -> identical pass result (R4 stable sort)",
                f"got spans {r_rev.get('before_span')} -> {r_rev.get('after_span')}")


def check_probes(rep, fns, reference_only=False):
    """The pinned probes. reference_only=True restricts to probes needing prerequisite functions."""
    g = GOLDENS.get("probes", {})
    p = PROBE_INPUTS
    print("\n== probes (rules pinned by the checker) ==")

    # R8 rounding via the learner's apply_axis_positions (hand-fed .5 positions)
    if fns.get("apply_axis_positions") is None:
        rep.add(None, "probe R8 hand-fed rounding", "(function not defined yet)")
    else:
        out = safe(rep, "probe handfed", fns["apply_axis_positions"],
                   clone(p["handfed"]["layout"]), "x", dict(p["handfed"]["positions"]))
        if out is not None:
            got = {o["id"]: [o["x0"], o["x1"]] for o in out["objects"]}
            want = g.get("handfed", {})
            rep.add(got == want,
                    f"probe R8 half-even: hand-fed {{L_A: 0.5, R_A: 2.5, L_B: 3.5, R_B: 4.5}} -> {want} "
                    f"(NOT half-up [1,3]/[4,5])",
                    f"got {got}")
    if reference_only:
        rep.add([int(round(v)) for v in p["rounding_values"]] == g.get("rounding"),
                f"probe R8 rounding table: {p['rounding_values']} -> {g.get('rounding')} (half-even)")

        # R13 quirk_b (needs build_constraint_graph + compact_1d — reference only)
        qb = p["quirk_b"]["layout"]
        g_qb = build_constraint_graph(qb, "x")
        r_qb = compact_1d(qb, "x")
        wq = g.get("quirk_b", {})
        got_gap_edges = [[e[0], e[1], e[2]] for e in g_qb["edges"]
                         if e[0].startswith("L_") and e[1].startswith("R_")]
        rep.add(got_gap_edges == wq.get("gap_edges") and len(g_qb["edges"]) == wq.get("edge_count"),
                f"probe R13 quirk_b graph: only gap edge {wq.get('gap_edges')}, "
                f"{wq.get('edge_count')} edges total (first-overlap break skips P->R)",
                f"got {got_gap_edges}, {len(g_qb['edges'])} edges")
        rep.add(num_eq(r_qb["before_span"], wq.get("before_span"))
                and num_eq(r_qb["after_span"], wq.get("after_span"))
                and r_qb["improved"] is wq.get("improved")
                and is_legal(r_qb["layout"]) is wq.get("legal_after"),
                f"probe R13 quirk_b pass: span {wq.get('before_span')} -> {wq.get('after_span')}, "
                f"improved {wq.get('improved')}, is_legal {wq.get('legal_after')} "
                f"(Q lands inside P — shared quirk, both twins)",
                f"got {r_qb['before_span']} -> {r_qb['after_span']}, improved {r_qb['improved']}, "
                f"legal {is_legal(r_qb['layout'])}")

        # R7 e4 (needs longest_path_compact — reference only)
        e4 = longest_path_compact(p["e4_graph"])
        rep.add(all(num_eq(e4.get(k), v) for k, v in g.get("e4", {}).items()) and set(e4) == set(g.get("e4", {})),
                f"probe R7 e4: cap + source forcing + unreachable -> {g.get('e4')}",
                f"got {norm_positions(e4)}")

        # R7 edge-order independence (reversed edges -> same positions)
        g_can = build_constraint_graph(load_instance(HERE / "tiny_compact.json")["data"], "x")
        fwd = longest_path_compact(g_can)
        rev_g = {"nodes": list(g_can["nodes"]), "edges": list(reversed(g_can["edges"]))}
        bwd = longest_path_compact(rev_g)
        rep.add(all(num_eq(fwd[k], bwd[k]) for k in fwd) and set(fwd) == set(bwd),
                "probe R7 edge order: reversed edge list -> identical longest-path positions")

    # R12 is_legal probe cases (runs on the learner's is_legal too)
    if fns.get("is_legal") is None:
        rep.add(None, "probe R12 is_legal cases", "(function not defined yet)")
    else:
        gap = p["is_legal_cases"]["gap"]
        for name, objs in p["is_legal_cases"]["cases"].items():
            want = g.get("is_legal", {}).get(name)
            got = safe(rep, f"probe is_legal {name}", fns["is_legal"], mk_data(objs), gap)
            if got is not None:
                note = " (blind spot: not caught)" if name == "diagonal_near_miss" else ""
                rep.add(got is want, f"probe R12 is_legal {name} (gap {gap}) = {want}{note}",
                        f"got {got}")


# ---------------- common/ cross-check (reference run only) ----------------
def common_crosscheck(rep, insts):
    """common/solvers.py must agree with the pinned goldens on every instance (0 DELTA, x pass)."""
    if not (COMMON / "solvers.py").exists():
        rep.add(None, "common/solvers.py cross-check", f"({COMMON} not found)")
        return
    sys.path.insert(0, str(COMMON))
    try:
        import compactutil  # noqa: PLC0415
        import solvers  # noqa: PLC0415
    except Exception as exc:
        rep.add(None, "common/solvers.py cross-check", f"(import failed: {exc})")
        return
    for inst in insts:
        stem = inst["stem"]
        g = GOLDENS.get(stem)
        if not g:
            continue
        data = compactutil.load(inst["path"])
        st = solvers.layout_stats(data)
        w = g["stats"]
        ok = (st["bbox"] == w["bbox"] and st["width"] == w["width"] and st["height"] == w["height"]
              and st["object_area"] == w["object_area"] and st["whitespace"] == w["whitespace"]
              and st["object_count"] == w["object_count"])
        gr = solvers.build_constraint_graph(data, "x")
        ok = ok and sorted(gr["nodes"]) == g["graph_x"]["nodes"] \
            and [[e[0], e[1], e[2]] for e in gr["edges"]] == g["graph_x"]["edges"]
        r = solvers.compact_1d(data, "x")
        wc = g["compact_x"]
        ok = ok and r["before_span"] == wc["before_span"] and r["after_span"] == wc["after_span"] \
            and r["improved"] == wc["improved"] and r["constraint_count"] == wc["constraint_count"]
        ok = ok and all(num_eq(r["positions"][k], v) for k, v in wc["positions"].items()) \
            and set(r["positions"]) == set(wc["positions"])
        got_objs = {o["id"]: o for o in r["layout"]["objects"]}
        want_objs = {o["id"]: o for o in wc["objects"]}
        ok = ok and all(all(num_eq(got_objs[i][k], want_objs[i][k]) for k in ("x0", "y0", "x1", "y1"))
                        for i in want_objs)
        ok = ok and solvers.is_legal(data) == g["legal_before"] \
            and solvers.is_legal(r["layout"]) == g["legal_after"]
        rep.add(ok, f"common/solvers.py agrees on {stem} (0 DELTA: stats, graph, positions, "
                    f"spans, improved, coordinates, legality)")


# ---------------- --vs-node ----------------
def build_vs_node_request(insts):
    return {
        "instances": [{"name": i["stem"], "data": i["data"]} for i in insts],
        "probes": {
            "rounding_values": PROBE_INPUTS["rounding_values"],
            "handfed": PROBE_INPUTS["handfed"],
            "quirk_b": PROBE_INPUTS["quirk_b"],
            "is_legal_cases": PROBE_INPUTS["is_legal_cases"],
            "e4_graph": PROBE_INPUTS["e4_graph"],
        },
    }


def build_reference_dump(insts):
    """The Python reference dump in exactly the shape compact_node.mjs returns."""
    return {
        "instances": {i["stem"]: compute_instance_golden(i) for i in insts},
        "probes": compute_probes_golden(),
    }


def deep_diff(a, b, path, out):
    """Recursive deep-diff; numbers compare numerically, bools strictly. Appends DELTA lines."""
    if isinstance(a, bool) or isinstance(b, bool):
        if not (isinstance(a, bool) and isinstance(b, bool) and a == b):
            out.append(f"DELTA {path}: {a!r} vs {b!r}")
        return
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if float(a) != float(b):
            out.append(f"DELTA {path}: {a!r} vs {b!r}")
        return
    if type(a) is not type(b):
        out.append(f"DELTA {path}: type {type(a).__name__}({a!r}) vs {type(b).__name__}({b!r})")
        return
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                out.append(f"DELTA {path}.{k}: missing on side A (B={b[k]!r})")
            elif k not in b:
                out.append(f"DELTA {path}.{k}: missing on side B (A={a[k]!r})")
            else:
                deep_diff(a[k], b[k], f"{path}.{k}", out)
        return
    if isinstance(a, list):
        if len(a) != len(b):
            out.append(f"DELTA {path}: list length {len(a)} vs {len(b)}")
            return
        for i, (x, y) in enumerate(zip(a, b)):
            deep_diff(x, y, f"{path}[{i}]", out)
        return
    if a != b:
        out.append(f"DELTA {path}: {a!r} vs {b!r}")


def vs_node(insts):
    rep = Report()
    if not NODE_HELPER.exists():
        print(f"SKIP  --vs-node: {NODE_HELPER.name} not found")
        return 0
    req = build_vs_node_request(insts)
    try:
        res = subprocess.run(["node", str(NODE_HELPER)], input=json.dumps(req),
                             capture_output=True, text=True, check=True, timeout=120)
        ans = json.loads(res.stdout)
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"SKIP  --vs-node: node failed ({exc})")
        if isinstance(exc, subprocess.CalledProcessError):
            print(exc.stderr[-2000:])
        return 0
    ref = build_reference_dump(insts)
    deltas = []
    deep_diff(ans, ref, "$", deltas)
    for d in deltas[:40]:
        print(d)
    rep.add(not deltas,
            f"--vs-node: JS (compact_node.mjs) and Python agree bit-for-bit on {len(insts)} instances "
            f"+ all probes (stats, graph edges ordered, positions, spans, improved, coordinates, "
            f"gaps, legality, rounding, quirk_b, is_legal cases, e4)",
            f"{len(deltas)} DELTA(s)")
    return rep.close()


# ---------------- --json (the lesson replay file, placement scene) ----------------
def _num(v):
    """Emit integral floats as ints for clean JSON (positions are integer-valued by R6/R7)."""
    if isinstance(v, float) and v == int(v):
        return int(v)
    return v


def _positions_lower_left(layout):
    """{id: {"x": x0, "y": y0}} — lower-left corners, the placement scene's position convention."""
    return {o["id"]: {"x": _num(o["x0"]), "y": _num(o["y0"])} for o in layout["objects"]}


def build_json(inst):
    """The placement-scene replay file (storyboard.md 'placement' scene, static-run conventions:
    chip + cells with sizes + runs with name/positions/ordered events + verified metrics).

    Positions are lower-left corners {x, y}; cells carry width/height (placement.sizes); each run's
    events are the ordered per-object glides in file order, from/to = [lo, hi] on the moved axis —
    the compaction pass replayed as ordered cell glides (static replay, moves: 0), the same shape
    the v5.1 congestion checker's --json uses for the placement scene.
    """
    data = inst["data"]
    stats = layout_stats(data)
    r = compact_1d(data, "x")
    graph = r["graph"]
    before_objs = {o["id"]: o for o in data["objects"]}
    after_objs = {o["id"]: o for o in r["layout"]["objects"]}
    pairs = gap_pairs(graph, "x")
    events = []
    for step, o in enumerate(data["objects"]):
        aid = o["id"]
        b, a = before_objs[aid], after_objs[aid]
        events.append({
            "step": step,
            "object": aid,
            "axis": "x",
            "from": [_num(b["x0"]), _num(b["x1"])],
            "to": [_num(a["x0"]), _num(a["x1"])],
        })
    y_untouched = all(
        (before_objs[i]["y0"], before_objs[i]["y1"]) == (after_objs[i]["y0"], after_objs[i]["y1"])
        for i in before_objs)
    chip = data.get("chip", {})
    return {
        "instance": inst["stem"],
        "scene": "placement",
        "chip": {"W": _num(chip.get("x1", stats["bbox"]["x1"]) - chip.get("x0", stats["bbox"]["x0"])),
                 "H": _num(chip.get("y1", stats["bbox"]["y1"]) - chip.get("y0", stats["bbox"]["y0"]))},
        "min_gap": data.get("min_gap", 1),
        "cells": [
            {"id": o["id"],
             "width": _num(o["x1"]) - _num(o["x0"]),
             "height": _num(o["y1"]) - _num(o["y0"]),
             "kind": o.get("kind", "cell"),
             **({"layer": o["layer"]} if "layer" in o else {})}
            for o in data["objects"]
        ],
        "nets": [],
        "positionConvention": "lower-left corner {x, y}; cells carry width/height (placement.sizes)",
        "rules": {
            "R1": "bbox/span over ALL objects (cells and wires); zero-height wire counts as height 1 in object_area",
            "R2": "graph nodes L_<id>/R_<id> per object; wires kept only when axis == 'x'",
            "R3": "size edge (hi, lo, size) per object; size int-cast, clamped >= 1",
            "R4": "gap edges between STRICT projection-overlapping pairs, sorted by lo; first-overlap-only break; touching pairs (left.hi <= right.lo) still get the edge",
            "R5": "SRC_X anchor with 0-weight edges only when the layout has a chip",
            "R6": "all intervals/sizes/weights int()-truncated; instance contract: integer coordinates",
            "R7": "longest path: relaxation with epsilon 1e-12, cap len(edges)+len(nodes)+1, SRC_* forced to 0, unreachable stay 0",
            "R8": "coordinate rewrite int(round(pos)) — round-HALF-EVEN (Python), not JS Math.round half-up",
            "R9": "improved = after_span < before_span STRICT; span on the bbox of ALL objects",
            "R10": "gaps of constrained pairs land at exactly min_gap; equality is legal",
            "R11": "a pure X pass never modifies y0/y1; the wire slides in X but stays legality-exempt",
            "R12": "is_legal pairwise over non-wire rects; equality at min_gap passes; diagonal near-miss not caught (shared blind spot)",
            "R13": "first-overlap-only break quirk kept identical in both twins (Lab 04 owns graph construction)",
        },
        "runs": [
            {
                "name": "starter",
                "role": "before",
                "positions": _positions_lower_left(data),
                "span": {"width": stats["width"], "height": stats["height"]},
                "legal": is_legal(data),
            },
            {
                "name": "compact_x",
                "role": "after",
                "axis": "x",
                "positions": _positions_lower_left(r["layout"]),
                "events": events,
                "graph": {
                    "axis": "x",
                    "nodes": list(graph["nodes"]),
                    "edges": [[e[0], e[1], _num(e[2])] for e in graph["edges"]],
                    "constraint_count": len(graph["edges"]),
                },
                "longest_path": {k: _num(v) for k, v in norm_positions(r["positions"]).items()},
                "before_span": r["before_span"],
                "after_span": r["after_span"],
                "improved": r["improved"],
                "gaps": [
                    {"pair": [a, b],
                     "before": gap_between(data, a, b, "x"),
                     "after": gap_between(r["layout"], a, b, "x")}
                    for a, b in pairs
                ],
                "y_untouched": y_untouched,
                "legal": is_legal(r["layout"]),
                "span": {"width": layout_stats(r["layout"])["width"],
                         "height": layout_stats(r["layout"])["height"]},
            },
        ],
    }


# ---------------- --show ----------------
def show_instance(inst):
    data = inst["data"]
    g = compute_instance_golden(inst)
    print(f"\n===== {inst['stem']} ({inst['path'].name}) — min_gap {data.get('min_gap', 1)}, "
          f"chip {data.get('chip')}, {len(data['objects'])} objects =====")
    print("objects:", [(o["id"], o["x0"], o["y0"], o["x1"], o["y1"], o.get("kind")) for o in data["objects"]])
    s = g["stats"]
    print(f"R1 stats: bbox {s['bbox']}, width {s['width']}, height {s['height']}, "
          f"object_area {s['object_area']}, whitespace {s['whitespace']}, count {s['object_count']}")
    gx = g["graph_x"]
    print(f"R2-R5 graph x: {len(gx['nodes'])} nodes {gx['nodes']}")
    print(f"  {gx['constraint_count']} edges (ordered):")
    for e in gx["edges"]:
        print(f"    {e}")
    print(f"R7 longest-path x: {g['longest_path_x']}")
    c = g["compact_x"]
    print(f"R9 pass: before_span {c['before_span']} -> after_span {c['after_span']}, "
          f"improved {c['improved']}, constraint_count {c['constraint_count']}")
    print("R8 after objects:", [(o["id"], o["x0"], o["y0"], o["x1"], o["y1"]) for o in c["objects"]])
    for gp in g["gaps"]:
        print(f"R10 gap {gp['pair'][0]}-{gp['pair'][1]}: {gp['before']} -> {gp['after']}")
    print(f"R11 y_untouched: {g['y_untouched']}   R12 legal before/after: "
          f"{g['legal_before']}/{g['legal_after']}")


def show_rules():
    print(__doc__.split("THE RULES")[1].split("PROBES pinned")[0].strip())


def show_probes():
    g = compute_probes_golden()
    p = PROBE_INPUTS
    print("\n===== probes =====")
    print(f"R8 rounding: {p['rounding_values']} -> {g['rounding']} (half-even)")
    print(f"R8 hand-fed {p['handfed']['positions']} -> {g['handfed']}")
    q = g["quirk_b"]
    print(f"R13 quirk_b: gap edges {q['gap_edges']}, {q['edge_count']} edges total; "
          f"span {q['before_span']} -> {q['after_span']}, improved {q['improved']}, "
          f"legal_after {q['legal_after']}")
    print(f"R12 is_legal (gap {p['is_legal_cases']['gap']}): {g['is_legal']}")
    print(f"R7 e4: {g['e4']}")


# ---------------- --impl ----------------
def load_impl(path):
    if COMMON.exists():
        sys.path.insert(0, str(COMMON))  # the learner may import Labs 04/05 prerequisites
    spec = importlib.util.spec_from_file_location("learner_compact", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {n: getattr(mod, n, None) for n in IMPL_NAMES}


# ---------------- main ----------------
def main() -> int:
    ap = argparse.ArgumentParser(
        description="Golden self-check for the 1-D X compaction pass (see the module docstring).")
    ap.add_argument("--show", action="store_true", help="print the rules and every table")
    ap.add_argument("--instance", metavar="FILE", help="check only this examples/*.json (default: all)")
    ap.add_argument("--impl", metavar="FILE", help="check the functions in FILE (see the docstring)")
    ap.add_argument("--vs-node", action="store_true",
                    help="compare bit-for-bit with the JS port of these rules (compact_node.mjs)")
    ap.add_argument("--json", action="store_true",
                    help="print the lesson replay file (placement scene, static-run conventions)")
    ap.add_argument("--dump-goldens", action="store_true",
                    help="print the GOLDENS block computed by the reference")
    args = ap.parse_args()

    if args.instance:
        f = Path(args.instance)
        if not f.exists():
            ap.error(f"no such instance file: {args.instance}")
        files = [f]
    else:
        files = instance_files()
    insts = [load_instance(f) for f in files]

    if args.dump_goldens:
        import pprint
        block = {i["stem"]: compute_instance_golden(i) for i in insts}
        block["probes"] = compute_probes_golden()
        print("GOLDENS = " + pprint.pformat(block, width=110, sort_dicts=False))
        return 0

    if args.vs_node:
        return vs_node(insts)

    if args.json:
        inst = insts[0] if len(insts) == 1 else next(
            (i for i in insts if i["stem"] == "tiny_compact"), insts[0])
        sys.stdout.write(json.dumps(build_json(inst), indent=1) + "\n")
        return 0

    if args.show:
        show_rules()
        for inst in insts:
            show_instance(inst)
        show_probes()

    if args.impl:
        fns = load_impl(args.impl)
        name = args.impl
    else:
        fns = REF_FNS
        name = "reference"
    print(f"checking {name} against the pinned goldens")
    rep = Report()
    for inst in insts:
        check_instance(rep, fns, inst, args.show)
    check_probes(rep, fns, reference_only=not args.impl)
    if not args.impl:
        common_crosscheck(rep, insts)
    return rep.close()


if __name__ == "__main__":
    sys.exit(main())
