# Part 3 — Gaps land on the minimum (slides 14–20)

Scene: `placement` (lesson-animator v5.9.1, decision D4). One storyboard drives EN + FR + ZH.

## Inputs

| Input | Value |
|---|---|
| Transcript EN | `../eda-learning-lab06/courses/learn_compaction/module02-05-compact-1d/transcript.md` slides 14–20 |
| Transcript FR | `i18n/fr/module02-05-compact-1d/transcript.md` slides 14–20 (site repo) |
| Transcript ZH | `i18n/zh/module02-05-compact-1d/transcript.md` slides 14–20 (site repo) |
| Slide range | 14–20 (26 sentences per language) |
| Voices | EN `en-US-AndrewMultilingualNeural` · FR `fr-FR-RemyMultilingualNeural` · ZH `zh-CN-YunxiNeural`, all `--rate=-4%` |
| Lab data | Pinned in the storyboard from `compact_1d_check.py --instance tiny_compact.json --json` (read-only, teacher clone; copy in `build/lessons/part-3/compact-1d-check.json`, byte-identical to Part 2's): `compact_x` A(0,2) B(5,2) C(10,1) W(0,7); A ends 4 / B starts 5 (gap 1), B ends 9 / C starts 10 (gap 1) = exactly min_gap 1; span 20 → 14, improved true. The compaction checker's `--json` is **not** accepted by `build_lesson.py --data` yet (engine wish Q7(a)); the static run, `sizes` and `colors` are pinned in `storyboard.json` from the same file. |
| Output | `docs/lessons/part-3/` (EN), `docs/fr/lessons/part-3/` (FR), `docs/zh/lessons/part-3/` (ZH) |

## Curriculum gates (CURRICULUM_MAP.md)

- **(a) Intro bridge from Lab 05:** delivered by Part 1 (S1). Part 3 opens by answering Part 2's closing card — "Smaller. Much smaller." (S14 sentences 1–2) — the sequence glue the curriculum map binds between Lab 06's parts.
- **(b) Zero overlap:** Lab 03's spacing check is referenced in one sentence only (S18 narration + the Q1 hint; equality at min_gap is Lab 03's rule, applied here to Lab 06's own pass results — not re-taught). No constraint-graph, longest-path-labeler or legality-checker widget is rebuilt; the legality verdict rides in a text `stamp`. The gap numbers (4 → 1, A ends 4 / B starts 5, B ends 9 / C starts 10) are Lab 06's own pass semantics.
- **(c) Handoff hook to Lab 07:** not in this part (it closes Part 5, S33). This part's closing card points forward to Part 4.
- **(d) N+1 ban:** no Y-pass, no 2-D run, no jog/stretch/shear/sequential/benchmark anywhere — narration, overlays, all three languages. X-only scope (D5). No heat grid either (the congestion lab's widget).

## Storyboard notes

- **Run:** `compact_x` only (static, `moves: 0` — v5.5 auto-hides every SA widget), `initial: { run: "compact_x", move: 0, side: 0 }`. No run switch in this part; the whole part shows the after picture, which is what the gap narration measures.
- **Colors:** match the Stage 4 browser lab (`platform/tools/compact-1d/compact-1d.js`): A `#1565c0`, B `#ef6c00`, C `#2e7d32`, W `#ad1457`. **floorBox:** `[36, 168, 344, 143.3]` (24:10 aspect), same as Parts 1–2.
- **Anchor resolution (plan-literal):** the plan's `minimum` (S14) and `true` (S19) resolve to the **first** occurrence in their slide per the plan's own convention (`word` = first word starting with it): S14 sentence 3 ("Each gap lands exactly on the minimum gap") and S19 sentence 2 ("It is true only when…"). The "min gap = 1" tag therefore appears while the claim is narrated and stays through the value sentence ("…is one square"); the "improved: true" stamp appears during the condition sentence and stays through the verdict ("…so the flag is true"). Contact sheets of all three languages reviewed — the reading is coherent; no `#1` disambiguation was needed.
- **CJK anchors** (`最小间隙`, `间隙`, `缩小了`, `1`, `结束`, `4`, `三个`, `9`, `仍然合法`, `为真`, `严格`) resolve by substring match on the joined normalized words exactly like the Latin anchors; digit anchors were audited against every digit token of their slide (e.g. ZH slide 17: first `1` is sentence 2's `1`, before sentence 3's `10`) and verified on the voiced contact sheets.
- **Wire W** (height 0) draws as a thin labeled hairline with its highlight ring, as in Parts 1–2; this part rings only A/B and B/C.

## Mid-part "Pause & Predict" checkpoints (v5.3 `questions`)

Two mid-part checkpoints in addition to the closing card, each with its own `{"type": "question", "q": i}` overlay, auto-pause, 3 options with instant EN/FR/ZH replies, Skip/Continue, and `correct` flags (win/miss sounds):

| # | At | Question | Answer revealed |
|---|---|---|---|
| Q0 | `slide:14:end+0.3` | The gaps stopped at exactly **one** square — not zero, not two. Why doesn't a cell slide further left? (a rule stops it at the minimum gap / the left wall stops every cell / cells stop when they touch; correct: the rule) | S15 ("Each cell slides left until a rule stops it. Here, the stopping rule is the minimum gap.") |
| Q1 | `slide:17:end+0.3` | Both cell gaps now sit exactly at the minimum — **one** square. Is the layout still legal? (yes, equality at the minimum is allowed / no, strictly more required / no, compaction always breaks rules; correct: yes) | S18 ("Lab three's spacing check allows a gap exactly at the minimum… still legal") |
| Q2 (closing) | `slide:20:end+0.3` | On our layout improved is **true**; if the layout were already compact, would improved still be true? (the plan's card; correct: no, false) | Part 4 |

Why these two: a gap-value prediction anywhere after S14 would be spoiled (S14 already narrates "each gap lands exactly on the minimum… one square"), so Q0 asks for the *mechanism* S15 explains (genuine prediction, misconception options: wall / touching), and Q1 checks the classic strict-inequality misconception about equality at min_gap before S18 resolves it. Both sit before their slide's reveal (v5.4 checkpoint rule); no stage headline visible during a card window contains the answer.

All three cards dim the scene (`dim: 0.12`) so the centered card (44 cqw, x 28–72 %) never covers a cell; tags sit at x 75 and end at their slide end, headlines before a card end at their slide end, so no text coexists with a card window.

## Deviations from the plan (`compaction_LESSON_PLANS.md` Part 3)

1. **Two mid-part cards added** (user instruction; the plan lists only the closing card): Q0 at `slide:14:end+0.3`, Q1 at `slide:17:end+0.3`, each with its question overlay, dim keys around its window, and a **2.5 s pause after `slide:14:end` / `slide:17:end`** so each card window stays ≥ 2 s of audio time (Part 1/2 pattern).
2. **Dim keys around every card at `slide:N:end-0.3`** (plan lists only `slide:20:end`) — the 0.6 s dim fade completes exactly when the card pins at +0.3 (Parts 1–2 pattern).
3. **Headlines/tags before a card end at their slide end** (S14 headline + "min gap = 1" tag → `slide:14:end`; S17 headline + both tags → `slide:17:end`; S20 headline → `slide:20:end`) so no text coexists with a centered card window (Part 2 deviation pattern).
4. **Stamp placement measured, not guessed:** the plan's `stamp` texts render at 6 cqw uppercase bold with a −9° rotation, and `check_lesson.py` measures the *rotated* bounding box — EN "legal before and after" on one line measures **98.6 % of the stage width**, which fits nowhere (first draft: 6 warnings "runs off the stage" at x 75; second: EN stamp off-stage and covering cell C at x 3/y 66). Both stamps now carry **`width: 52`** (wraps to 2–3 lines) at **x 42, y 40** — clear of the cells (x ≤ 24.6 %), the headline block and the floor's right edge (38.9 %) in every language and every wrap scenario, verified by direct browser measurement of the rendered stamp boxes (`getBoundingClientRect` per text) before rebuilding. The FR S19 stamp text drops the space before the colon ("improved: vrai") so "IMPROVED:" stays one word inside the 52 cqw box.
5. **Player `--other` links corrected (finding for Stage 6):** all three players were rebuilt with the v5.8.1-correct inputs (EN: `fr=fr/lessons/index.html`, `zh=zh/lessons/index.html`; FR: `en=../lessons/index.html`, `zh=../zh/lessons/index.html`; ZH: `en=../lessons/index.html`, `fr=../fr/lessons/index.html`). The Parts 1–2 players had been built with one-level-too-deep inputs (emitting `../../fr/…` from `docs/lessons/`), which resolve only when `docs/` is the web root and would **404 on GitHub Pages** (project subpath `/<repo>/`); the corrected inputs emit `../fr/…` / `../../lessons/…`, which resolve both locally and on Pages. `tools/test_site.py` passes either way (it checks existence, relativity and the `#part-N` carry, not resolution) — flagging for `WHAT_CHANGED.md`.

## Known limitations (observed on the contact sheets)

- The engine draws a default **8×8 `pl-chip` tint** at the floor's corner when no heat block is present (the real 24×10 chip can only be pinned through a heat block, which would draw the congestion lab's GCell lattice — banned by the zero-overlap gate). Same as Parts 1–2; finding for Stage 6.
- Bench readout is wirelength (vacuous with `nets: []`) — Wish 6. Drag + "Start again" work; the plan's try-it (drag A right so the A–B gap grows past one, then back) works.
- No span counter, no gap-measurement overlay with verdict badge, no per-cell glides — Wishes 1–3, as planned; the gap numbers ride in `tag`/`stamp` text copied from the checker `--json`.

## Commands (from the site repo; `P=/home/capeur/eda-venv/bin/python`, `SK=~/.vibe/skills/lesson-animator`, `T=../eda-learning-lab06`)

```bash
export PYTHONDONTWRITEBYTECODE=1; unset LD_LIBRARY_PATH
# Draft timing (silent, no VPN) — all three languages
$P $SK/scripts/draft_timing.py --transcript $T/courses/learn_compaction/module02-05-compact-1d/transcript.md --slides 14-20 --lang en --storyboard lessons/part-3/storyboard.json --repo $T --out-audio build/lessons/part-3/draft-en.m4a --out-timing build/lessons/part-3/timing-en-draft.json
# (same for fr → i18n/fr/.../transcript.md, zh → i18n/zh/.../transcript.md)
# Build + check drafts
$P $SK/scripts/build_lesson.py --storyboard lessons/part-3/storyboard.json --timing build/lessons/part-3/timing-en-draft.json --audio build/lessons/part-3/draft-en.m4a --lang en --out build/lessons/part-3/en-draft --fonts site_src/fonts --storage-key lab06-lesson-speed
$P $SK/scripts/check_lesson.py build/lessons/part-3/en-draft/index.html build/lessons/part-3/fr-draft/index.html build/lessons/part-3/zh-draft/index.html --sheets build/lessons/part-3/check-draft
# Voices (edge-tts; flaky NoAudioReceived — rerun the same command, finished sentences are cached)
$P $SK/scripts/voice_build.py --transcript <transcript> --slides 14-20 --lang <lang> --voice <voice> --rate=-4% --storyboard lessons/part-3/storyboard.json --repo $T --workdir .cache/voice --out-audio build/lessons/part-3/lesson-<lang>.m4a --out-timing build/lessons/part-3/timing-<lang>.json
# ZH subs (against EN timing) for the EN/FR pages' subtitle menus
$P $SK/scripts/subs_build.py --transcript i18n/zh/module02-05-compact-1d/transcript.md --slides 14-20 --lang zh --against build/lessons/part-3/timing-en.json --out build/lessons/part-3/subs-zh.json
# Final builds
$P $SK/scripts/build_lesson.py --storyboard lessons/part-3/storyboard.json --timing build/lessons/part-3/timing-en.json --audio build/lessons/part-3/lesson-en.m4a --lang en --out docs/lessons/part-3 --fonts site_src/fonts --storage-key lab06-lesson-speed --subs fr=build/lessons/part-3/timing-fr.json --subs zh=build/lessons/part-3/subs-zh.json
$P $SK/scripts/build_lesson.py ... --lang fr --out docs/fr/lessons/part-3 --subs en=build/lessons/part-3/timing-en.json --subs zh=build/lessons/part-3/subs-zh.json
$P $SK/scripts/build_lesson.py ... --lang zh --out docs/zh/lessons/part-3 --subs en=build/lessons/part-3/timing-en.json --subs fr=build/lessons/part-3/timing-fr.json
# Check all three
$P $SK/scripts/check_lesson.py docs/lessons/part-3/index.html docs/fr/lessons/part-3/index.html docs/zh/lessons/part-3/index.html --sheets build/lessons/part-3/check-final
# Players (titles files = the part_titles of i18n/strings.py, copied to build/lessons/part-3/titles-<lang>.json)
$P $SK/scripts/build_player.py --lessons docs/lessons --lang en --heading "1-D compaction (X pass)" --eyebrow "Lab 06 · animated lessons" --other fr=fr/lessons/index.html --other zh=zh/lessons/index.html --back ../index.html#lessons --next-url ../tools/compact-1d/index.html --next-label "Open the browser lab" --storage-key lab06-lessons --titles build/lessons/part-3/titles-en.json
# (fr: --lessons docs/fr/lessons --other en=../lessons/index.html --other zh=../zh/lessons/index.html …; zh: --lessons docs/zh/lessons --other en=../lessons/index.html --other fr=../fr/lessons/index.html …)
# Site + tests
$P build_site.py --repo $T
$P $SK/scripts/serve.py docs 8090 &   # then: $P tools/test_site.py; $P tools/test_lab_site.py
```

## Check results

- Draft timing (silent, estimated words), 2026-12-22: EN 91.9 s · FR 109.4 s · ZH 50.6 s, 26 sentences each; `check_lesson.py` on the three drafts: **0 errors / 0 warnings** (after deviation 4; the first draft had 6 stamp warnings, the second 2 — both fixed by the measured placement). Contact sheets of all three languages reviewed.
- Voices (edge-tts; flaky `NoAudioReceived` — reran the same command through the cache, no VPN switch needed), 2026-12-22: **EN 106.7 s · FR 120.4 s · ZH 121.0 s, all 26 sentences, all `"words": "exact"`** (`en-US-AndrewMultilingualNeural` / `fr-FR-RemyMultilingualNeural` / `zh-CN-YunxiNeural`, `--rate=-4%`).
- Final voiced pages, 2026-12-22: **EN 0 errors / 0 warnings · FR 0 / 0 · ZH 0 / 0** (`check_lesson.py` on `docs/lessons/part-3`, `docs/fr/lessons/part-3`, `docs/zh/lessons/part-3`; checkpoints at EN 15.2/56.6/104.6 s, FR 16.4/63.4/117.8 s, ZH 15.9/63.5/118.3 s). Final contact sheets of all three languages reviewed (stamps on stage, CJK anchors on the right words, sub under the S19 headline visible in ZH).
- Players rebuilt for EN/FR/ZH (3 parts each, deviation 5 link fix), site rebuilt (`build_site.py --repo ../eda-learning-lab06`, sentence check clean 145/145/145), served on 8090: **`tools/test_site.py` 290 checks, 0 failed** (en 88 · fr 88 · zh 88 · static 26, including the ZH part-3 gates: player lists 3 of 5 parts, language link carries `#part-3`, part-3 page `__lesson.errors` empty, subtitles menu offers the other languages, audio 200) and **`tools/test_lab_site.py` 221 PASS, 0 FAIL**. Server stopped. Not committed, not pushed.
