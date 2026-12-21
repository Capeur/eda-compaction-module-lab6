# Part 1 — Labels are not cells (slides 1–6)

Scene: `placement` (lesson-animator v5.9.1, decision D4). One storyboard drives EN + FR + ZH.

## Inputs

| Input | Value |
|---|---|
| Transcript EN | `../eda-learning-lab06/courses/learn_compaction/module02-05-compact-1d/transcript.md` slides 1–6 |
| Transcript FR | `i18n/fr/module02-05-compact-1d/transcript.md` slides 1–6 |
| Transcript ZH | `i18n/zh/module02-05-compact-1d/transcript.md` slides 1–6 |
| Slide range | 1–6 (27 sentences) |
| Voices | EN `en-US-AndrewMultilingualNeural` · FR `fr-FR-RemyMultilingualNeural` · ZH `zh-CN-YunxiNeural`, all `--rate=-4%` |
| Lab data | Pinned in the storyboard from `compact_1d_check.py --instance tiny_compact.json --json` (read-only, teacher clone). The compaction checker's `--json` is **not** accepted by `build_lesson.py --data` yet (engine wish Q7(a)); the static `starter` run, `sizes` and `colors` are pinned in `storyboard.json` from the same file. |
| Output | `docs/lessons/part-1/` (EN), `docs/fr/lessons/part-1/` (FR), `docs/zh/lessons/part-1/` (ZH) |

## Curriculum gates (CURRICULUM_MAP.md)

- **(a) Intro bridge from Lab 05:** S1 opens with "Lab five placed every constraint node at its longest-path distance from the source. But those were labels on graph nodes, not cells."
- **(b) Zero overlap:** Lab 04's graph construction and Lab 05's longest-path labels are referenced in words only (S1, S3) — never drawn, never re-taught. No graph viewer, no labeler widget.
- **(c) Handoff hook to Lab 07:** not in this part (it closes Part 5, S33). This part's closing card points forward to Part 2.
- **(d) N+1 ban:** no Y-pass, no 2-D run, no jog/stretch/shear/sequential/benchmark anywhere — narration, overlays, all three languages. X-only scope (D5).

## Storyboard notes

- **Run:** `starter` only (static, `moves: 0` — v5.5 auto-hides every SA widget). No run switch in this part.
- **Colors:** match the Stage 4 browser lab (`platform/tools/compact-1d/compact-1d.js`): A `#1565c0`, B `#ef6c00`, C `#2e7d32`, W `#ad1457` (wire).
- **floorBox:** `[36, 168, 344, 143.3]` (24:10 aspect for the 24×10 chip, per the lesson plan).
- **Wire W is invisible** (height 0 draws as a zero-height rect — engine Wish 4). The narration mentions W in S2; the highlight window rings only A, B, C. Known limitation, documented in `compaction_LESSON_PLANS.md`.
- **Bench readout** shows wirelength, which is vacuous with `nets: []` (engine Wish 6). Drag + "Start again" work; the readout number is meaningless. Known limitation.

## Mid-part "Pause & Predict" checkpoints (v5.3 `questions`)

Two mid-part checkpoints in addition to the closing question card, each with its own `{"type": "question", "q": i}` overlay, auto-pause, 3 options with instant EN/FR/ZH replies, Skip/Continue:

| # | At | Question | Answer revealed |
|---|---|---|---|
| Q0 | `slide:2:end+0.3` | Cell A starts at zero against the left wall — when the pass slides cells left, which cell cannot move at all? (A / B / C; correct: A) | Part 2, S7 ("A does not move at all") |
| Q1 | `slide:4:end+0.3` | Build the graph / find the longest path / rewrite the coordinates — which step makes the cells actually move? (correct: rewrite) | S5 ("Rewrite means the geometry really changes") |
| Q2 (closing) | `slide:6:end+0.3` | B's label says five — does the width stay twenty or shrink? (stays / shrinks / grows; correct: shrinks) | Part 2, S7 ("It shrinks") |

All three cards dim the scene (`dim: 0.12`) so the centered card never covers a cell (dimmed floor is excluded from the checker's collision test).

## Deviations from the plan (`compaction_LESSON_PLANS.md` Part 1)

1. **Pause after S2 is 2.5 s (plan: 1.0 s after `twenty`)** and a **2.5 s pause after S4 was added** — both create the inter-slide gap the mid-part question cards need to stay on screen ≥ 2.0 s (checker rule) without overlapping the next slide's overlays. The plan's intent (let the number sink in) is preserved.
2. **The "20 wide" tag anchors to `@whole`** (start of the S2 last sentence) instead of `@twenty` — in the faster ZH draft timing, `@twenty`→`slide:2:end` was only 1.08 s (< 2.0 s checker minimum). The tag sits at `x:75` (right of the centered question-card zone) and runs to `slide:3`.
3. **S1 headline carries `size: 3.6` + `width: 42`** — the FR headline "Les étiquettes ne sont pas des cellules" wraps to two lines and its container overlapped the term card at the default width (design-rules.md: "give French headlines room").
4. **FR term sub shortened** to "réécrire les vraies coordonnées, un axe" (dropped "à la fois") to keep the term card inside the stage.
5. **No camera push at `books` (S5)** — the plan lists it as optional; skipped to keep overlay collision clearance simple. The part already changes picture every 5–10 s (headlines, highlight rings, tag, three question cards).
6. **ZH voice added** (user instruction overrides D3's "ZH subtitles only"): `zh-CN-YunxiNeural` at `--rate=-4%`, with CJK anchors (`压实`, `三个`, `整个`, `20`, `构建`, `找出`, `重写`, `书#1`, `标签`) resolving by substring match on the joined normalized words, exactly like Latin anchors.

## Commands (from the site repo; `P=/home/capeur/eda-venv/bin/python`, `SK=~/.vibe/skills/lesson-animator`, `T=../eda-learning-lab06`)

```bash
export PYTHONDONTWRITEBYTECODE=1; unset LD_LIBRARY_PATH
# Draft timing (silent, no VPN) — all three languages
$P $SK/scripts/draft_timing.py --transcript $T/courses/learn_compaction/module02-05-compact-1d/transcript.md --slides 1-6 --lang en --storyboard lessons/part-1/storyboard.json --repo $T --out-audio build/lessons/part-1/draft-en.m4a --out-timing build/lessons/part-1/timing-en-draft.json
# (same for fr → i18n/fr/.../transcript.md, zh → i18n/zh/.../transcript.md)
# Build + check drafts
$P $SK/scripts/build_lesson.py --storyboard lessons/part-1/storyboard.json --timing build/lessons/part-1/timing-en-draft.json --audio build/lessons/part-1/draft-en.m4a --lang en --out build/lessons/part-1/en-draft --fonts site_src/fonts --storage-key lab06-lesson-speed
$P $SK/scripts/check_lesson.py build/lessons/part-1/en-draft/index.html --sheets build/lessons/part-1/check-en
# Voices (VPN up) — EN / FR / ZH
$P $SK/scripts/voice_build.py --transcript <transcript> --slides 1-6 --lang <lang> --voice <voice> --rate=-4% --storyboard lessons/part-1/storyboard.json --repo $T --workdir .cache/voice --out-audio build/lessons/part-1/lesson-<lang>.m4a --out-timing build/lessons/part-1/timing-<lang>.json
# ZH subs (against EN timing) for the EN/FR pages' subtitle menus
$P $SK/scripts/subs_build.py --transcript i18n/zh/module02-05-compact-1d/transcript.md --slides 1-6 --lang zh --against build/lessons/part-1/timing-en.json --out build/lessons/part-1/subs-zh.json
# Final builds
$P $SK/scripts/build_lesson.py --storyboard lessons/part-1/storyboard.json --timing build/lessons/part-1/timing-en.json --audio build/lessons/part-1/lesson-en.m4a --lang en --out docs/lessons/part-1 --fonts site_src/fonts --storage-key lab06-lesson-speed --subs fr=build/lessons/part-1/timing-fr.json --subs zh=build/lessons/part-1/subs-zh.json
$P $SK/scripts/build_lesson.py ... --lang fr --out docs/fr/lessons/part-1 --subs en=build/lessons/part-1/timing-en.json --subs zh=build/lessons/part-1/subs-zh.json
$P $SK/scripts/build_lesson.py ... --lang zh --out docs/zh/lessons/part-1 --subs en=build/lessons/part-1/timing-en.json --subs fr=build/lessons/part-1/timing-fr.json
# Check all three
$P $SK/scripts/check_lesson.py docs/lessons/part-1/index.html docs/fr/lessons/part-1/index.html docs/zh/lessons/part-1/index.html --sheets build/lessons/part-1/check-final
```

## Check results

- Draft timing (silent, estimated words): **EN 0 errors / 0 warnings · FR 0 / 0 · ZH 0 / 0** (2026-12-22).
- Final (voiced): see below — filled after voice_build.
