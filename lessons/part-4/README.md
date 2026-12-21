# Part 4 — When the pass changes nothing (slides 21–27)

Scene: `placement` (lesson-animator v5.9.1, decision D4). One storyboard drives EN + FR + ZH.

## Inputs

| Input | Value |
|---|---|
| Transcript EN | `../eda-learning-lab06/courses/learn_compaction/module02-05-compact-1d/transcript.md` slides 21–27 |
| Transcript FR | `i18n/fr/module02-05-compact-1d/transcript.md` slides 21–27 (site repo) |
| Transcript ZH | `i18n/zh/module02-05-compact-1d/transcript.md` slides 21–27 (site repo) |
| Slide range | 21–27 (32 sentences per language) |
| Voices | EN `en-US-AndrewMultilingualNeural` · FR `fr-FR-RemyMultilingualNeural` · ZH `zh-CN-YunxiNeural`, all `--rate=-4%` |
| Lab data | Pinned in the storyboard from `compact_1d_check.py --instance <file> --json` (read-only, teacher clone; copies in `build/lessons/part-4/`): `already_compact` A(0,2) B(5,2) C(10,1) W(0,7) span 14 → 14, improved **false** (positions identical to tiny's `compact_x` — the instance IS the canonical after-layout); `touching` (only cells A, B, 4×4 each) starter A(0,0) B(4,0) span 8 (touching, illegal) → after A(0,0) B(5,0) span 9, improved false; `min_gap3` (min_gap 3) after A(0,2) B(7,2) C(14,1) W(0,7) span 18, gaps on exactly 3, improved true (20 → 18); rounding probe 2.5 → 2, 4.5 → 4 (half to even, R8). The compaction checker's `--json` is **not** accepted by `build_lesson.py --data` yet (engine wish Q7(a)); the static runs, `sizes` and `colors` are pinned in `storyboard.json` from the same files. |
| Output | `docs/lessons/part-4/` (EN), `docs/fr/lessons/part-4/` (FR), `docs/zh/lessons/part-4/` (ZH) |

## Curriculum gates (CURRICULUM_MAP.md)

- **(a) Intro bridge from Lab 05:** delivered by Part 1 (S1). Part 4 opens by answering Part 3's closing card — "No." (S21 sentence 1) — the sequence glue the curriculum map binds between Lab 06's parts.
- **(b) Zero overlap:** no constraint-graph, longest-path-labeler or legality-checker widget is rebuilt; Lab 03's spacing semantics are not re-taught (Part 3 already carried the one-sentence reference). What is narrated here (improved false on an already compact layout, the pass growing a touching layout, half-to-even rounding, determinism, min_gap changing the answer) is Lab 06's own pass semantics, every number from the checker `--json`. The rounding rule (R8, `int(round(pos))` half-even) is the coordinate rewrite's own parity rule, owned by this lab's pass.
- **(c) Handoff hook to Lab 07:** not in this part (it closes Part 5, S33). This part's closing card points forward to Part 5 ("Part 5 checks every y value").
- **(d) N+1 ban:** no Y-pass, no 2-D run, no jog/stretch/shear/sequential/benchmark anywhere — narration, overlays, all three languages. X-only scope (D5). No heat grid either (the congestion lab's widget). The closing card asks about *height* only as a question whose answer Part 5 gives — no Y-pass visual, no Lab 07 widget or concept named.

## Storyboard notes

- **Runs:** `already_compact` (initial) → `touching` (@another, S22 s2) → `touching_after` (@apart, S22 s3) → `compact_x` (@labels, S23 s1) → `min_gap3` (@third, S26 s2) → `compact_x` (@every, S27 s1). All static (`moves: 0` — v5.5 auto-hides every SA widget), `initial: { run: "already_compact", move: 0, side: 0 }`. The `run` track is a **step** track: switches are instant jumps (Part 2 finding); the small jumps (B 4→5 at @apart, B/C at @third and @every) land on the narrated verb.
- **Colors:** match the Stage 4 browser lab (`platform/tools/compact-1d/compact-1d.js`): A `#1565c0`, B `#ef6c00`, C `#2e7d32`, W `#ad1457`. **floorBox:** `[36, 168, 344, 143.3]` (24:10 aspect), same as Parts 1–3.
- **Anchor resolution (audited with a script replicating the engine's `findWords` on the draft timing words, all 48 resolutions verified):** the plan-literal anchors all land on the intended words, with three occurrence disambiguations worth noting: FR `trois#2` (not `#1`) for "gaps land on 3" because normalized `troisième` contains `trois` (hits: 0=troisième, 1=à trois, 2=sur trois); ZH `变宽#1` for "Growing" (hit 0 is S22 sentence 1's 变宽); ZH `3#1` and EN `three#1` for the second "three" of S26. CJK anchors resolve by substring match on the joined normalized words exactly like Latin ones.
- **Wire W** (height 0) draws as a thin labeled hairline with its highlight ring, as in Parts 1–3.

## Mid-part "Pause & Predict" checkpoints (v5.3 `questions`)

Two mid-part checkpoints in addition to the closing card, each with its own `{"type": "question", "q": i}` overlay, auto-pause, 3 options with instant EN/FR/ZH replies, Skip/Continue, and `correct` flags (win/miss sounds):

| # | At | Question | Answer revealed |
|---|---|---|---|
| Q0 | `slide:23:end+0.3` | A longest path can end between two squares — say at **two point five**. The rewrite must round it to a whole square. Which square does 2.5 become? (up to three / down to two / it stays between squares; correct: down to two) | S24 ("The rounding rule is half to even. Two point five rounds to two.") |
| Q1 | `slide:25:end+0.3` | A third instance sets the minimum gap to **three** — every gap must land on three now. The cells are the same, four wide each. What width does the pass reach? (fourteen / eighteen / twenty; correct: eighteen = 4+3+4+3+4) | S26 ("The width drops only to eighteen, not fourteen.") |
| Q2 (closing) | `slide:27:end+0.3` | Every cell slid to the left. Did any cell's **height** change? (the plan's card; correct: no, none changed) | Part 5 |

Why these two: S23 says rounding *must* happen but not *how* — Q0 predicts the direction before S24 reveals half-to-even (a genuine prediction; the misconception options are half-up and no-rounding). Q1 asks the learner to compute the min_gap3 width from Part 3's gap knowledge before S26 measures it — no span counter exists (Wish 2) and the S26 headline ("A bigger minimum gap") does not give the number away. Both sit before their slide's reveal (v5.4 checkpoint rule); no stage headline visible during a card window contains the answer (headlines and tags before a card end at their slide end).

All three cards dim the scene (`dim: 0.12`) so the centered card (44 cqw, x 28–72 %) never covers a cell; tags sit at x 75 (right of the card zone) and end at their slide end, headlines before a card end at their slide end, so no text coexists with a card window.

## Deviations from the plan (`compaction_LESSON_PLANS.md` Part 4)

1. **Two mid-part cards added** (user instruction; the plan lists only the closing card): Q0 at `slide:23:end+0.3`, Q1 at `slide:25:end+0.3`, each with its question overlay, dim keys around its window, and a **2.5 s pause after `slide:23:end` / `slide:25:end`** so each card window stays ≥ 2 s of audio time (Parts 1–3 pattern).
2. **The plan's run key at `No` (S21) is dropped; the initial run is `already_compact`.** The already_compact instance's positions are byte-identical to tiny's `compact_x` (it IS the canonical after-layout), so the planned switch at "No" would be a visual no-op keyed ~0.25 s into the audio — against the repo rule that the first move is keyed ≥ 0.6 s in. The picture correctly does not change during S21 (nothing moves — that is the lesson); the stamp "improved: false" and the tag "14 → 14" carry the meaning. First key is now `@another` (S22 s2).
3. **A second touching run `touching_after` added, switched at `@apart` (S22 s3).** The plan lists one `touching` run; a single static run cannot show both "two cells that touch" (S22 s2, keyed at @another) and "the rules push them apart" (S22 s3) — with one run the picture would contradict the narration for ~3–6 s either way. Two runs make every sentence match its picture: touching A(0,0) B(4,0) at @another, B jumping to (5,0) exactly on the word "apart", tag "8 → 9" at @nine then matching the grown picture (span 9 on screen).
4. **The touching runs park C and W off-stage at (0, 24).** The touching instance has only cells A and B, but the engine draws every base cell in every run (the frame loop and `boxes()` read `P.pos[id]` for all of `BASE.cells`; a run missing a cell would crash), and `placement.sizes` is global. Parking at y = 24 puts them at stage y ≈ −33 (above the clipped stage; `boxes()` also excludes off-stage nodes), so the touching picture shows exactly the instance's two cells. Consequence: the touching A/B draw at the global sizes 4×3 instead of the instance's 4×4 (the narration states no height for them; the span 8 → 9 is x-only) — engine has no per-run sizes; finding for Stage 6.
5. **Dim keys around every card at `slide:N:end-0.3`** (plan lists only `slide:27:end`) — the 0.6 s dim fade completes exactly when the card pins at +0.3 (Parts 1–3 pattern).
6. **Headlines/tags before a card end at their slide end** (S23 headline → `slide:23:end`; S25 headline + "deterministic" tag → `slide:25:end`; S27 headline → `slide:27:end`) so no text coexists with a centered card window (Parts 1–3 pattern).
7. **Tag positions measured, not guessed:** the S21 stamp renders as a large rotated box (measured bbox x 40.8–95.2 %, y 33.1–82.4 % in all three languages), so the "14 → 14" tag moved from y 30 to **y 22** (first draft warning "text over text" at 9.39 s EN / 10.43 s FR / 5.50 s ZH). The FR S26 tags wrap to two lines each inside the 25 % cap right of x 75, so the "min gap 3 → width 18" tag moved from y 30 to **y 22** (first draft warning at 103.00 s FR: tag1 bottom 45.2 % vs tag2 top 42 %).
8. **Compare rows split value/note:** the plan's row shape puts both numbers in `value` ("2.5 → 2, 4.5 → 4"), but the compare grid's value column is only ~11 cqw wide (mono 3 cqw) — the text would wrap to three lines. The rows carry `value` "2.5→2" + `note` "4.5→4" (good) and "2.5→3" + "4.5→5" (bad) — same four numbers, FR decimal commas ("2,5→2"), placed at x 19, y 64 (below the floor, clear of the axis labels at ~60 %) so no dim is needed and the cells stay visible during the rounding explanation.
9. **ZH voice added** (user instruction overrides D3's "ZH subtitles only"), as in Parts 1–3: `zh-CN-YunxiNeural` at `--rate=-4%`, with CJK anchors resolving by substring match exactly like Latin ones.

## Known limitations (observed on the contact sheets)

- The engine draws a default **8×8 `pl-chip` tint** at the floor's corner when no heat block is present (the real 24×10 chip can only be pinned through a heat block, which would draw the congestion lab's GCell lattice — banned by the zero-overlap gate). Same as Parts 1–3; finding for Stage 6.
- Bench readout is wirelength (vacuous with `nets: []`) — Wish 6. Drag + "Start again" work; during the touching runs the parked C/W cannot be grabbed (off-stage).
- No span counter, no per-cell glides, no live improved badge — Wishes 1–2 and 7, as planned; the numbers ride in `tag`/`stamp`/`compare` text copied from the checker `--json`.
- The touching A/B draw 4×3 (global sizes) instead of the instance's 4×4 — see deviation 4.

## Commands (from the site repo; `P=/home/capeur/eda-venv/bin/python`, `SK=~/.vibe/skills/lesson-animator`, `T=../eda-learning-lab06`)

```bash
export PYTHONDONTWRITEBYTECODE=1; unset LD_LIBRARY_PATH
# Draft timing (silent, no VPN) — all three languages
$P $SK/scripts/draft_timing.py --transcript $T/courses/learn_compaction/module02-05-compact-1d/transcript.md --slides 21-27 --lang en --storyboard lessons/part-4/storyboard.json --repo $T --out-audio build/lessons/part-4/draft-en.m4a --out-timing build/lessons/part-4/timing-en-draft.json
# (same for fr → i18n/fr/.../transcript.md, zh → i18n/zh/.../transcript.md)
# Build + check drafts
$P $SK/scripts/build_lesson.py --storyboard lessons/part-4/storyboard.json --timing build/lessons/part-4/timing-en-draft.json --audio build/lessons/part-4/draft-en.m4a --lang en --out build/lessons/part-4/en-draft --fonts site_src/fonts --storage-key lab06-lesson-speed
$P $SK/scripts/check_lesson.py build/lessons/part-4/en-draft/index.html build/lessons/part-4/fr-draft/index.html build/lessons/part-4/zh-draft/index.html --sheets build/lessons/part-4/check-draft
# Voices (edge-tts; flaky NoAudioReceived — rerun the same command, finished sentences are cached)
$P $SK/scripts/voice_build.py --transcript <transcript> --slides 21-27 --lang <lang> --voice <voice> --rate=-4% --storyboard lessons/part-4/storyboard.json --repo $T --workdir .cache/voice --out-audio build/lessons/part-4/lesson-<lang>.m4a --out-timing build/lessons/part-4/timing-<lang>.json
# ZH subs (against EN timing) for the EN/FR pages' subtitle menus
$P $SK/scripts/subs_build.py --transcript i18n/zh/module02-05-compact-1d/transcript.md --slides 21-27 --lang zh --against build/lessons/part-4/timing-en.json --out build/lessons/part-4/subs-zh.json
# Final builds
$P $SK/scripts/build_lesson.py --storyboard lessons/part-4/storyboard.json --timing build/lessons/part-4/timing-en.json --audio build/lessons/part-4/lesson-en.m4a --lang en --out docs/lessons/part-4 --fonts site_src/fonts --storage-key lab06-lesson-speed --subs fr=build/lessons/part-4/timing-fr.json --subs zh=build/lessons/part-4/subs-zh.json
$P $SK/scripts/build_lesson.py ... --lang fr --out docs/fr/lessons/part-4 --subs en=build/lessons/part-4/timing-en.json --subs zh=build/lessons/part-4/subs-zh.json
$P $SK/scripts/build_lesson.py ... --lang zh --out docs/zh/lessons/part-4 --subs en=build/lessons/part-4/timing-en.json --subs fr=build/lessons/part-4/timing-fr.json
# Check all three
$P $SK/scripts/check_lesson.py docs/lessons/part-4/index.html docs/fr/lessons/part-4/index.html docs/zh/lessons/part-4/index.html --sheets build/lessons/part-4/check-final
# Players (titles files = the part_titles of i18n/strings.py, copied to build/lessons/part-4/titles-<lang>.json)
$P $SK/scripts/build_player.py --lessons docs/lessons --lang en --heading "1-D compaction (X pass)" --eyebrow "Lab 06 · animated lessons" --other fr=fr/lessons/index.html --other zh=zh/lessons/index.html --back ../index.html#lessons --next-url ../tools/compact-1d/index.html --next-label "Open the browser lab" --storage-key lab06-lessons --titles build/lessons/part-4/titles-en.json
# (fr: --lessons docs/fr/lessons --other en=../lessons/index.html --other zh=../zh/lessons/index.html …; zh: --lessons docs/zh/lessons --other en=../lessons/index.html --other fr=../fr/lessons/index.html …)
# Site + tests
$P build_site.py --repo $T
$P $SK/scripts/serve.py docs 8090 &   # then: $P tools/test_site.py; stop the server
```

## Check results

- Draft timing (silent, estimated words): EN 105.9 s · FR 124.6 s · ZH 56.4 s, 32 sentences each; anchor audit (script replicating the engine's `findWords` on the draft timing words): all 48 anchor resolutions land on the intended word/sentence in all three languages. `check_lesson.py` on the three drafts: **0 errors / 0 warnings** after deviation 7 (the first draft had 4 text-over-text warnings — stamp vs tag in all three languages, FR S26 tag vs tag — both fixed by the measured y 22 placements). Contact sheets of all three languages reviewed; run switches verified position-by-position in the browser (touching A(0,0) B(4,0) → B(5,0); min_gap3 B(7,2) C(14,1); C/W parked off-stage during the touching runs).
- Voices (edge-tts; flaky `NoAudioReceived` — retried the same command through the cache, no VPN switch needed; `unset LD_LIBRARY_PATH` before each run): **EN 120.2 s · FR 137.8 s · ZH 137.5 s, all 32 sentences, all `"words": "exact"`** (`en-US-AndrewMultilingualNeural` / `fr-FR-RemyMultilingualNeural` / `zh-CN-YunxiNeural`, `--rate=-4%`). Anchor audit re-run on the voiced timings: all 48 resolutions still land on the intended word (ZH CJK anchors resolve by substring on the joined normalized words exactly like Latin ones — e.g. `五入` resolves to the start of edge-tts's character-split `五` token of 五入到偶数).
- Final voiced pages, `check_lesson.py` on `docs/lessons/part-4`, `docs/fr/lessons/part-4`, `docs/zh/lessons/part-4`: **EN 0 errors / 0 warnings · FR 0 / 0 · ZH 0 / 0** (checkpoints at EN 55.1/86.0/118.1 s, FR 62.2/98.5/135.2 s, ZH 62.9/98.6/134.9 s). Final contact sheets of all three languages reviewed (stamp clear of the tag, touching run shows only A/B with C/W parked off-stage, compare table below the floor, min_gap3 gaps visibly wider, CJK anchors on the right words).
- Players rebuilt for EN/FR/ZH (4 parts each, v5.8.1-correct `--other` inputs — emitted hrefs byte-identical to the Part 3 pattern), site rebuilt (`build_site.py --repo ../eda-learning-lab06`, sentence check clean 145/145/145), served on 8090: **`tools/test_site.py` 308 checks, 0 failed** (en 94 · fr 94 · zh 94 · static 26, including the ZH part-4 gates: player lists 4 of 5 parts, language link carries `#part-4`, part-4 page `__lesson.errors` empty, subtitles menu offers the other languages, audio 200) and **`tools/test_lab_site.py` 221 PASS, 0 FAIL**. Server stopped. Not committed, not pushed.
