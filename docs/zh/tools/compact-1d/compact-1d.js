/**
 * compact-1d.js — UI for the Lab 06 "1-D compaction (X pass)" browser lab.
 * This file only renders and wires events: every rule, state and challenge check lives in the
 * pure model compact-1d-lab-model.js, every label in compact-1d-strings.js. The shared chrome
 * (createChallengeLab / el / metricsBlock) is imported read-only from platform/assets/; the
 * upstream interactive-compaction-lab.js wrapper is deliberately NOT used (its extraActions
 * render the Lab 04/07/08/09/10 buttons on every compaction page — Gate 0 finding N1).
 *
 * Scope (D5, X-only): Compact X pass + reset + pin + the owned widgets. No Compact Y, no 2-D
 * run, no jog/stretch, no shear, no sequential, no graph viewer (Labs 04/07/08/09/10 property).
 *
 * Interactive pedagogy widgets (all PURE VIEWS of the model — they never touch the challenge
 * state or the anti-gaming invariants; their UI-only state lives in the closures below):
 *   - min_gap trade-off slider with a live winner badge (pass vs starter vs tie),
 *   - step-by-step pass trace table on the starter,
 *   - Compact-X replay stepper (one object at a time),
 *   - live rule checklist (BOUNDS / OVERLAP / MIN_GAP / Y_UNTOUCHED),
 *   - hatched forbidden zones over pinned (fixed) objects,
 * plus the owned readouts: span counter with live improved badge, gap-shrink overlay
 * (canvas measurement arrows + DOM badges), Y-untouched indicator.
 */

import { createChallengeLab, el, metricsBlock } from "../../assets/clustering-ui.js";

import * as M from "./compact-1d-lab-model.js";
import { STRINGS, DEFAULT_LANG } from "./compact-1d-strings.js";

const S = STRINGS[DEFAULT_LANG];

/** Fill a "{placeholder}" template from a map (numbers come from the model, not the strings). */
const fill = (tpl, map) => String(tpl).replace(/\{(\w+)\}/g, (_, k) => (map[k] != null ? map[k] : ""));

const fmtNum = (x) => (Number.isInteger(x) ? String(x) : String(Math.round(x * 10) / 10));

const escHtml = (s) =>
  String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

const objMap = (layout) => Object.fromEntries(layout.objects.map((o) => [o.id, o]));

const root = document.getElementById("lab-root");

// ---- boot: load the canonical instances (JSON = single source of truth, D7) ----
const INSTANCE_FILES = { tiny_compact: "./tiny_compact.json", touching: "./touching.json" };
const instances = {};
for (const [name, url] of Object.entries(INSTANCE_FILES)) {
  const data = await (await fetch(url)).json();
  instances[name] = M.deriveInstance(name, data);
}
const state = M.createState(instances.tiny_compact);

// UI-only view state for the pedagogy widgets (never part of the challenge state)
let gapParam = 1; // min_gap trade-off slider value
let replayStep = 0; // Compact-X replay stepper position
let labCtx = null; // the challenge-lab ctx, for rerender() from the widgets
let replayTimer = 0;

// ---- colours (first object in file order is blue, per the course figure convention) ----
const OBJ_COLORS = ["#1565c0", "#ef6c00", "#2e7d32", "#6a1b9a", "#00838f", "#c2410c", "#0369a1", "#a21caf"];
const WIRE_COLOR = "#ad1457";
const CANVAS_BG = "#f7faf9";

function hexAlpha(hex, alpha) {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`;
}

function objColor(inst, id) {
  const idx = inst.data.objects.findIndex((o) => o.id === id);
  const o = inst.data.objects[idx];
  if (o && o.kind === "wire") return WIRE_COLOR;
  return OBJ_COLORS[(idx < 0 ? 0 : idx) % OBJ_COLORS.length];
}

// ---- canvas helpers ----

function fitCanvas(canvas) {
  const rect = canvas.getBoundingClientRect();
  const W = canvas.clientWidth || rect.width;
  const H = canvas.clientHeight || rect.height;
  if (!W || !H) return null;
  const dpr = window.devicePixelRatio || 1;
  const bw = Math.round(W * dpr);
  const bh = Math.round(H * dpr);
  if (canvas.width !== bw || canvas.height !== bh) {
    canvas.width = bw;
    canvas.height = bh;
  }
  const g = canvas.getContext("2d");
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { g, W, H, dpr };
}

/** Draw the chip outline + all objects (cells as rects, wires as thick lines) + id labels. */
function drawLayout(canvas, layout, opts = {}) {
  const fit = fitCanvas(canvas);
  if (!fit) return null;
  const { g, W, H } = fit;
  const inst = opts.instance ?? state.instance;
  const chip = opts.chip ?? inst.viewChip;
  g.clearRect(0, 0, W, H);
  g.fillStyle = CANVAS_BG;
  g.fillRect(0, 0, W, H);
  const c0 = M.chipToCanvas(chip.x0, chip.y0, W, H, chip);
  const c1 = M.chipToCanvas(chip.x1, chip.y1, W, H, chip);
  g.strokeStyle = "#94a3b8";
  g.lineWidth = 1.5;
  g.strokeRect(c0.px, c1.py, c1.px - c0.px, c0.py - c1.py);
  layout.objects.forEach((o) => {
    const color = objColor(inst, o.id);
    const p0 = M.chipToCanvas(o.x0, o.y0, W, H, chip);
    const p1 = M.chipToCanvas(o.x1, o.y1, W, H, chip);
    const x = Math.min(p0.px, p1.px);
    const y = Math.min(p0.py, p1.py);
    const w = Math.abs(p1.px - p0.px);
    const h = Math.abs(p0.py - p1.py);
    if (o.kind === "wire") {
      g.strokeStyle = color;
      g.lineWidth = 5;
      g.lineCap = "round";
      g.beginPath();
      g.moveTo(p0.px, p0.py);
      g.lineTo(p1.px, p1.py);
      g.stroke();
    } else {
      g.fillStyle = hexAlpha(color, 0.85);
      g.fillRect(x, y, Math.max(w, 2), Math.max(h, 2));
      g.strokeStyle = color;
      g.lineWidth = 1.5;
      g.strokeRect(x, y, Math.max(w, 2), Math.max(h, 2));
    }
    g.fillStyle = "#0f172a";
    g.font = "700 13px system-ui, sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    const lx = (p0.px + p1.px) / 2;
    const ly = o.kind === "wire" ? p0.py - 12 : (p0.py + p1.py) / 2;
    g.fillText(o.id, lx, ly);
    if (opts.selected === o.id) {
      g.strokeStyle = "#b45309";
      g.lineWidth = 3;
      g.strokeRect(x - 3, y - 3, Math.max(w, 2) + 6, Math.max(h, 2) + 6);
    }
    if (opts.highlight === o.id) {
      g.strokeStyle = "#b45309";
      g.lineWidth = 2.5;
      g.setLineDash([5, 4]);
      g.strokeRect(x - 5, y - 5, Math.max(w, 2) + 10, Math.max(h, 2) + 10);
      g.setLineDash([]);
    }
  });
  if (opts.metricText) {
    g.fillStyle = "#5f6b80";
    g.font = "12px ui-monospace, Menlo, Consolas, monospace";
    g.textAlign = "left";
    g.textBaseline = "alphabetic";
    g.fillText(opts.metricText, 8, H - 8);
  }
  return fit;
}

/** Gap-shrink measurement overlay: a double arrow + live value between each gap pair. */
function drawGapArrows(fit, layout, inst) {
  const { g, W, H } = fit;
  const chip = inst.viewChip;
  const cur = objMap(layout);
  for (const [aId, bId] of inst.gapPairs) {
    const a = cur[aId];
    const b = cur[bId];
    if (!a || !b) continue;
    const [L, R] = a.x0 <= b.x0 ? [a, b] : [b, a];
    const yLo = Math.max(L.y0, R.y0);
    const yHi = Math.min(L.y1, R.y1);
    if (!(yLo < yHi)) continue; // no strict projection overlap -> no measurement
    const yMid = (yLo + yHi) / 2;
    const gap = M.gapBetween(layout, aId, bId, "x");
    const pL = M.chipToCanvas(L.x1, yMid, W, H, chip);
    const pR = M.chipToCanvas(R.x0, yMid, W, H, chip);
    const bad = gap < inst.minGap;
    const ok = gap === inst.minGap;
    g.strokeStyle = bad ? "#a33b3b" : ok ? "#1f7a4c" : "#5f6b80";
    g.fillStyle = g.strokeStyle;
    g.lineWidth = 2;
    if (pR.px > pL.px + 2) {
      g.beginPath();
      g.moveTo(pL.px, pL.py);
      g.lineTo(pR.px, pR.py);
      g.stroke();
      for (const [px, dir] of [[pL.px, -1], [pR.px, 1]]) {
        g.beginPath();
        g.moveTo(px, pL.py);
        g.lineTo(px + dir * 7, pL.py - 4);
        g.lineTo(px + dir * 7, pL.py + 4);
        g.closePath();
        g.fill();
      }
      g.font = "700 12px ui-monospace, Menlo, Consolas, monospace";
      g.textAlign = "center";
      g.textBaseline = "bottom";
      g.fillText(String(gap), (pL.px + pR.px) / 2, pL.py - 5);
    } else {
      const mx = (pL.px + pR.px) / 2;
      g.beginPath();
      g.moveTo(mx - 6, pL.py - 6);
      g.lineTo(mx + 6, pL.py + 6);
      g.moveTo(mx + 6, pL.py - 6);
      g.lineTo(mx - 6, pL.py + 6);
      g.stroke();
    }
  }
}

/** Hatched, dashed-border forbidden zone over each pinned (fixed) object's footprint. */
function drawPinnedZones(fit, layout, inst) {
  const { g, W, H } = fit;
  const chip = inst.viewChip;
  const cur = objMap(layout);
  for (const id of state.pinned) {
    const o = cur[id];
    if (!o) continue;
    let x0 = o.x0;
    let x1 = o.x1;
    let y0 = o.y0;
    let y1 = o.y1;
    if (o.kind === "wire") {
      y0 -= 0.5;
      y1 += 0.5;
    }
    const a = M.chipToCanvas(x0, y0, W, H, chip);
    const b = M.chipToCanvas(x1, y1, W, H, chip);
    const rx = Math.min(a.px, b.px);
    const ry = Math.min(a.py, b.py);
    const rw = Math.abs(b.px - a.px);
    const rh = Math.abs(a.py - b.py);
    g.save();
    g.beginPath();
    g.rect(rx, ry, rw, rh);
    g.clip();
    g.strokeStyle = "rgba(239, 108, 0, 0.55)";
    g.lineWidth = 1.4;
    for (let d = -rh; d < rw + rh; d += 7) {
      g.beginPath();
      g.moveTo(rx + d, ry + rh);
      g.lineTo(rx + d + rh, ry);
      g.stroke();
    }
    g.restore();
    g.strokeStyle = "rgba(239, 108, 0, 0.95)";
    g.lineWidth = 2;
    g.setLineDash([6, 4]);
    g.strokeRect(rx, ry, rw, rh);
    g.setLineDash([]);
    g.fillStyle = "rgba(239, 108, 0, 0.95)";
    g.font = "700 11px sans-serif";
    g.textAlign = "left";
    g.textBaseline = "top";
    g.fillText(S.widgets.zone.tag + " " + id, rx + 4, ry + 3);
  }
}

// ---- widget styles (injected once; all widget text comes from the strings module) ----

const WIDGET_CSS = `
.lab-widgets { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 12px; margin-top: 14px; }
.lab-widgets .widget { min-width: 0; }
.lab-widgets .panel-body { padding: 10px 12px; }
.lab-widgets details.widget > summary { cursor: pointer; font-weight: 700; padding: 10px 12px; }
.tradeoff-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.tradeoff-row input[type="range"] { flex: 1 1 140px; min-width: 120px; }
.tradeoff-val { font-family: var(--mono, ui-monospace, monospace); font-weight: 700; }
.wline { margin: 6px 0 0; font-size: 0.92rem; }
.winner { display: inline-block; margin-top: 8px; padding: 4px 10px; border-radius: 999px; font-weight: 700; border: 2px solid var(--ok, #1f7a4c); color: var(--ok, #1f7a4c); }
.winner.starter { border-color: var(--err, #a33b3b); color: var(--err, #a33b3b); }
.winner.tie { border-color: var(--muted, #5c675f); color: var(--muted, #5c675f); }
.rule-bar { display: flex; flex-wrap: wrap; gap: 6px; }
.rule { padding: 3px 10px; border-radius: 999px; border: 1.5px solid var(--line, #d5cdc0); font-family: var(--mono, ui-monospace, monospace); font-size: 0.8rem; font-weight: 700; }
.rule.ok { border-color: var(--ok, #1f7a4c); color: var(--ok, #1f7a4c); }
.rule.bad { border-color: var(--err, #a33b3b); color: var(--err, #a33b3b); text-decoration: line-through; }
.replay-canvas { width: 100%; max-width: 360px; aspect-ratio: 24 / 10; border: 1px solid var(--line, #d5cdc0); border-radius: 8px; display: block; background: #f7faf9; }
.replay-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 8px; }
.replay-label { font-size: 0.92rem; margin: 6px 0 0; }
.trace-table { border-collapse: collapse; width: 100%; font-size: 0.85rem; margin-top: 8px; display: block; overflow-x: auto; }
.trace-table th, .trace-table td { border-bottom: 1px solid var(--line, #d5cdc0); padding: 3px 8px; text-align: left; vertical-align: top; }
.trace-table .mono { font-family: var(--mono, ui-monospace, monospace); font-size: 0.8rem; }
.trace-note { font-size: 0.85rem; color: var(--muted, #5c675f); margin: 6px 0 0; }
.gap-overlay { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.gap-badge { padding: 3px 10px; border-radius: 999px; border: 1.5px solid var(--line, #d5cdc0); font-family: var(--mono, ui-monospace, monospace); font-size: 0.8rem; font-weight: 700; }
.gap-badge.ok { border-color: var(--ok, #1f7a4c); color: var(--ok, #1f7a4c); }
.gap-badge.bad { border-color: var(--err, #a33b3b); color: var(--err, #a33b3b); }
.gap-badge.over { border-color: var(--muted, #5c675f); color: var(--muted, #5c675f); }
.metric-badge { display: inline-block; margin: 6px 8px 0 0; padding: 3px 10px; border-radius: 999px; font-weight: 700; font-size: 0.85rem; border: 2px solid var(--line, #d5cdc0); }
.metric-badge.ok { border-color: var(--ok, #1f7a4c); color: var(--ok, #1f7a4c); }
.metric-badge.bad { border-color: var(--err, #a33b3b); color: var(--err, #a33b3b); }
`;

function injectWidgetStyles() {
  if (document.getElementById("lab-widget-styles")) return;
  const s = document.createElement("style");
  s.id = "lab-widget-styles";
  s.textContent = WIDGET_CSS;
  document.head.appendChild(s);
}

// ---- pedagogy widgets (pure views of the model) ----

function tradeoffPanel() {
  const w = S.widgets.tradeoff;
  const inst = state.instance;
  const t = inst.tradeoff.find((x) => x.g === gapParam) ?? inst.tradeoff[0];
  const winnerText =
    t.winner === "pass"
      ? fill(w.winnerPass, { after: t.afterSpan, before: t.beforeSpan })
      : t.winner === "starter"
        ? fill(w.winnerStarter, { before: t.beforeSpan, after: t.afterSpan })
        : fill(w.tie, { after: t.afterSpan, before: t.beforeSpan });
  const panel = el("div", { className: "panel widget", id: "lab-tradeoff" });
  panel.innerHTML = `
    <div class="panel-head"><h2>${escHtml(w.title)}</h2></div>
    <div class="panel-body">
      <div class="tradeoff-row">
        <label for="lab-gap-slider">${escHtml(w.slider)}</label>
        <input type="range" id="lab-gap-slider" min="1" max="6" step="1" value="${t.g}">
        <span class="tradeoff-val" id="lab-gap-val">g=${t.g}</span>
        <button type="button" class="btn btn-ghost" data-g="1">${escHtml(w.quick1)}</button>
        <button type="button" class="btn btn-ghost" data-g="3">${escHtml(w.quick3)}</button>
      </div>
      <p class="wline" id="lab-tradeoff-starter">${escHtml(fill(w.starter, { before: t.beforeSpan }))}</p>
      <p class="wline" id="lab-tradeoff-pass">${escHtml(fill(w.passLine, { g: t.g, after: t.afterSpan, gain: t.beforeSpan - t.afterSpan, gaps: t.gaps.join(", ") }))}</p>
      <span class="winner ${t.winner}" id="lab-tradeoff-winner">${escHtml(winnerText)}</span>
    </div>`;
  panel.querySelector("#lab-gap-slider").addEventListener("input", (e) => {
    gapParam = +e.target.value;
    labCtx.rerender();
  });
  panel.querySelectorAll("[data-g]").forEach((b) =>
    b.addEventListener("click", () => {
      gapParam = +b.dataset.g;
      labCtx.rerender();
    }),
  );
  return panel;
}

function rulesPanel() {
  const w = S.widgets.rules;
  const rc = M.ruleChecks(state.layout, state.instance.data, state.instance.viewChip);
  const panel = el("div", { className: "panel widget", id: "lab-rules" });
  const badges = ["BOUNDS", "OVERLAP", "MIN_GAP", "Y_UNTOUCHED"]
    .map((k) => {
      const ok = rc[k];
      return `<span class="rule ${ok ? "ok" : "bad"}" id="rule-${k}" title="${escHtml(ok ? w.ok : w.bad)}">${escHtml(w[k])} ${ok ? "✓" : "✗"}</span>`;
    })
    .join("");
  panel.innerHTML = `
    <div class="panel-head"><h2>${escHtml(w.title)}</h2></div>
    <div class="panel-body"><div class="rule-bar" id="lab-rule-bar">${badges}</div></div>`;
  return panel;
}

function replayPanel() {
  const w = S.widgets.replay;
  const inst = state.instance;
  const steps = inst.prefixes;
  replayStep = Math.max(0, Math.min(steps.length - 1, replayStep));
  const st = steps[replayStep];
  const n = steps.length - 1;
  const label =
    st.k === 0
      ? fill(w.step0, { n, span: st.span })
      : fill(w.step, {
          k: st.k,
          n,
          id: st.placed,
          from: objMap(inst.data)[st.placed].x0,
          to: objMap(st.layout)[st.placed].x0,
          span: st.span,
        });
  const panel = el("div", { className: "panel widget", id: "lab-replay" });
  panel.innerHTML = `
    <div class="panel-head"><h2>${escHtml(w.title)}</h2></div>
    <div class="panel-body">
      <canvas class="replay-canvas" id="lab-replay-canvas"></canvas>
      <p class="replay-label" id="lab-replay-label">${escHtml(label)}</p>
      <div class="replay-row">
        <button type="button" class="btn btn-ghost" id="lab-replay-prev">${escHtml(w.prev)}</button>
        <button type="button" class="btn btn-ghost" id="lab-replay-next">${escHtml(w.next)}</button>
        <button type="button" class="btn btn-secondary" id="lab-replay-play">${escHtml(w.replay)}</button>
      </div>
    </div>`;
  panel.querySelector("#lab-replay-prev").addEventListener("click", () => {
    clearInterval(replayTimer);
    replayStep = Math.max(0, replayStep - 1);
    labCtx.rerender();
  });
  panel.querySelector("#lab-replay-next").addEventListener("click", () => {
    clearInterval(replayTimer);
    replayStep = Math.min(steps.length - 1, replayStep + 1);
    labCtx.rerender();
  });
  panel.querySelector("#lab-replay-play").addEventListener("click", () => {
    clearInterval(replayTimer);
    replayStep = 0;
    labCtx.rerender();
    replayTimer = setInterval(() => {
      replayStep += 1;
      if (replayStep >= steps.length - 1) {
        replayStep = steps.length - 1;
        clearInterval(replayTimer);
      }
      labCtx.rerender();
    }, 800);
  });
  const cv = panel.querySelector("#lab-replay-canvas");
  requestAnimationFrame(() =>
    drawLayout(cv, st.layout, { instance: inst, chip: inst.viewChip, highlight: st.placed }),
  );
  return panel;
}

function tracePanel() {
  const w = S.widgets.trace;
  const inst = state.instance;
  const rows = inst.trace
    .map(
      (r) =>
        `<tr><td><b>${escHtml(r.id)}</b></td><td>${escHtml(r.kind === "wire" ? w.wireKind : w.cellKind)}</td>` +
        `<td class="mono">[${r.before[0]}, ${r.before[1]}]</td>` +
        `<td class="mono">L ${fmtNum(r.label[0])} / R ${fmtNum(r.label[1])}</td>` +
        `<td class="mono">[${r.after[0]}, ${r.after[1]}]</td>` +
        `<td class="mono">${r.delta > 0 ? "+" : ""}${r.delta}</td></tr>`,
    )
    .join("");
  const panel = el("details", { className: "panel widget", id: "lab-trace-table" });
  panel.innerHTML = `
    <summary>${escHtml(w.title)}</summary>
    <div class="panel-body">
      <p class="trace-note">${escHtml(w.note)}</p>
      <table class="trace-table"><thead><tr>
        <th>${escHtml(w.colObj)}</th><th>${escHtml(w.colKind)}</th><th>${escHtml(w.colBefore)}</th>
        <th>${escHtml(w.colLabel)}</th><th>${escHtml(w.colAfter)}</th><th>${escHtml(w.colDelta)}</th>
      </tr></thead><tbody>${rows}</tbody></table>
      <p class="wline" id="lab-trace-footer">${escHtml(fill(w.footer, { before: inst.run.before_span, after: inst.run.after_span, improved: String(inst.run.improved), c: inst.run.constraint_count }))}</p>
    </div>`;
  return panel;
}

function renderWidgets(ctx) {
  injectWidgetStyles();
  const old = root.querySelector("#lab-widgets");
  // preserve the trace table's open state across rebuilds: opening it changes the root height,
  // the chrome's ResizeObserver re-calls renderWorkspace, and a fresh closed details would
  // snap shut under the user's click
  let traceOpen = false;
  if (old) {
    const d = old.querySelector("#lab-trace-table");
    traceOpen = d ? d.open : false;
    old.remove(); // the shared chrome re-calls renderWorkspace on resize without clearing root
  }
  const host = el("div", { className: "lab-widgets", id: "lab-widgets" });
  const trace = tracePanel();
  if (traceOpen) trace.open = true;
  host.append(tradeoffPanel(), rulesPanel(), replayPanel(), trace);
  root.append(host);
}

// ---- gap-shrink overlay badges (DOM mirror of the canvas measurement arrows) ----

function gapOverlayEl() {
  const old = document.getElementById("lab-gap-overlay");
  if (old) old.remove();
  const w = S.widgets.gaps;
  const host = el("div", { className: "gap-overlay", id: "lab-gap-overlay", title: w.title });
  const inst = state.instance;
  if (!inst.gapPairs.length) {
    host.append(el("span", { className: "gap-badge over", text: S.metrics.gapNone }));
    return host;
  }
  for (const [a, b] of inst.gapPairs) {
    const v = M.gapBetween(state.layout, a, b, "x");
    const cls = v === inst.minGap ? "ok" : v < inst.minGap ? "bad" : "over";
    host.append(
      el("span", { className: `gap-badge ${cls}`, text: fill(w.pair, { a, b, v }), title: w[cls] }),
    );
  }
  return host;
}

// ---- view line + metrics ----

function viewLine() {
  if (state.revealed) return S.view.revealed;
  if (state.methodUsed) return S.view.method;
  if (state.dirty) return S.view.dirty;
  return S.view.yours;
}

// ---- the lab ----

labCtx = createChallengeLab(root, {
  starterButtonLabel: S.starterButton,
  idlePromptHtml: S.idlePrompt,
  starterHtml: fill(S.starterNote, {
    chipW: state.instance.viewChip.x1 - state.instance.viewChip.x0,
    chipH: state.instance.viewChip.y1 - state.instance.viewChip.y0,
    minGap: state.instance.minGap,
  }),
  loadStarter() {
    M.resetState(state, state.instance);
  },
  challenges: M.CHALLENGES.map((ch) => {
    const t = S.challenges[ch.id];
    return {
      id: ch.id,
      title: t.title,
      level: ch.level,
      prompt: t.prompt,
      hint: t.hint,
      setup() {
        M.resetState(state, instances[ch.mode]); // Start only arms + resets — never runs the task
      },
      check: () => ch.check(state), // pure read-only check behind the userActed gate
    };
  }),
  extraActions(ctx) {
    const btns = [];
    for (const o of state.instance.data.objects) {
      const id = o.id;
      const pinned = state.pinned.includes(id);
      btns.push(
        el("button", {
          className: "btn " + (state.selected === id ? "btn-primary" : "btn-secondary"),
          type: "button",
          text: id + (pinned ? S.buttons.pinnedSuffix : ""),
          onClick: () => {
            M.selectObject(state, id);
            ctx.rerender();
          },
        }),
      );
    }
    const nudge = (dx, dy) => () => {
      M.nudgeSelected(state, dx, dy);
      ctx.rerender();
    };
    btns.push(
      el("button", { className: "btn btn-ghost", type: "button", text: S.buttons.arrows.left, onClick: nudge(-1, 0) }),
      el("button", { className: "btn btn-ghost", type: "button", text: S.buttons.arrows.right, onClick: nudge(1, 0) }),
      el("button", { className: "btn btn-ghost", type: "button", text: S.buttons.arrows.up, onClick: nudge(0, 1) }),
      el("button", { className: "btn btn-ghost", type: "button", text: S.buttons.arrows.down, onClick: nudge(0, -1) }),
    );
    const sel = state.selected;
    const isPinned = sel && state.pinned.includes(sel);
    btns.push(
      el("button", {
        className: "btn btn-ghost",
        type: "button",
        id: "lab-pin",
        text: fill(isPinned ? S.buttons.unpin : S.buttons.pin, { id: sel }),
        onClick: () => {
          M.togglePin(state, sel);
          ctx.rerender();
        },
      }),
    );
    const runBtn = el("button", {
      className: "btn btn-secondary",
      type: "button",
      id: "lab-run",
      text: S.buttons.runMethod,
      onClick: () => {
        M.applyMethod(state);
        ctx.rerender();
      },
    });
    if (state.pinned.length) {
      runBtn.disabled = true;
      runBtn.title = S.buttons.runMethodBlocked;
    }
    btns.push(
      runBtn,
      el("button", {
        className: "btn btn-secondary",
        type: "button",
        text: S.buttons.reset,
        onClick: () => {
          M.resetState(state, state.instance);
          ctx.rerender();
        },
      }),
      el("button", {
        className: "btn btn-ghost",
        type: "button",
        text: S.buttons.reveal,
        onClick: () => {
          M.applyReveal(state);
          ctx.rerender();
        },
      }),
    );
    return btns;
  },
  renderWorkspace(ctx) {
    // panel titles from the strings module (the shared chrome hardcodes "Graph")
    const layoutPanel = ctx.canvas.closest(".panel");
    if (layoutPanel) {
      const h = layoutPanel.querySelector(".panel-head h2");
      if (h) h.textContent = S.panels.layout;
    }
    const metricsPanel = ctx.metrics.closest(".panel");
    if (metricsPanel) {
      const h = metricsPanel.querySelector(".panel-head h2");
      if (h) h.textContent = S.panels.metrics;
    }

    const inst = state.instance;
    const st = M.layoutStats(state.layout);
    const fit = drawLayout(ctx.canvas, state.layout, {
      selected: state.selected,
      metricText: fill(S.metricText, {
        chipW: inst.viewChip.x1 - inst.viewChip.x0,
        chipH: inst.viewChip.y1 - inst.viewChip.y0,
        minGap: inst.minGap,
        w: st.width,
        h: st.height,
      }),
    });
    if (fit) {
      drawGapArrows(fit, state.layout, inst);
      drawPinnedZones(fit, state.layout, inst);
    }

    ctx.canvas.onclick = (ev) => {
      const rect = ctx.canvas.getBoundingClientRect();
      const W = ctx.canvas.clientWidth || rect.width;
      const H = ctx.canvas.clientHeight || rect.height;
      const chip = M.canvasToChip(ev.clientX - rect.left, ev.clientY - rect.top, W, H, inst.viewChip);
      const hit = M.hitObject(state.layout, chip.x, chip.y);
      if (hit) M.selectObject(state, hit);
      else M.slideSelectedToX(state, chip.x);
      ctx.rerender();
    };

    // gap-shrink overlay badges under the canvas
    ctx.canvas.parentElement.append(gapOverlayEl());

    // metrics + live badges
    const rc = M.ruleChecks(state.layout, inst.data, inst.viewChip);
    const improved = st.width < inst.stats.width;
    const gapText = inst.gapPairs.length
      ? inst.gapPairs.map(([a, b]) => fill(S.metrics.gapPair, { a, b, v: M.gapBetween(state.layout, a, b, "x") })).join(" · ")
      : S.metrics.gapNone;
    const lastRunTxt = state.lastRun
      ? fill(S.metrics.lastRun, {
          txt: fill(S.metrics.lastRunTxt, {
            b: state.lastRun.beforeSpan,
            a: state.lastRun.afterSpan,
            i: String(state.lastRun.improved),
            c: state.lastRun.constraintCount,
          }),
        })
      : S.metrics.lastRunNone;
    const lines = [
      fill(S.metrics.selected, {
        selected: state.selected + (state.pinned.includes(state.selected) ? S.buttons.pinnedSuffix : ""),
      }),
      fill(S.metrics.span, { w: st.width, h: st.height, sw: inst.stats.width, sh: inst.stats.height }),
      fill(S.metrics.gaps, { pairs: gapText }),
      fill(S.metrics.legal, { minGap: inst.minGap, legal: String(M.isLegal(state.layout)) }),
      lastRunTxt,
      fill(S.metrics.moved, { touched: state.touched.length ? state.touched.join(", ") : S.metrics.movedNone }),
      fill(S.metrics.chip, {
        chipW: inst.viewChip.x1 - inst.viewChip.x0,
        chipH: inst.viewChip.y1 - inst.viewChip.y0,
        minGap: inst.minGap,
        mode: S.metrics.modeNames[inst.name] ?? inst.name,
      }),
      viewLine(),
      S.metrics.tip,
    ];
    ctx.metrics.innerHTML = "";
    ctx.metrics.append(metricsBlock(lines));
    ctx.metrics.append(
      el("span", {
        className: "metric-badge " + (improved ? "ok" : "bad"),
        id: "lab-span-badge",
        text: fill(S.metrics.improved, { improved: String(improved) }),
      }),
      el("span", {
        className: "metric-badge " + (rc.Y_UNTOUCHED ? "ok" : "bad"),
        id: "lab-y-badge",
        text: fill(S.metrics.yUntouched, { y: String(rc.Y_UNTOUCHED) }),
      }),
    );

    renderWidgets(ctx);
  },
});

// Debug handle for the automated tests (read-only view of the state).
window.__lab = {
  state: () => ({
    layout: M.cloneLayout(state.layout),
    selected: state.selected,
    touched: [...state.touched],
    pinned: [...state.pinned],
    revealed: state.revealed,
    dirty: state.dirty,
    methodUsed: state.methodUsed,
    userActed: state.userActed,
    lastRun: state.lastRun ? { ...state.lastRun } : null,
    mode: state.instance.name,
  }),
  instance: () => ({
    name: state.instance.name,
    minGap: state.instance.minGap,
    chip: state.instance.viewChip,
    stats: state.instance.stats,
    run: {
      beforeSpan: state.instance.run.before_span,
      afterSpan: state.instance.run.after_span,
      improved: state.instance.run.improved,
      constraintCount: state.instance.run.constraint_count,
      objects: M.cloneLayout(state.instance.run.layout).objects,
    },
    rerun: {
      beforeSpan: state.instance.rerun.before_span,
      afterSpan: state.instance.rerun.after_span,
      improved: state.instance.rerun.improved,
    },
    gapPairs: state.instance.gapPairs,
    cellsOnlySpan: state.instance.cellsOnlySpan,
    tradeoff: state.instance.tradeoff,
    prefixes: state.instance.prefixes.map((p) => ({ k: p.k, placed: p.placed, span: p.span, gaps: p.gaps })),
  }),
  model: M,
  strings: S,
  ui: {
    get gapParam() {
      return gapParam;
    },
    get replayStep() {
      return replayStep;
    },
  },
};
