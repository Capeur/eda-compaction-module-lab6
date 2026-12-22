# HOW_IT_WAS_MADE — eda-compaction-module-lab6 (learn_compaction Lab 06, 1-D compaction / X pass)

Built 2026-12-22 by the auto-lab pipeline (Full-Auto, no approval pauses) for course `learn_compaction`,
module `module02-05-compact-1d`, tool `compact-1d`, **Lab 06** (website crumb `data-lab-crumb` verified
three ways: static HTML, `platform/assets/catalog.json`, rendered headless), scene `placement`
(lesson-animator v5.9.1 engine; the legalization-course precedent for cell-moving lessons on a chip
floor, SA widgets auto-hidden per v5.5). Teacher clone `eda-learning-lab06` was never committed or
pushed (read-only source repo rule). One mid-pipeline recovery: the Stage 5b Part 1 session hit its
turn limit; Part 1 was re-verified manually and the remaining parts resumed individually (details in
§3/§4 and `tools/lab06-notes/compaction_UPGRADE_NOTES.md` §16–§18).

## 1. Skill & Engine Provenance

- `~/.vibe/skills` git commit at publish time: **`06a37d3898456b6c988c2f576d5ce6f0dea80fe9`**
  (Step 7 follow-up, this lab; parent **`77cfd837004d02b588e2c38abc121fc02d54e9eb`** = this lab's
  main Step 7 commit; before that `a5e57d2` auto-lab mandatory last-question gate, `acf32e7`
  lesson-animator v5.9.1 engine fix).
- auto-lab gate version: standing gates 2026-12-15 + 2026-12-21 pre-flight checks + ZH-native runner,
  plus the 2026-12-22 additions folded back from this lab (see §5): `MAX_TURNS=250` for
  `--stage 5b --part N`, `run_vibe` turn-limit tolerance, the shared `tools/lab<NN>-notes/` convention,
  and standing UI rule 8 (dark-theme semantic colors). See `~/.vibe/skills/auto-lab/SKILL.md`.
- lesson-animator **`VERSION = "5.9.1"`** (engine, `scripts/build_lesson.py`), scene `placement`;
  scripts at **5.9.2** (scripts-only `build_player.py` verbatim-link warning — engine intentionally
  not bumped, no part-page rebuild required; see `lesson-animator/CHANGELOG.md`).
- Voices: Edge TTS `en-US-AndrewMultilingualNeural` / `fr-FR-RemyMultilingualNeural` /
  `zh-CN-YunxiNeural`, all at `--rate=-4%`, word-exact WordBoundary timings, resumable per-sentence
  cache (site repo `.cache/voice/`). The ZH voice track was built per the ZH-native runner prompt,
  overriding the site AGENTS.md's earlier subtitles-only plan (D3) — recorded in
  `compaction_UPGRADE_NOTES.md` §18 and `WHAT_CHANGED.md`.
- Curriculum boundaries: `tools/compaction-synthesis/CURRICULUM_MAP.md` (course-level map for
  learn_compaction Labs 01–12, drafted for this run; Lab 06 row: owns the 1-D pass
  `compact_1d(layout,'x')` — coordinate rewrite, before/after span 20→14, improved flag, gaps →
  min_gap, Y untouched; N−1 bridge from Lab 05 longest-path labels; handoff hook to Lab 07 2-D;
  N+1 ban: no Compact Y / 2D / jog / shear / sequential / benchmark).

## 2. Phase-1 Audit Findings (Gate 0 — read-only, 2026-12-22)

Full report + evidence: `tools/lab06-notes/GATE0_AUDIT.md` (probes: `compaction_probe_core.{mjs,py}`,
`compaction_diff_dumps.py`, `compaction_antigame.py`, `compaction_dump_{js,py}.json`,
`compaction_diff.txt`, `compaction_antigame.json`, `compaction_shots/`). Clone verified clean before
and after (`git status --porcelain` empty, still `main` @ `003bcd4`).

1. **Anti-gaming loopholes (upstream `platform/tools/compact-1d`): 8/8 challenges auto-pass** on
   Start→Check with zero learner edits — 6/8 run `api.compactX()` inside `setup` (the setup performs
   the task), the `reset` challenge's `check()` itself calls `compactX()+reset()` (state-mutating),
   the `golden` challenge tests the constant `GOLDENS.compactXWidth === 14`; Start+Reset+Check also
   crashed 3 challenges on unguarded `getLast()` null reads. Load-only was 0/8 (Check disabled — the
   only working guard). The same pattern exists in all 10 upstream compaction tools.
2. **N+1 widget leaks (empirically confirmed on the rendered Lab 06 page):** the shared toolbar
   (`platform/assets/interactive-compaction-lab.js` `extraActions`) renders and wires **Compact Y,
   Compact 2D, Jog W, Shear, Sequential** (Labs 07/07/08/09/10) plus **X graph** (Lab 04) on the
   Lab 06 page; the title/idle prompt said "X or Y". None of Lab 06's four owned widgets (replay
   stepper, span counter, gap-shrink overlay, Y-untouched indicator) existed upstream.
3. **JS-vs-Python parity DELTAs** (JS twin `platform/assets/compaction-core.js` vs
   `common/solvers.py`, canonical `tiny_compact.json` + synthetic probes; 43 diff lines, classified):
   - **Wire-bbox class (largest):** JS `bbox`/`layoutStats` exclude wires, Python includes them →
     height 5 vs 6, `bbox.y1` 6 vs 7, `object_area` 44 vs 56, whitespace 196 vs 184; cascades into
     `compact_1d_y` spans (5→5 vs 6→7), `compact_2d` heights + missing `height_improved`,
     `sequential_compact` heights. Visible live on the upstream page (`span: 20 × 5`).
   - **Rounding:** `Math.round` half-up vs `int(round())` half-even (diverge at 0.5/2.5/4.5/10.5);
     JS `applyPositions` not exported; float end-to-end probe diverges (after_span 6 vs 5).
   - **Weight cast:** Python `longest_path_compact` `int()`-casts edge weights (2.5→2.0), making its
     1e-12 epsilon unreachable via the public API (JS 2.000000000002 vs PY 2.0).
   - **Structural:** JS always adds the SRC anchor even without a chip (5 vs 3 edges); default
     `is_legal` uses hardcoded `MIN_GAP=1` vs Python reading `layout["min_gap"]` (true vs false at
     min_gap=3).
   - **Hardcoded constants:** `MIN_GAP`/`CHIP`/`STARTER` match the JSON today but are never read from
     it; `GOLDENS.initialHeight: 6` contradicts the JS core's own derived 5; **`GOLDENS.xConstraintMin:
     8` is stale — the actual x-axis edge count is 10 in BOTH twins** (4 size + 2 gap + 4 anchor).
   - **0 DELTA (parity confirmed) on Lab 06's owned pass:** x/y constraint graphs (identical ordered
     edge lists), longest-path positions (`L_A=0…R_C=14`, `L_W=0, R_W=12`), **compact_1d X 20→14 with
     identical coordinates, Y untouched**, `is_legal` starter/after-x/after-y, and the shared quirks
     (first-overlap `break`, wire-only-in-x-graph, diagonal near-miss blind spot, equality-at-gap
     passing, touching pairs get gap edges, epsilon-below/source-forcing).
4. **Binding fix list** (report §5) fed the Stage 1/2/4 prompts via `GATE0_READ`; closure map
   (P1–P10 parity/rules, A1–A7 anti-gaming, N1–N5 scope) recorded in
   `compaction_UPGRADE_NOTES.md` §12/§14 — all closed by the rebuild.

## 3. Build Pipeline (exact commands)

Orchestration: `tools/run_lab.sh --course learn_compaction --module module02-05-compact-1d --tool
compact-1d --lab 06 --scene placement` — full run at `MAX_TURNS=120` (stages 1–5 + 5b part 1), then
per-part resumes at `MAX_TURNS=250 --stage 5b --part N` (N=2..5) and `--stage 6`, after the Part 1
turn-limit stop (vibe exit 3 killed the runner at the `run_vibe` line before the gate — runner bug
fixed in Step 7, see §5). Each stage ran in its own fresh `vibe` session; logs in
`tools/lab06-notes/logs/` (2026-12-22 timestamps; the directory is shared with the learn_congestion
Lab 06 notes — see `tools/lab06-notes/README-shared-dir.md`).

- **Stage 1 (audit):** `lab-upgrade/scripts/audit_lab.py` + `lint_transcript.py`, goldens
  cross-checked against `platform/assets/*.js` with node → module `UPGRADE_NOTES.md` §0–§11.
- **Stage 2 (content/goldens):** `examples/compact_1d_check.py` (rules R1–R13, `--show`, `--impl`,
  `--vs-node`, `--json` placement-scene format) + `examples/compact_node.mjs`, 6 instances
  (tiny_compact, already_compact, touching, min_gap3, no_wire, two_rows) + `wrong/` implementations
  (all proven to fail), EXAMPLES.md, quiz.json, CHECKLIST.md, README.md, `assets/_demo.sh`.
- **Stage 3 (script):** `transcript.md` rewritten — 34 slides, 5 parts, 145 sentences, 1,129 spoken
  words, lint 0 problems; `tools/lab06-notes/compaction_LESSON_PLANS.md` (placement-scene plans,
  existing engine features only) + `compaction_stage3_facts.py`.
- **Stage 4 (browser lab):** `platform/tools/compact-1d/` rebuilt as pure model
  (`compact-1d-lab-model.js`, rules ported from the checker, JSON-derived expectations, half-even
  rounding, exported `applyAxisPositions`) + strings (`compact-1d-strings.js`, EN/FR/ZH same-shape) +
  UI on the read-only generic chrome (upstream `interactive-compaction-lab.js` deliberately not
  imported); 9 challenges, X-only scope; pedagogy widgets as pure views (min_gap trade-off slider
  with live winner badge, pass trace table, Compact-X replay stepper, live rule checklist, hatched
  forbidden zones for pinned objects, span/improved badge, gap-shrink overlay, Y-untouched
  indicator); tests `test_model_vs_checker.py` + `test_lab_playwright.py`.
- **Stage 5 (site):** `eda-compaction-module-lab6` created from `eda-placement-module-lab7`
  (fresh `git init -b main`); `build_site.py --repo <clone>` builds trilingual `docs/{,fr/,zh/}`
  shells + lab copies + ZH strings; EN|FR|中文 switcher, Light/Dark toggle (`localStorage
  ["site-theme"]`, storage-event sync into iframes), wide lesson-player wrap, Part-1 auto-load gates.
- **Stage 5b (lessons, per part):** `draft_timing.py` → `check_lesson.py` 0/0 → `voice_build.py`
  (EN/FR/ZH, `--rate=-4%`, workdir `.cache/voice`) → `subs_build.py` → `build_lesson.py --subs`
  into `docs/<lang>/lessons/part-N` → `check_lesson.py` 0/0 on all three → `build_player.py` per
  language (`--back ../index.html#lessons --next-url ../tools/compact-1d/index.html --storage-key
  lab06-lessons`) → `build_site.py` rebuild → `tools/test_site.py` + `tools/test_lab_site.py`.
  Mid-part "Pause & Predict" checkpoints (2 per part + closing question) placed pre-reveal.
- **Stage 6 (hand-off):** site rebuilt, both suites re-run, `WHAT_CHANGED.md` +
  `ai-workflow/README.md` written, `UPGRADE_NOTES.md` copied to
  `tools/lab06-notes/compaction_UPGRADE_NOTES.md` and deleted from the module.
- **Orchestrator recoveries (zero TTS):** (a) Part 1 gate re-verified manually after the turn-limit
  stop (`check_lesson.py` 0/0 ×3 languages, site rebuild, both suites); (b) FR/ZH players rebuilt
  with correct `--back`/`--next-url` depth (the cut session had shipped `../../…` — one level too
  deep; both flags are emitted verbatim by `build_player.py`); (c) Gate 5 extras run (below).

## 4. Verification Evidence (exact commands and recorded counts)

| Check | Command | Result |
|---|---|---|
| Sentence parity | `~/eda-venv/bin/python -B tools/check_sentences.py` (site repo) | 34 slides; EN = FR = ZH, 145 sentences per slide; clean, exit 0 |
| Checker self-test | `python -B examples/compact_1d_check.py` (module) | **103 PASS, 0 FAIL, 0 SKIP** (6 instances + rounding/quirk/is_legal probes) |
| JS-vs-Python parity | `python -B examples/compact_1d_check.py --vs-node` | **bit-for-bit agreement, 1 PASS 0 FAIL** (6 instances + all probes) |
| Spoken-facts check | `python -B tools/lab06-notes/compaction_stage3_facts.py` | **81 PASS, exit 0** (negative test on a copy: FAIL, exit 1) |
| Transcript lint | `python ~/.vibe/skills/lab-upgrade/scripts/lint_transcript.py <transcript>` | 0 problems, 0 info lines; 1,129 words (~7.5 min) |
| Lab model vs checker | `python -B platform/tools/compact-1d/tests/test_model_vs_checker.py` (clone) | **276 PASS, 0 FAIL** (0 DELTA vs checker + GOLDENS + `common/solvers.py` twin; 4 tamper negatives caught) |
| Lab Playwright | `python -B platform/tools/compact-1d/tests/test_lab_playwright.py` (clone) | **89 PASS, 0 FAIL** (positives incl. real canvas clicks, negatives, all widgets, purity, FR smoke) |
| Anti-gaming invariant | inside both lab suites + site suites | **0/9** cleared on load/Start/Reset/Reveal/Reveal+edit (upstream was **8/8**); real-action passes work; edit-after-method cancels; method-while-pinned refused |
| Lesson pages (5 parts × 3 languages) | `python ~/.vibe/skills/lesson-animator/scripts/check_lesson.py docs/{,fr,zh}/lessons/part-*/index.html` | all **15 pages: 0 errors, 0 warnings**; words=exact ×3 voices; CJK anchors resolve; 3 checkpoints per part |
| Site suite (final, incl. Gate 5 extras) | `python -B tools/test_site.py` (serve.py docs :8090, Range support) | **864 checks, 0 failed** = 326 base (EN/FR/ZH 100 each + static 26) + **mobile 390×844+touch 102** + **geometry/WCAG 428** (incl. **328 computed-contrast probes ≥ 4.5:1**, state-driven badges incl.) + **GitHub-Pages-subpath switcher click gate 8** (shell `nav.langs` + in-player `.pl-links a[data-lang]`, EN→FR→ZH→EN, all HTTP 200 under `/eda-compaction-module-lab6/`, zero 404/5xx/console errors) |
| Lab site suite (final) | `python -B tools/test_lab_site.py` | **221 PASS, 0 FAIL** (EN 110, FR 111; widgets; 0/N anti-gaming; trilingual chrome) |
| Last-question regression gate (MANDATORY) | `python ~/.vibe/skills/auto-lab/scripts/test_last_question.py <repo> --part part-1` [+ `--prefix fr/`] [+ `--prefix zh/`] [+ `--mobile`] | **exit 0 PASS ×4** (EN, FR, ZH, mobile 390×844): wrong+right branches, no navigation before genuine `ended`, countdown never armed early, tail resumes without EOF overshoot/restart, auto-advance only after `ended` |
| Player link integrity | orchestrator link-resolution script over all 3 players | **12/12 links resolve** to existing files (back, next-url, voice switchers) — after the FR/ZH depth fix |
| Clone boundaries | `git -C eda-learning-lab06 status --porcelain` | changes only in `courses/learn_compaction/module02-05-compact-1d/` + `platform/tools/compact-1d/`; nothing committed; no `__pycache__` |

**Bug found and fixed during Gate 5 extras (UI-only, zero TTS):** the lab **dark theme failed WCAG
contrast** because `build_site.py`'s `LAB_DARK_CSS` overrode only neutral tokens — measured before→
after: `.panel-head h2` 2.34→12.7, `.rule.ok` 3.3→8.97, `.rule.bad`/`.gap-badge.bad` 2.71→7.52,
`#lab-status.fail` 1.94→7.34, `#lab-status.pass` 1.73→8.43, `.chal-hint` 2.22→6.13. Fixed with dark
overrides for `--ok/--err/--warn/--signal` + bg variants + `.panel-head`, then `build_site.py`
rebuild; light mode unchanged; both pre-existing suites re-run green. Full report:
`tools/lab06-notes/compaction_GATE5_EXTRAS.md`.

Total lesson audio: **≈ EN 9.7 min / FR 10.9 min / ZH 10.8 min** (5 parts each; per-part lengths in
`WHAT_CHANGED.md`). Part 1: EN 112.5 s / FR 123.2 s / ZH 120.7 s.

**Known notes (documented, not blocking):** (a) the ZH page/lab text is machine translation — a
native-reader check is still owed (flagged at Stage 6); (b) on a 390 px phone the 16:9 stage is
~200 px tall so the Pause & Predict card uses the designed v5.8 internal-scroll fallback (options
in-viewport, ≥ 44 px, tappable after scroll — verified by the mobile suite); (c) this repo uses a
warm/teal palette rather than the canonical blue tokens — contrast-compliant (328 probes ≥ 4.5:1),
deviation documented in `compaction_GATE5_EXTRAS.md`.

## 5. Skill Feedback Loop (Step 7)

Folded back into `~/.vibe/skills` in two commits:

**`77cfd837004d02b588e2c38abc121fc02d54e9eb`** ("Step 7 (learn_compaction Lab 06): runner
turn-limit robustness, build_player verbatim-link validation, shared notes-dir convention,
compaction Gate 0 probes"):

1. **`auto-lab/SKILL.md` pre-flight** — `MAX_TURNS=250` for `--stage 5b --part N` (120 proven
   insufficient for a part session with a cold voice cache: Part 1 hit the limit mid-build);
   `run_vibe` must tolerate non-zero vibe exits (turn-limit stops) so the stage gate decides
   pass/fail; the **shared `tools/lab<NN>-notes/` convention** (`<course_short>_` prefixes,
   `README-shared-dir.md`, pre-launch exact-filename check so gates/injections read the current
   course's files — proven: Stage 5b would have read the congestion Lab 06 lesson plans).
2. **Workspace `tools/run_lab.sh`** (outside the skills repo, recorded for provenance): `run_vibe`
   now wraps the vibe pipeline in `set +e` + `PIPESTATUS` warning instead of dying on vibe's
   turn-limit exit before the gate. Pre-flight `check_runner_prompts.py` re-run: exit 0.
3. **`lesson-animator/scripts/build_player.py` v5.9.2 (scripts-only)** — WARNING when `--back` /
   `--next-url` (emitted verbatim, unlike `--other`) do not resolve to an existing file from the
   player page; catches the one-level-too-deep link bug that shipped broken FR/ZH player links on
   this lab. Verified: warns on `../../index.html`, silent on `../index.html`. Engine `VERSION`
   intentionally not bumped. Plus `lesson-animator/SKILL.md` step 7b link-depth rule and
   `CHANGELOG.md` 5.9.2 entry.
4. **`auto-lab/scripts/gate0-harness/examples/compaction/`** (new) — the proven probe set
   (JS/Python parity dumps, deep-diff, anti-gaming audit) + README with the confirmed parity-trap
   list, reusable for learn_compaction Labs 07–10; harness README updated.

**`06a37d3898456b6c988c2f576d5ce6f0dea80fe9`** ("Step 7 follow-up … dark-theme semantic-color
contrast rule"):

5. **`auto-lab/SKILL.md` standing UI rule 8** — dark-theme semantic colors (`--ok/--err/--warn/
   --signal` + bg variants, panel heads, status badges) need explicit dark overrides; a dark block
   overriding only neutral tokens leaves them at 1.73–3.3:1 (measured on this lab). The Gate 5
   contrast gate must probe **state-driven** badges (pass AND fail), not only static ones.

Engine-level observations reported but deliberately not changed: the 390 px Pause & Predict
internal-scroll fallback is the designed v5.8 behavior (verified tappable); this repo's warm/teal
palette deviates from the canonical blue tokens but is contrast-compliant (documented, not folded
in as a rule change).


### Mobile-First UI/UX Upgrade (2026-12-22) — Step 7 addendum

UI/HTML/CSS/JS only; zero TTS regeneration. Mobile audit (390x844+844x390, Light+Dark, EN/FR/ZH)
found and fixed: shell horizontal overflow from unwrapped inline `<code>` (Lab3: 88px), cramped
≤640px header, <44px lab touch targets, non-full-bleed canvas, late 860px stack breakpoint.
Fixes shipped as `site_src/page.css` append + `site_src/lab-mobile.css` (injected by `build_site.py`)
+ shell iframe ResizeObserver auto-height in `site_src/index.html.tmpl`.
All verification green (test_site, test_lab_site, check_lesson 0/0, test_last_question PASS×3,
mobile audit 0 overflow). Patterns folded into `~/.vibe/skills/` at commit `551d7ef0961e49d98985356048d66bddca4ffa17`
(`lesson-animator/reference/mobile-ui-reference.css`, `auto-lab/scripts/mobile_audit.py`,
auto-lab SKILL.md §7 + Gate 5 landscape pass, lesson-animator CHANGELOG 5.9.3).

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
