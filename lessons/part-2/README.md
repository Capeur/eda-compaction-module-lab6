# Part 2 — The rewrite, cell by cell (slides 7–13)

Scene: `placement` (lesson-animator v5.9.1, decision D4). One storyboard drives EN + FR + ZH.

## Inputs

| Input | Value |
|---|---|
| Transcript EN | `../eda-learning-lab06/courses/learn_compaction/module02-05-compact-1d/transcript.md` slides 7–13 |
| Transcript FR | `i18n/fr/module02-05-compact-1d/transcript.md` slides 7–13 (site repo) |
| Transcript ZH | `i18n/zh/module02-05-compact-1d/transcript.md` slides 7–13 (site repo) |
| Slide range | 7–13 (31 sentences per language) |
| Voices | EN `en-US-AndrewMultilingualNeural` · FR `fr-FR-RemyMultilingualNeural` · ZH `zh-CN-YunxiNeural`, all `--rate=-4%` |
| Lab data | Pinned in the storyboard from `compact_1d_check.py --instance tiny_compact.json --json` (read-only, teacher clone): `starter` A(0,2) B(8,2) C(16,1) W(4,7) and `compact_x` A(0,2) B(5,2) C(10,1) W(0,7); span 20 → 14. The compaction checker's `--json` is **not** accepted by `build_lesson.py --data` yet (engine wish Q7(a)); both static runs, `sizes` and `colors` are pinned in `storyboard.json` from the same file. |
| Output | `docs/lessons/part-2/` (EN), `docs/fr/lessons/part-2/` (FR), `docs/zh/lessons/part-2/` (ZH) |

## Curriculum gates (CURRICULUM_MAP.md)

- **(a) Intro bridge from Lab 05:** delivered by Part 1 (S1). Part 2 opens by answering Part 1's closing card — "It shrinks." (S7 sentence 1) — the sequence glue the curriculum map binds between Lab 06's parts.
- **(b) Zero overlap:** no constraint-graph or longest-path visuals anywhere (Lab 04/05 own those widgets); what is narrated here (file order, one rewrite per object, the coordinate rewrite, the resulting span) is Lab 06's own pass semantics. No widget rebuilt, no prerequisite re-taught.
- **(c) Handoff hook to Lab 07:** not in this part (it closes Part 5, S33). This part's closing card points forward to Part 3.
- **(d) N+1 ban:** no Y-pass, no 2-D run, no jog/stretch/shear/sequential/benchmark anywhere — narration, overlays, all three languages. X-only scope (D5). No heat grid either (the congestion lab's widget), which is also why the engine's default chip tint stays unpinned (see Known limitations).

## Storyboard notes

- **Runs:** `starter` → `compact_x`, one `run` key at `@watch` (S7 sentence 2, "Watch the cells slide") — the plan's Wish-1 fallback. Observed on the contact sheet (the plan asked to look): the `run` track is a **step** track, so the cells jump to the compacted positions at the word "Watch" (no glide, no crossfade); the 1.2 s pause after `@watch` lets the jump land in silence. The ordered per-cell glides remain engine Wish 1; until then the per-cell story is carried by the `highlight` rings and the `tag` texts, as planned.
- **Colors:** match the Stage 4 browser lab (`platform/tools/compact-1d/compact-1d.js`): A `#1565c0`, B `#ef6c00`, C `#2e7d32`, W `#ad1457`.
- **floorBox:** `[36, 168, 344, 143.3]` (24:10 aspect for the 24×10 chip), same as Part 1.
- **Wire W (height 0) is not invisible in practice:** its zero-height rect still strokes as a thin labeled pill line, and the `highlight` ring wraps that line — so "The wire slides too" (S11) is visible on stage. Better than the plan's Wish-4 fear; the wire still has no fill and no extent label.
- **Bench readout** shows wirelength, vacuous with `nets: []` (engine Wish 6) — same known limitation as Part 1. Drag + "Start again" work.

## Mid-part "Pause & Predict" checkpoints (v5.3 `questions`)

Two mid-part checkpoints in addition to the closing card, each with its own `{"type": "question", "q": i}` overlay, auto-pause, 3 options with instant EN/FR/ZH replies, Skip/Continue, and `correct` flags (win/miss sounds):

| # | At | Question | Answer revealed |
|---|---|---|---|
| Q0 | `slide:10:end+0.3` | The wire W is last in file order; its left end starts at **four**, its label says **zero** — where does its left end go? (at zero / it stays at four / at twelve; correct: at zero) | S11 ("Its left end moves from four to zero") |
| Q1 | `slide:11:end+0.3` | A stayed at zero, B slid to five, C slid to ten, all three cells four wide, the wire twelve long slid to zero; the layout was **twenty** wide — what is the width after the pass? (fourteen / twenty / twelve; correct: fourteen = C's right edge 10+4) | S12 ("After the pass it is fourteen") |
| Q2 (closing) | `slide:13:end+0.3` | The A–B gap was **four** — still four, or smaller? (the plan's card; correct: smaller) | Part 3 |

Why these two: under the plan's Wish-1 fallback the final layout is on screen from S7 sentence 2, so a position-prediction card (e.g. "where does B stop?") would be visually spoiled. Q0 asks about the wire — its destination is not readable off the stage and not yet narrated — and Q1 asks for the resulting width — no span counter exists (Wish 2) and S12 has not measured it yet. Both sit before their slide's reveal, per the v5.4 checkpoint rule (never a question whose answer is written right above the card).

All three cards dim the scene (`dim: 0.12`) so the centered card (44 cqw, x 28–72 %) never covers a cell; tags sit at x 75 (right of the card zone) and end at their slide end so no tag coexists with a card window.

## Deviations from the plan (`compaction_LESSON_PLANS.md` Part 2)

1. **Two mid-part cards added** (user instruction; the plan lists only the closing card): Q0 at `slide:10:end+0.3`, Q1 at `slide:11:end+0.3`, each with its question overlay, dim keys around its window, and a 2.5 s pause after `slide:10:end` / `slide:11:end` (Part 1 pattern) so each card window stays ≥ 2 s of audio time.
2. **S10 and S11 headlines end at their slide end** (`slide:10:end`, `slide:11:end`) instead of running to the next slide — the tall FR Q1 card overlapped the still-visible S11 headline (checker warning "text over text" at 79.33 s in the first FR draft); ending the headlines at the slide end clears it (Part 1's closing-card pattern).
3. **S10 tag "16 → 10" and S11 tag "W: 4→0, 16→12" end at their slide end** (`slide:10:end`, `slide:11:end`) so no tag coexists with a centered card window.
4. **Closing dim key at `slide:13:end-0.3`** (plan: `slide:13:end`) — the 0.6 s dim fade completes exactly when the card pins at +0.3 (Part 1 pattern).
5. **ZH voice added** (user instruction overrides D3's "ZH subtitles only"), as in Part 1: `zh-CN-YunxiNeural` at `--rate=-4%`, with CJK anchors (`看`, `0`, `文件`, `先`, `列出`, `8`, `5`, `宽度`, `16`, `10`, `导线`, `4`, `测量`, `14`, `六`) resolving by substring match on the joined normalized words, exactly like the Latin anchors.

## Known limitations (observed on the contact sheets)

- The engine draws a default **8×8 `pl-chip` tint** at the floor's corner when no heat block is present (`CHIPW/CHIPH` default to 8; the real 24×10 chip can only be pinned through a heat block, which would draw the congestion lab's GCell lattice — banned here by the zero-overlap gate). Part 1 ships with the same tint; kept for consistency. Finding for Stage 6 / `WHAT_CHANGED.md`.
- Bench readout is wirelength (vacuous with `nets: []`) — Wish 6.
- No span counter, no gap-measurement overlay, no per-cell glides — Wishes 1–3, as planned; numbers ride in `tag` text copied from the checker `--json`.

## Commands (from the site repo; `P=/home/capeur/eda-venv/bin/python`, `SK=~/.vibe/skills/lesson-animator`, `T=../eda-learning-lab06`)

```bash
export PYTHONDONTWRITEBYTECODE=1; unset LD_LIBRARY_PATH
# Draft timing (silent, no VPN) — all three languages
$P $SK/scripts/draft_timing.py --transcript $T/courses/learn_compaction/module02-05-compact-1d/transcript.md --slides 7-13 --lang en --storyboard lessons/part-2/storyboard.json --repo $T --out-audio build/lessons/part-2/draft-en.m4a --out-timing build/lessons/part-2/timing-en-draft.json
# (same for fr → i18n/fr/.../transcript.md, zh → i18n/zh/.../transcript.md)
# Build + check drafts
$P $SK/scripts/build_lesson.py --storyboard lessons/part-2/storyboard.json --timing build/lessons/part-2/timing-en-draft.json --audio build/lessons/part-2/draft-en.m4a --lang en --out build/lessons/part-2/en-draft --fonts site_src/fonts --storage-key lab06-lesson-speed
$P $SK/scripts/check_lesson.py build/lessons/part-2/en-draft/index.html --sheets build/lessons/part-2/check-draft
# Voices (VPN up) — EN / FR / ZH
$P $SK/scripts/voice_build.py --transcript <transcript> --slides 7-13 --lang <lang> --voice <voice> --rate=-4% --storyboard lessons/part-2/storyboard.json --repo $T --workdir .cache/voice --out-audio build/lessons/part-2/lesson-<lang>.m4a --out-timing build/lessons/part-2/timing-<lang>.json
# ZH subs (against EN timing) for the EN/FR pages' subtitle menus
$P $SK/scripts/subs_build.py --transcript i18n/zh/module02-05-compact-1d/transcript.md --slides 7-13 --lang zh --against build/lessons/part-2/timing-en.json --out build/lessons/part-2/subs-zh.json
# Final builds
$P $SK/scripts/build_lesson.py --storyboard lessons/part-2/storyboard.json --timing build/lessons/part-2/timing-en.json --audio build/lessons/part-2/lesson-en.m4a --lang en --out docs/lessons/part-2 --fonts site_src/fonts --storage-key lab06-lesson-speed --subs fr=build/lessons/part-2/timing-fr.json --subs zh=build/lessons/part-2/subs-zh.json
$P $SK/scripts/build_lesson.py ... --lang fr --out docs/fr/lessons/part-2 --subs en=build/lessons/part-2/timing-en.json --subs zh=build/lessons/part-2/subs-zh.json
$P $SK/scripts/build_lesson.py ... --lang zh --out docs/zh/lessons/part-2 --subs en=build/lessons/part-2/timing-en.json --subs fr=build/lessons/part-2/timing-fr.json
# Check all three
$P $SK/scripts/check_lesson.py docs/lessons/part-2/index.html docs/fr/lessons/part-2/index.html docs/zh/lessons/part-2/index.html --sheets build/lessons/part-2/check-final
```

## Check results

- Draft timing (silent, estimated words), 2026-12-22: **EN 0 errors / 0 warnings · FR 0 / 0 · ZH 0 / 0**. The first FR draft had one warning (S11 headline vs the tall FR Q1 card, "text over text" at 79.33 s) — fixed by deviation 2; contact sheets of all three languages reviewed (run switch lands at "Watch", W hairline + ring visible, tags/arrows/cards clean).
- Voices (edge-tts over the VPN, flaky `NoAudioReceived` — retried with the cache; no VPN switch needed), 2026-12-22: **EN 115.1 s · FR 132.2 s · ZH 129.7 s, all 31 sentences, all `"words": "exact"`** (`en-US-AndrewMultilingualNeural` / `fr-FR-RemyMultilingualNeural` / `zh-CN-YunxiNeural`, `--rate=-4%`).
- Final voiced pages, 2026-12-22: **EN 0 errors / 0 warnings · FR 0 / 0 · ZH 0 / 0** (`check_lesson.py` on `docs/lessons/part-2`, `docs/fr/lessons/part-2`, `docs/zh/lessons/part-2`; checkpoints at EN 62.8/81.9/113.0 s, FR 70.3/92.0/129.6 s, ZH 69.5/90.5/127.1 s). Final contact sheets reviewed; the S8 `tags` overlay verified by direct render probe (the sheet samples its window before the first item pops).
- Players rebuilt for EN/FR/ZH (2 parts each), site rebuilt (`build_site.py --repo ../eda-learning-lab06`, sentence check clean 145/145/145), served on 8090: **`tools/test_site.py` 272 checks, 0 failed** (en 82 · fr 82 · zh 82 · static 26, including the ZH part-2 gates) and **`tools/test_lab_site.py` 221 PASS, 0 FAIL**. Server stopped. Not committed, not pushed.
