# What changed: Lab 06, 1-D compaction (X pass)

Stage 6 hand-off record, 2026-12-22. Everything below was verified by running the commands in
"Tests" — no number is from memory. The stage-by-stage record (decisions D1–D23, golden cross-check
tables, closure maps) is in `../tools/lab06-notes/UPGRADE_NOTES.md` (copied out of the module at
Stage 6); per-part build records are in `lessons/part-N/README.md`.

## Before and after

| | Before (upstream Lab 06) | After (this upgrade) |
|---|---|---|
| Transcript | 11 sections, 178 words (~1.2 min) | 34 slides in 5 parts, 145 sentences, 1,129 spoken words, hook + "Pause and guess" chain, one idea per sentence |
| Teacher content | EXAMPLES.md 14 words, quiz 3 items, CHECKLIST 1 item, no checker | `examples/compact_1d_check.py` (rules R1–R13, goldens, `--show`/`--impl`/`--vs-node`/`--json`, 103 PASS), 5 flip instances, 4 deliberately wrong ports, EXAMPLES.md, 8-item quiz, CHECKLIST, README, `_demo.sh` |
| Browser lab | 24-line `compact-1d.js` on the shared wrapper; 8 challenges auto-pass 8/8 on zero-edit Start→Check; 12 always-on toolbar buttons incl. Compact Y / 2D / Jog / Shear / Sequential / X graph | Self-contained `compact-1d-lab-model.js` + `compact-1d-strings.js` (en/fr/zh) + `compact-1d.js`; 9 challenges, **0/9 pass on load, Start, Reset, reveal**; X-only widgets; JSON-derived expectations |
| JS↔Python parity | 43 DELTA lines (wire-bbox, rounding, float policy, anchors, min_gap injection, output shapes) | Rebuilt model is 0 DELTA vs the Stage 2 checker and `common/solvers.py` on all instances + probes (276 PASS); upstream shared files untouched — their bugs are on the teacher list below |
| Site | none | This repo: trilingual (EN/FR/ZH) lessons-only GitHub Pages site — 5 animated lessons with voices + subtitles, one player per language, the 9-challenge lab, Track A, quiz, full transcript, EN\|FR\|中文 switcher, Light/Dark theme |

## Concepts taught (all inside the Lab 06 X-only boundary, D5)

1. **The 1-D compaction pass as a whole** — build graph → longest-path positions → rewrite the actual X
   coordinates (Lab 05's labels were bookkeeping; Lab 06 moves the geometry). One axis at a time.
2. **Before/after span + the `improved` flag** — width 20 → 14 on the canonical instance; `improved` =
   strict `after < before`; span measured on the bbox of ALL objects (wire included).
3. **Gaps shrink to exactly min_gap while legality is preserved** — A–B and B–C gaps 4 → 1; equality at
   min_gap is legal; wires are exempt; `is_legal(after) == true`.
4. **Y untouched in a pure X pass** — Y coordinates unchanged; wire W slides in X (4→0, 16→12) but stays
   legality-exempt; one-sentence handoff hook to Lab 07 (X then Y).

## Files changed

### Teacher clone `../eda-learning-lab06` (only the two allowed folders; uncommitted on `main` @ `003bcd4`)

- `courses/learn_compaction/module02-05-compact-1d/`: `transcript.md` (rewritten, retitled "1-D compaction
  (X pass)"), `EXAMPLES.md`, `quiz.json` (8 items), `CHECKLIST.md`, `README.md`, `assets/_demo.sh`,
  `examples/compact_1d_check.py` + `compact_node.mjs` + 5 flip-instance JSONs + `examples/wrong/` (4 wrong
  ports). The module's old `slides.md`/`outline.yaml`/`slides.pptx`/`slides.pdf`/`video.mp4`/`audio/`/
  `assets/steps/` are **left untouched** (D1) — see Findings.
- `platform/tools/compact-1d/`: `compact-1d-lab-model.js` (pure model, rules R1–R13, `applyAxisPositions`
  exported, everything derived from the JSON at runtime), `compact-1d-strings.js` (en/fr/zh same-shape),
  `compact-1d.js` (UI), `index.html` (retitled X-only), `tiny_compact.json` + `touching.json` (byte-identical
  copies), `tests/test_model_vs_checker.py` + `tests/test_lab_playwright.py`.

### This site repo

- `build_site.py`, `site_src/` (template + CSS + fonts), `i18n/` (strings.py; FR/ZH transcripts, EXAMPLES,
  quizzes, lab_strings.py), `tools/` (`check_sentences.py`, `strings_shape.mjs`, `test_site.py`,
  `test_lab_site.py`), `lessons/part-1..5/` (storyboard.json + README.md per part), `docs/` (built site,
  20.5 MB), `README.md`, `AGENTS.md`, this file, `ai-workflow/README.md`.

## The browser lab: 9 challenges (0/9 pass on load, Start, Reset, reveal — asserted EN/FR)

| id | level | learner builds | check pins (all JSON-derived) |
|---|---|---|---|
| `first-slide` | Intro | slide B so the A–B gap is exactly min_gap | gap == 1, B at x=5, A/C/W unmoved, legal |
| `wire-slides` | Intro | slide the wire W to its after-x | W at (0,7)-(12,7), cells unmoved, legal (wire exempt) |
| `compact-row-by-hand` | Intro | B→5, C→10 by hand | both gaps == min_gap, span == 16 (wire still at old extent) |
| `full-pass-by-hand` | Practice | the whole pass by hand incl. W | layout == derived after, span 14 < 20, Y untouched, legal |
| `run-compact-x` | Practice | press Run Compact X on the untouched starter | lastRun == derived run (20→14, improved true, 10 constraints), unedited |
| `run-twice-no-gain` | Practice | run the pass twice | lastRun == derived re-run (14→14, improved false — strict R9) |
| `pin-and-build` | Practice | pin A, then build the rest | A pinned + unmoved, full after layout, legal |
| `touching-by-hand` | Stretch | push B right to exactly min_gap (touching instance) | gap 0→1, span grows 8→9, legality flips false→true |
| `run-touching` | Stretch | run the pass on the touching starter | lastRun 8→9 improved false, legal after, gap == min_gap |

Widgets: min_gap trade-off slider with live winner badge (g=1→14, g=3→18, g=4 tie, g=5/6 starter wins),
step-by-step pass trace table, Compact-X replay stepper (prefix spans 20, 20, 20, 16, 14), live rule
checklist (BOUNDS/OVERLAP/MIN_GAP/Y_UNTOUCHED), hatched pinned zones, span counter with live `improved`
badge, gap-shrink overlay, Y-untouched indicator. Anti-gaming (D8): `setup` never runs the task; `check()`
is pure read-only behind a `userActed` gate set only by real DOM actions; no constant checks; every
challenge scoped to its precondition; all null state guarded; edit-after-method cancels the method; a
method run while pinned is refused; reveal taints until Reset.

## The five animated lessons

Scene `placement` (lesson-animator v5.9.1, D4); one storyboard per part drives all three languages; each
part opens by answering the previous part's card and ends with its own question card; every part has **2
mid-part "Pause & Predict" checkpoints + 1 closing card** (3 question overlays with `"correct"` options,
auto-pause, dimmed scene). Voices (D2 + the Stage 5b user override): EN `en-US-AndrewMultilingualNeural`,
FR `fr-FR-RemyMultilingualNeural`, ZH `zh-CN-YunxiNeural` — all `--rate=-4%`, word-boundary timings
`"words": "exact"` verified in every `timing-<lang>.json`. Each page carries the other two languages as
subtitles. The ZH voice was added by user instruction during Stage 5b, overriding D3's "ZH subtitles only".

Engine wishes Q7(a) and 1–8 (span counter, gap overlay, wire-as-line, per-cell glides, …) did **not**
land: the lessons pin the starter run / sizes / colors in the storyboard and the numbers ride in
`tag`/`stamp`/`compare` text copied from the checker `--json`. `check_lesson.py` reports "0 run(s)
replayed (none given: build with --data)" on every page — expected, documented per part.

## Tests (run 2026-12-22, Stage 6; site served with `serve.py docs 8090` on 127.0.0.1, server stopped after)

| Suite | Result |
|---|---|
| `build_site.py --repo ../eda-learning-lab06` | sentence check clean (34 slides, EN 145 = FR 145 = ZH 145, per-slide identical); players present en/fr/zh; docs built (20.5 MB) |
| `tools/test_site.py` | **326 checks, 0 failed** (en 100, fr 100, zh 100, static 26) — incl. player gates: Part 1 auto-load, theme sync into the iframe, subpath-safe switcher links, part pages subs/audio |
| `tools/test_lab_site.py` | **221 PASS, 0 FAIL** (en 110, fr 111) — anti-gaming matrices, 9 positives via real DOM, 10 negatives, all widgets, colours, no console/page/request errors |
| `check_lesson.py` on all 15 built part pages (en/fr/zh × parts 1–5) | **0 errors, 0 warnings** |
| Clone: `test_model_vs_checker.py` / `test_lab_playwright.py` / `compact_1d_check.py` | 276 PASS / 89 PASS / 103 PASS 0 FAIL 0 SKIP (Stage 2–4 suites, intact) |
| Clone `git status --porcelain` | changes only in `courses/learn_compaction/module02-05-compact-1d/` and `platform/tools/compact-1d/`; no `__pycache__` |

## Part lengths (voice-build timings, verified by `check_lesson.py` on 2026-12-22)

| Part | Title | Slides | Sentences | EN | FR | ZH |
|---|---|---|---|---|---|---|
| 1 | Labels are not cells | 1–6 | 27 | 112.5 s | 123.2 s | 120.7 s |
| 2 | The rewrite, cell by cell | 7–13 | 31 | 115.1 s | 132.2 s | 129.7 s |
| 3 | Gaps land on the minimum | 14–20 | 26 | 106.7 s | 120.4 s | 121.0 s |
| 4 | When the pass changes nothing | 21–27 | 32 | 120.2 s | 137.8 s | 137.5 s |
| 5 | Y untouched, and next | 28–34 | 29 | 126.5 s | 138.7 s | 138.2 s |
| | **Total** | 34 | 145 | **581.0 s (~9.7 min)** | **652.3 s (~10.9 min)** | **647.1 s (~10.8 min)** |

## Findings for the teacher

**Shared-file bugs in `platform/assets/` (read-only for this lab, D11 — not fixed here):**

1. `interactive-compaction-lab.js` `extraActions` renders 12 buttons unconditionally — Compact Y, Compact
   2D, Jog W, Shear, Sequential, X graph all **function** on the Lab 06 page (N+1 leak, closure row N1).
2. `compaction-core.js` hardcodes `MIN_GAP`/`CHIP`/`STARTER`/`GOLDENS` and never reads
   `tiny_compact.json`; `GOLDENS.xConstraintMin = 8` is stale (actual **10**: 4 size + 2 gap + 4 anchor);
   `GOLDENS.initialHeight = 6` contradicts the same file's own `layoutStats` (5).
3. JS `bbox`/`layoutStats` filter out wires; Python includes ALL objects (a zero-height wire counts as
   height 1 in `object_area`) → height 5 vs 6, `bbox.y1`, whitespace 196 vs 184, object_area 44 vs 56,
   `compact_1d` y spans, `compact_2d`/`sequential_compact` heights all diverge.
4. JS `Math.round` is half-up where Python `int(round())` is half-even; JS `applyPositions` is not
   exported (unprobeable). JS keeps floats where Python `int()`-truncates intervals/sizes/edge weights.
5. JS `buildConstraintGraph` always adds the `SRC_X` anchor even with no chip; JS
   `isLegal`/`compact1d`/`compact2d`/`sequentialCompact` cannot inject the JSON `min_gap` (hardcoded
   default 1). JS `compact2d` lacks `height_improved` and returns `objects` where Python returns the full
   `layout` dict.
6. The upstream browser lab auto-passes 8/8 on a zero-edit Start→Check: `setup` runs the task (6/8
   challenges), one challenge checks the constant `GOLDENS.compactXWidth === 14`, the `reset` check
   mutates state, the `legal` check is unscoped, and `after`/`before`/`improved` crash on null state
   after a workspace Reset.

**Shared quirks kept identical in both twins (documented as rules R12/R13 in EXAMPLES.md; the fix belongs
to the owning lab, not to Lab 06):**

- **P9** — `build_constraint_graph`'s first-overlap-only `break` yields illegal layouts on some inputs in
  BOTH twins. Owner: Lab 04 (graph construction).
- **P10** — `is_legal` does not catch the diagonal near-miss (`0<dx<gap` AND `0<dy<gap` simultaneously);
  equality at exactly min_gap passes. Owner: Lab 03 (`is_legal`).

**Do not run on this module:** the course generators and the `.cursor/skills/module-slides/` scripts —
they would rebuild slides/audio/video from the old thin transcript. The module's `build.log` notes a stale
WSL path (`/mnt/d/proj/...`).

**Stale media left untouched in the clone (D1):** `slides.md`, `outline.yaml`, `slides.pptx`,
`slides.pdf`, `video.mp4`, `audio/` (12 mp3), `assets/steps/*.png`, `assets/lab-starter.png`,
`assets/STEPS.md` describe the old 178-word transcript, not the rebuilt 34-slide one; the course lab
page's PPTX/PDF links 404 in the sparse clone. The course lab page "Next →" link points to
`../compact-2d/index.html` (Lab 07) — navigation only, left as-is.

**Findings for the lesson engine (lesson-animator), from the Stage 5b part READMEs:**

1. `build_lesson.py --data` does not accept the compaction checker `--json` yet (wish Q7(a)); wishes 1–8
   are listed in `../tools/lab06-notes/compaction_LESSON_PLANS.md`.
2. The placement scene draws a default 8×8 `pl-chip` tint at the floor corner when no heat block is
   present; the real 24×10 chip can only be pinned through a heat block, which draws the congestion lab's
   GCell lattice (banned here by the zero-overlap gate).
3. The bench readout shows wirelength — vacuous with `nets: []`.
4. A zero-height wire draws as an invisible rect (wire W is never seen in the lessons).
5. `placement.sizes` is global (no per-run sizes): the touching instance's cells draw 4×3 instead of 4×4,
   and a run missing a base cell crashes the frame loop — C/W are parked off-stage at (0, 24) as a
   workaround.
6. `build_player.py` emits `--back`/`--next-url` verbatim (only `--other` is rebased): one-level-too-deep
   inputs resolve locally but 404 on the GitHub Pages subpath. The Parts 1–2 players were rebuilt with
   corrected inputs in the Part 3 session; `tools/test_site.py` checks existence/relativity/`#part-N`
   carry, not link resolution — worth a resolution check.
7. ZH anchors resolve by substring on the joined normalized words: a bare digit matches inside longer
   numbers (`1` inside `14`) — use phrase anchors (e.g. `落在1`).

**Runner robustness (for auto-lab Step 7):** a vibe turn-limit exit (code 3) killed `run_lab.sh` via
`set -e`/`pipefail` before the stage gate ran (Stage 5b Part 1); `run_vibe` should tolerate a non-zero
vibe exit and let the gate decide.

## Open items before publishing

- The ZH transcript and ZH page strings are machine translation; a native reader must check them (D3/D21).
  The ZH voice track exists by user instruction (Stage 5b), overriding D3's subtitles-only plan.
- Engine wishes 1–8 are not landed; the lessons teach with the documented fallbacks (numbers in
  tag/stamp text). Upgrading them is a lesson-animator engine task, not a content rebuild.
- This repo is **not committed or pushed** and Pages is **not enabled** — publishing is the user's step
  (lab-upgrade rule 3; project Gate 6 auto-publish only on explicit request).

## Rebuild and publish

```bash
# from this repo
/home/capeur/eda-venv/bin/python build_site.py --repo ../eda-learning-lab06
/home/capeur/eda-venv/bin/python ~/.vibe/skills/lesson-animator/scripts/serve.py docs 8090 &   # stop it by pid afterwards
/home/capeur/eda-venv/bin/python tools/test_site.py && /home/capeur/eda-venv/bin/python tools/test_lab_site.py
# then, when asked: git add -A && git commit on main, gh repo create Capeur/eda-compaction-module-lab6,
# git push origin main, Pages on main /docs
```

## Gate 5 extras (2026-12-22)

Added the standing Gate-5 verification battery this suite predated, and fixed one real UI bug it caught.
Full record: `../tools/lab06-notes/compaction_GATE5_EXTRAS.md`. No commits/pushes; zero TTS/audio/timing changes.

- **`tools/test_site.py`** gained three suites (same `check()` style, selectors adapted to this repo):
  (a) mobile 390×844+touch (overflow, double-scrollbar, Pause & Predict card/option geometry + `touchscreen.tap`,
  lab tap-to-inspect parity) — 102 checks; (b) UI geometry + WCAG contrast ≥ 4.5:1 at 1360×1000 and 1024×768,
  EN/FR/ZH × light/dark, incl. state-driven lab probes — 428 checks; (c) GitHub Pages subpath +
  language-switcher click gate (shell `nav.langs` + in-player `.pl-links a[data-lang]`, EN→FR→ZH→EN, HTTP 200,
  zero 404/5xx/failed-request/console-error) — 8 checks. Total now **864 checks, 0 failed** (was 326).
- **Bug fixed (UI-only, site-side):** the lab's dark theme failed WCAG contrast because `build_site.py`'s
  `LAB_DARK_CSS` overrode only the neutral tokens. Measured before→after: `.panel-head h2` 2.34→12.7,
  `.rule.ok` 3.3→8.97, `.rule.bad`/`.gap-badge.bad` 2.71→7.52, `#lab-status.fail` 1.94→7.34,
  `#lab-status.pass` 1.73→8.43, `.chal-hint` 2.22→6.13. Fix = dark overrides for `--ok/--err/--warn/--signal`
  + `--ok-bg/--err-bg/--warn-bg` + `.panel-head` in `LAB_DARK_CSS`, then `build_site.py` rebuild. Teacher
  clone untouched; light mode unchanged; both pre-existing suites re-run green (326/0 and 221/0).
- **Last-question gate (v5.9.1):** `test_last_question.py` exit 0 (PASS) for EN, FR (`--prefix fr/`), ZH
  (`--prefix zh/`) and `--mobile` — no engine/player bug.
- **Reported for Step 7 (engine, not fixed here):** on a 390 px phone the 16:9 stage is ~200 px tall so the
  Pause & Predict card scrolls internally (options reachable/tappable after scroll, not all visible at once);
  and this repo uses a non-canonical warm/teal palette (contrast-compliant) rather than the canonical blue
  tokens. See the report for details and remaining risks.

---

## Mobile-First UI/UX Upgrade (2026-12-22)

UI/HTML/CSS/JS only. **Zero TTS regeneration** — no `.m4a` or timing files touched. Teacher clone untouched.

### Audit findings (Playwright, 390x844 portrait + 844x390 landscape, Light+Dark, EN/FR/ZH)

- **Shell horizontal overflow (Lab3 only):** 88px at 390x844 portrait, all languages/themes.
  Root cause: inline `<code>` elements with long shell commands in the "Implement" section
  (rendered markdown) did not wrap — `overflow-wrap: break-word` was missing on `.md code`.
- **Shell header:** nav links + EN|FR|中文 pill + theme toggle crammed at ≤640px (all repos).
- **Lab touch targets:** action buttons (Start/Check/etc.) were ~36px — below the 44px minimum.
- **Lab canvas:** constrained by panel padding, not full-bleed on phones.
- **Lab stack breakpoint:** `.tool-layout.split-wide` switched at 860px — too late for phones.

### Fixes applied

| Surface | Fix | File |
|---|---|---|
| Shell | `overflow-wrap: break-word` on `.md code`; `max-width:100%` + `overflow-x:auto` on `.md pre`/.md table | `site_src/page.css` |
| Shell | `overflow-x: hidden` on `html, body` (safety net) | `site_src/page.css` |
| Shell | Compact header at ≤640px: `flex-direction: column`, `position: static`, tightened padding | `site_src/page.css` |
| Shell | CJK badge fix: `min-width: 2.6rem` + symmetric padding on `a[hreflang="zh"]` | `site_src/page.css` |
| Shell | ≥44px touch targets on all interactive elements at ≤640px | `site_src/page.css` |
| Shell | `touch-action: manipulation` on buttons/links | `site_src/page.css` |
| Shell | Dynamic iframe auto-height: ResizeObserver on `contentDocument` + `resize` + `orientationchange` + `visualViewport` | `site_src/index.html.tmpl` |
| Shell | Landscape phone (`max-width:900px` and `max-height:500px`) media query | `site_src/page.css` |
| Lab | Single-column stack at ≤980px (was 860px for `.split-wide`) | `site_src/lab-mobile.css` |
| Lab | Full-bleed fluid canvas: `width:100%`, `aspect-ratio:24/16`, `touch-action: manipulation` | `site_src/lab-mobile.css` |
| Lab | ≥44px touch targets on `.btn`, `.tool-actions .btn`, `select` | `site_src/lab-mobile.css` |
| Lab | Compact challenge panel + collapsible starter note on phones | `site_src/lab-mobile.css` |
| Lab | Scrollable metrics readout (`max-height:40vh`) | `site_src/lab-mobile.css` |
| Lab | Compact lab header at ≤640px | `site_src/lab-mobile.css` |
| Lab | CJK badge fix in lab header nav | `site_src/lab-mobile.css` |
| Build | `build_site.py` injects `site_src/lab-mobile.css` into every built lab page (reproducible) | `build_site.py` |

### Verification (all green)

- `tools/test_site.py`: **864 checks, 0 failed**
- `tools/test_lab_site.py`: **221 PASS, 0 FAIL**
- `check_lesson.py`: 15/15 lesson pages (5 parts × EN/FR/ZH), **0 errors, 0 warnings**
- `test_last_question.py`: **PASS** × 3 (EN, FR `--prefix fr/`, ZH `--prefix zh/`)
- Mobile audit (390x844 + 844x390, Light+Dark, EN/FR/ZH): **0 horizontal overflow** on shell, player, lab
- Subpath switcher gate: **PASS** (included in test_site.py)
- WCAG contrast: **PASS** (included in test_site.py geo probes)

### Step 7 (skill feedback loop)

Folded back into `~/.vibe/skills/` at commit `551d7ef0961e49d98985356048d66bddca4ffa17`:
- `lesson-animator/reference/mobile-ui-reference.css` — 8 documented bug classes with proven fixes
- `auto-lab/scripts/mobile_audit.py` + `find_overflow.py` — reusable Playwright audit scripts
- `auto-lab/SKILL.md` — standing rules §7 updated; Gate 5 gained mandatory 844x390 landscape pass
- `lesson-animator/CHANGELOG.md` — 5.9.3 entry (reference-only, engine unchanged at 5.9.1)

---

## Mobile Video Player Layout Fix (2026-12-22) — lesson-animator v5.10.0

UI/HTML/CSS/JS only. **Zero TTS regeneration** — zero `.m4a` or timing files modified (verified via `git status`).
Rebuilt from cached audio + timings via `build_lesson.py` + `build_player.py` + `build_site.py`.

### Problems fixed (proven at 390x844 on real phone viewports)

1. **Stage too small (~50–76% of viewport width)** — stacked horizontal padding/borders across
   site shell `.lessons-card` → `player.html` `body`/`.pl-wrap` → lesson part `body`/`.wrap`
   (including the v5.4 `html.embedded .wrap { padding: 14px 16px 6px; }` rule) → `.player` card
   (1px border + 14px radius) squeezed the 16:9 stage.
2. **Control bar clipped off the right edge** — the v5.8 ≤640px layout used
   `grid-template-areas: "scrub scrub" "play opts"` with the 44px play button in a left column,
   squeezing `.opts` so the 1.5× speed button, subtitles dropdown and volume slider were cut off.
   Transport height was 283px.
3. **No fullscreen button** — phone users had no way to enlarge the stage.

### Fixes (lesson-animator v5.10.0 engine + repo shell CSS)

| Surface | Fix |
|---|---|
| `engine/lesson.css` | Full-bleed at ≤640px: `body` padding 0, `.wrap` max-width 100%, `.player` border 0 + radius 0. Override `html.embedded .wrap` padding at END of file (specificity: v5.4 rule comes later). |
| `engine/lesson.css` | Compact 2-row control bar: flat grid (`.time` out of `.scrub`, `.seg` out of `.opts`). Mobile areas: `"scrub scrub scrub scrub"` / `"play time seg fs"` / `"opts opts opts opts"`. Hide 1.25×/1.75× speed buttons on phones. Compact sizing: 12.5px font, 6px 10px padding, 38px min-height, `min-width: 0`. |
| `engine/lesson.css` | Captions tightened: 15px font, 8px 10px padding, min-height 2.8em. |
| `engine/lesson-engine.js` | Transport HTML flattened; new `.fsbtn` fullscreen button (Fullscreen API + webkit fallback + `fullscreenchange` sync); new I18N key `fullscreen` (en/fr/zh). |
| `engine/player.html` | At ≤640px when embedded: `body`/`.pl-wrap` padding 0; `.pl-top`/`.pl-parts`/`.pl-bar` get 6px side margin. |
| `site_src/page.css` | Full-bleed lessons section at ≤640px: `#lessons .wrap-wide` padding 4px, `.lessons-card` padding 0 + no side borders. |

### Measured results (390x844 portrait, embedded via site shell)

| Metric | Before | After |
|---|---|---|
| Stage width | ~297px (76% of 390px) | **382px (98% of 390px, 100% of iframe)** |
| Transport height | 283px | **155px** |
| Clipped controls | speed/subtitles/volume cut off | **0 clipped** |
| Player border/radius | 1px / 14px | **0px / 0px** |
| Fullscreen button | none | **⛶ present** |

### Verification (all green)

- `check_lesson.py`: 15/15 part pages (5 parts × EN/FR/ZH), **0 errors, 0 warnings**
- `tools/test_site.py`: see per-repo counts in commit message
- `tools/test_lab_site.py`: see per-repo counts in commit message
- `test_last_question.py`: **PASS** × 3 (EN, FR, ZH)
- Upgraded `mobile_audit.py` (inside-iframe assertions): **72 checks, 0 failed** per repo —
  stage ≥85% of viewport, zero clipped controls, fullscreen button present, fresh screenshots

### Step 7 (skill feedback loop)

Folded into `~/.vibe/skills/` at commits `28f2f3f` (v5.10.0 engine) + `b2530b2d69af18141aafbe57bfea5890eb1d5f04` (specificity fix):
- `lesson-animator/engine/lesson.css` + `lesson-engine.js` + `player.html` — v5.10.0 engine
- `lesson-animator/CHANGELOG.md` — 5.10.0 entry
- `auto-lab/scripts/mobile_audit.py` — inside-iframe stage-width + clipped-controls assertions
- `auto-lab/SKILL.md` — Gate 5 mandatory inside-iframe player assertions

---

## Desktop Transport Bar Regression Fix (2026-12-22) — lesson-animator v5.10.1

UI/CSS only. **Zero TTS regeneration** — zero `.m4a` or timing files modified (verified via sha256
before/after snapshots + `git status`: only `docs/{,fr,zh}/lessons/` part pages + players changed).
Rebuilt from cached audio + timings via `build_lesson.py` + `build_player.py`
(15 part pages + 3 players).

### Problem (v5.10.0 regression, observed at ~1280px desktop)

1. **Scrubber crushed to ~30–48px** — the v5.10.0 desktop grid (`auto 1fr auto auto auto`, areas
   `"play scrub seg opts fs"` / `". time . . ."`) let the auto columns (seg 240px + opts ~518px
   max-content) take everything, leaving the `1fr` scrub column ~3% of the player width.
2. **Time readout wrapped vertically into 3 lines** ("0:00" / "/" / "1:47", measured 32×60px) — it
   sat in the crushed column with no `white-space: nowrap`.
3. **"Sounds" wrapped onto a stray second row** under the volume slider (`.opts` `flex-wrap: wrap`
   under grid pressure).

### Fix (lesson-animator v5.10.1, `engine/lesson.css` — additive only)

All new rules live in `@media (min-width: 641px)` blocks appended at the END of the file, so the
≤640px mobile cascade is bit-for-bit unchanged (verified: **0 differing pixels** vs v5.10.0 at
390×844; identical stage/transport metrics).

- Desktop (>640px) is now a **2-row flex layout**: row 1 = full-width `.scrub` (`flex: 0 0 100%`);
  row 2 = single line — [play] + [.time `nowrap`, `flex-shrink: 0`] on the left, `.seg`'s
  `margin-left: auto` pushing [seg] + [.opts `flex-wrap: nowrap`] + [.fsbtn `order: 1` — the DOM has
  fsbtn before opts; the v5.10.0 grid placed it last via grid-area] to the right. Every row-2 item
  is `flex-shrink: 0` (nothing squishes); `.transport` keeps `flex-wrap: wrap` as an anti-clipping
  safety valve (narrow widths wrap controls to extra rows instead of clipping off the right edge).
- Compact sizing fits the ~880px transport content of a 1280px desktop embedded via
  shell→player→part: 12.5px fonts, 5px 6–7px button padding, 50px volume slider, 3px opts gap, 6px
  column gap, 42px play / 36px fullscreen, `.scrub input { margin: 0 }` (Chromium UA gives range
  inputs a 2px margin that overhangs the track).
- Intermediate tier (641–939px part-page width) hides the 1.25×/1.75× pills + subtitles label text
  (the mobile pattern) + smaller volume, so row 2 stays one line at 1024×768 and 844×390 landscape.

### Measured results (1280×800 desktop, embedded via site shell → player → part)

| Metric | Before (v5.10.0) | After (v5.10.1) |
|---|---|---|
| Scrub width | 32px (**3.4%** of player) | **882px (96.3%)** via shell / 914px (96.4%) via player |
| Time readout | 32×60px (3 vertical lines) | **88×19px (single line)** |
| Row-2 controls | multiple rows, "Sounds" wrapped | **5/5 on one row, opts one row, 0 clipped** |
| Mobile 390×844 | stage 100% of iframe, 0 clipped | **unchanged — pixel-identical (0 diff px)** |

### Verification (all green)

- `check_lesson.py`: 15/15 part pages (5 parts × EN/FR/ZH), **0 errors, 0 warnings**
- `tools/test_site.py`: **864 checks, 0 failed**
- `tools/test_lab_site.py`: **221 PASS, 0 FAIL**
- `test_last_question.py`: **PASS** × 4 (EN, FR `--prefix fr/`, ZH `--prefix zh/`, mobile)
- Upgraded `mobile_audit.py` (with the new mandatory desktop transport gate): **108 checks, 0 failed** —
  desktop 1280×800 (via player AND shell, EN/FR/ZH): scrub ≥70% of player, time ≤28px single line,
  row 2 single row, opts single row, scrub own row, zero clipping + fresh desktop screenshots;
  mobile 390×844 + 844×390 (Light+Dark, EN/FR/ZH): stage ≥85%, zero clipped controls, fsbtn present

### Step 7 (skill feedback loop)

Folded into `~/.vibe/skills/` at commit **`e1a2813d4523bf8da687b23b571fcdcaa4e0b32f`**:
- `lesson-animator/engine/lesson.css` — v5.10.1 desktop 2-row flex transport (+ `VERSION = "5.10.1"` in `build_lesson.py`)
- `lesson-animator/CHANGELOG.md` + `SKILL.md` — 5.10.1 entries
- `auto-lab/scripts/mobile_audit.py` — mandatory desktop transport regression assertions at 1280×800
  (validated: the gate FAILS on v5.10.0 builds — scrub 3.4%, time 60px, opts wrapped — and passes on v5.10.1)
- `auto-lab/SKILL.md` — Gate 5 documents the mandatory desktop transport regression gate

---

## Hybrid Adaptive Mobile Video (2026-12-22) — lesson-animator v5.11.0

UI/HTML/CSS/JS only. **Zero TTS regeneration** — zero `.m4a` or timing files modified (verified via sha256
before/after snapshots: 76 media files checksummed, 0 changed). Rebuilt from cached audio + timings via
`build_lesson.py` + `build_player.py` (15 part pages + 3 players) + `build_site.py` (shell regenerated from
the patched sources: `build_site.py` iframe allow chain, `site_src/index.html.tmpl` sizeFrame guards +
pseudo-fs listener, `site_src/page.css` v5.11.0 block — applied idempotently by
`tools/patch_shell_v5110.py`). `tools/test_site.py`'s iframe-allow assertion updated to the new
`allow="autoplay; fullscreen; screen-wake-lock"` contract.

### What shipped

1. **Smart fullscreen** (`engine/lesson-engine.js`): `.fsbtn` tries native `requestFullscreen()`
   synchronously inside the tap handler, then `screen.orientation.lock("landscape")` on resolve
   (`unlock()` on exit). Both chain iframes carry `allowfullscreen` +
   `allow="autoplay; fullscreen; screen-wake-lock"` (player `.pl-frame`, shell `.lesson-player`).
2. **iOS pseudo-fullscreen fallback**: when native is unavailable/rejects (iPhone Safari), a CSS
   pseudo-fullscreen activates and posts `{type:"lesson-pseudo-fs"}` up part → player → shell; the
   top-level iframe expands to `position:fixed; inset:0; 100vw/100dvh; z-index:9999` with body scroll
   locked, plus a compact dismissible localized "Rotate phone for widescreen" hint (EN/FR/ZH) in
   portrait. Second tap restores every level cleanly.
3. **Screen Wake Lock** while playing (released on pause/ended/visibilitychange, silently skipped
   when unsupported/denied).
4. **Automatic landscape theater mode** at `(orientation:landscape) and (max-height:500px)`: shell
   chrome collapses (title card folded, player iframe viewport-locked via CSS `!important`), player
   chrome compacts (single-line title, one-row part list, nav folded, `.pl-frame` viewport-locked),
   part page folds its header and sizes the stage from the available HEIGHT with the exact 16:9 box
   preserved (`width: min(100%, (100dvh - chrome) * 16/9)`, centered) — zero overflow, zero clipping.

### Measured results (upgraded `viewport_audit.py` — gates validated to FAIL on the pre-v5.11.0 build first)

| Metric | Before (v5.10.1) | After (v5.11.0) |
|---|---|---|
| Landscape 844×390 part iframe viewport (via player) | 1250px content-sized (stage overflowed screen) | **314px viewport-locked** |
| Landscape 844×390 stage (via player / via shell) | 770×433 / 712×401 (overflowing) | **348×196 / 338×190 (16:9, fits)** |
| Landscape transport | below the fold | **visible, 0 clipped, captions non-overlapping** |
| Pseudo-fullscreen (stubbed reject) | none | **part→player→shell activate + restore, EN/FR/ZH** |
| Portrait 390×844 stage | 100% of iframe | **unchanged — 100%, 0 clipped** |
| Desktop 1280×800 scrub | 96.3–96.4% | **unchanged — 96.3–96.4%, time single line** |

### Verification (all green)

- `check_lesson.py`: 15/15 part pages (5 parts × EN/FR/ZH), **0 errors, 0 warnings**
- `tools/test_site.py`: **864 checks, 0 failed**
- `tools/test_lab_site.py`: **221 PASS, 0 FAIL (221 checks)**
- `test_last_question_parallel.py`: **4/4 PASS** (EN/FR/ZH/mobile concurrent)
- Upgraded `viewport_audit.py` (with the mandatory v5.11.0 gates): **189 checks, 0 failed** — iframe allow chain,
  844×390 landscape theater (via player AND shell), pseudo-fs full-chain fallback + restore,
  portrait + desktop regression passes, fresh screenshots visually inspected

### Step 7 (skill feedback loop)

Folded into `~/.vibe/skills/` at commit **`474e463f09dc2d521df5e6123a7a6b2f16d1fa5f`**:
- `lesson-animator/engine/lesson-engine.js` — hybrid fsbtn handler (native + orientation lock + pseudo-fs
  fallback + rotate hint) + Screen Wake Lock; `engine/player.html` — allow chain + pseudo-fs relay +
  theater CSS; `engine/lesson.css` — pseudo-fs + theater blocks (additive, appended at end of file);
  `VERSION = "5.11.0"`; CHANGELOG + SKILL.md entries with measured metrics
- `auto-lab/scripts/viewport_audit.py` — mandatory v5.11.0 gates (allow chain, landscape theater,
  pseudo-fs fallback), validated to FAIL on pre-v5.11.0 builds (24/24 new assertions failed on v5.10.1)
- `auto-lab/SKILL.md` — Gate 5 documents the new mandatory gates
