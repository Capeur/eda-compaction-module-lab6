# Part 5 — Y untouched, and next (slides 28–34)

Scene: `placement` (lesson-animator v5.9.1, decision D4). One storyboard drives EN + FR + ZH.

## Inputs

| Input | Value |
|---|---|
| Transcript EN | `../eda-learning-lab06/courses/learn_compaction/module02-05-compact-1d/transcript.md` slides 28–34 |
| Transcript FR | `i18n/fr/module02-05-compact-1d/transcript.md` slides 28–34 (site repo) |
| Transcript ZH | `i18n/zh/module02-05-compact-1d/transcript.md` slides 28–34 (site repo) |
| Slide range | 28–34 (29 sentences per language) |
| Voices | EN `en-US-AndrewMultilingualNeural` · FR `fr-FR-RemyMultilingualNeural` · ZH `zh-CN-YunxiNeural`, all `--rate=-4%` |
| Lab data | Pinned in the storyboard from `compact_1d_check.py --instance tiny_compact.json --json` (read-only, teacher clone): `compact_x` A(0,2) B(5,2) C(10,1) W(0,7) — every y identical to the starter (`y_untouched: true`), span width 14 / height 6, improved true; the bounding box spans y 1 (C's bottom) to y 7 (the wire) = 6. The compaction checker's `--json` is **not** accepted by `build_lesson.py --data` yet (engine wish Q7(a)); the static run, `sizes` and `colors` are pinned in `storyboard.json` from the same file. |
| Output | `docs/lessons/part-5/` (EN), `docs/fr/lessons/part-5/` (FR), `docs/zh/lessons/part-5/` (ZH) |

## Curriculum gates (CURRICULUM_MAP.md)

- **(a) Intro bridge from Lab 05:** delivered by Part 1 (S1). Part 5 opens by answering Part 4's closing card — "No height changes." (S28 sentence 1) — the sequence glue the curriculum map binds between Lab 06's parts, and closes the lab.
- **(b) Zero overlap:** no constraint-graph, longest-path-labeler or legality-checker widget is rebuilt; Lab 02's bounding-box rule is referenced in one sentence only (the Q1 hint — "Lab two's rule"), applied to Lab 06's own pass result, not re-taught. Everything narrated here (every y value kept, width 14 / height 6, the recap, the second-pass floor) is Lab 06's own pass semantics, every number from the checker `--json`.
- **(c) Handoff hook to Lab 07:** delivered in this part, plan-literal — the S33 headline sub "the next lab runs x then y and reports width and height" (keyed at `@nextLab`, with a 1.5 s pause to let it land) plus the closing card's correct reply ("What is left is the y axis — the next lab."). These two sentences are the only forward references in the part.
- **(d) N+1 ban:** no Y-pass visual, no 2-D run, no jog/stretch/shear/sequential/benchmark anywhere — narration, overlays, all three languages. X-only scope (D5). No heat grid either (the congestion lab's widget). The S33 sub names the next lab's run in one sentence (the mandated hook) and draws nothing.

## Storyboard notes

- **Run:** `compact_x` only (static, `moves: 0` — v5.5 auto-hides every SA widget), `initial: { run: "compact_x", move: 0, side: 0 }`. No run switch in this part; the whole part shows the after picture, whose y values are what the narration verifies. First timeline key is the dim at `slide:28:end-0.3` (well past the ≥ 0.6 s rule).
- **Colors:** match the Stage 4 browser lab (`platform/tools/compact-1d/compact-1d.js`): A `#1565c0`, B `#ef6c00`, C `#2e7d32`, W `#ad1457`. **floorBox:** `[36, 168, 344, 143.3]` (24:10 aspect), same as Parts 1–4.
- **Anchor resolution (audited with `build/lessons/part-5/audit_anchors.py`, a script replicating the engine's `findWords` on the timing words — run on BOTH the draft and the voiced timings, all 42 resolutions land on the intended sentence in all three languages):** occurrence disambiguations worth noting: EN/FR/ZH `two#1`/`deux#1`/`2#1` for B's height (second occurrence in S29); EN `one` on S29 resolves to C's "height one" (S29 s3) — the later "Not **one** y value" (s5) is only the second hit; FR `un` on S29/S31 resolves to the standalone word (no earlier `u+n` substring in those slides — audited token by token). CJK anchors resolve by substring match on the joined normalized words exactly like Latin ones; edge-tts splits ZH into character tokens and the joined match still lands on the right sentence.
- **Wire W** (height 0) draws as a thin labeled hairline with its highlight ring, as in Parts 1–4; the S29 highlight rings all four objects (`@two` → `@moved`).

## Mid-part "Pause & Predict" checkpoints (v5.3 `questions`)

Two mid-part checkpoints in addition to the closing card, each with its own `{"type": "question", "q": i}` overlay, auto-pause, 3 options with instant EN/FR/ZH replies, Skip/Continue, and `correct` flags (win/miss sounds):

| # | At | Question | Answer revealed |
|---|---|---|---|
| Q0 | `slide:28:end+0.3` | A pure x pass never rewrites a y coordinate. Cell B started at height **two**, and its x slid from eight to five. After the pass, where does B start in y? (still at two / at five — y follows x / at zero — all reset; correct: still at two) | S29 s2 ("B still starts at height two") |
| Q1 | `slide:29:end+0.3` | Every y value stayed put: A and B start at **two**, C — the tallest cell, five squares high — starts at **one**, and the wire floats at **seven**. How tall is the layout's bounding box now? (six / five — the tallest cell / seven — up to the wire; correct: six = y 1 → y 7) | S30 s3 ("Its height is still six") |
| Q2 (closing) | `slide:34:end+0.3` | The width is **fourteen**, and every gap sits at **one**. Would a second x pass shrink the width below fourteen? (the plan's card, answers itself; correct: no, fourteen is the floor) | the card's own reply |

Why these two: S28 states the no-y-rewrite rule but no values — Q0 makes the learner apply it to a cell whose x visibly slid (misconception options: axis confusion, full reset) before S29 enumerates the values. S29 enumerates every y value but never states the bbox height — Q1 makes the learner compute the span (7 − 1 = 6) from the ingredients before S30 says "still six" (misconception options: tallest cell = 5, wire's y = 7). Both sit before their slide's reveal (v5.4 checkpoint rule); no stage headline visible during a card window contains the answer (headlines, stamp and tags before a card all end at their slide end).

All three cards dim the scene (`dim: 0.12`, keys at `slide:N:end-0.3` so the 0.6 s fade completes exactly when the card pins at +0.3) so the centered card (CSS-centered, x/y ignored for question overlays) never covers a cell — the placement scene's `boxes()` returns no cell nodes while the floor is dimmed. Tags sit at x 75 (right of the floor's 39.6 % right edge) and end at their slide end; the S28 stamp sits at x 42, y 40, width 52 (the Parts 3–4 measured position, clear of the floor and the headline).

## Deviations from the plan (`compaction_LESSON_PLANS.md` Part 5)

1. **Two mid-part cards added** (user instruction; the plan lists only the closing card): Q0 at `slide:28:end+0.3`, Q1 at `slide:29:end+0.3`, each with its question overlay, dim keys around its window, and a **2.5 s pause after `slide:28:end` / `slide:29:end`** so each card window stays ≥ 2 s of audio time (Parts 1–4 pattern).
2. **Dim keys around every card at `slide:N:end-0.3`** (plan lists only `slide:34:end`) — the 0.6 s dim fade completes exactly when the card pins at +0.3 (Parts 1–4 pattern).
3. **Headlines/stamp/tags before a card end at their slide end** (S28 headline + "y untouched" stamp → `slide:28:end`; S29 headline + all four y tags → `slide:29:end`; S34 headline → `slide:34:end`) so no text coexists with a centered card window (Parts 1–4 pattern).
4. **ZH anchor for S31's "one" is the phrase `落在1`, not the bare digit `1`.** The engine searches the normalized anchor as a substring of the joined normalized words of the whole slide; on ZH slide 31 the bare `1` would first match inside `14` of sentence 2 (宽度从 20 降到了 14) before the standalone `1` of sentence 3 (间隙都恰好落在 1 上). The phrase `落在1` occurs only in sentence 3 — verified on both the draft and the voiced (character-split edge-tts) timings. EN `one` / FR `un` on slide 31 were audited token by token and resolve to sentence 3 as planned.
5. **The plan's single S29 `tags` overlay (4 items) is realized as four separate `tag` overlays** at x 75, y 20/32/44/56, one per anchor (`@two`, `@twoB`, `@oneC`, `@seven`), each ending at `slide:29:end` — same content and rhythm, individually positioned; measured collision-free in all three languages (0 warnings on the first draft check).
6. **ZH voice added** (user instruction overrides D3's "ZH subtitles only"), as in Parts 1–4: `zh-CN-YunxiNeural` at `--rate=-4%`, with CJK anchors resolving by substring match exactly like Latin ones.

## Known limitations (observed on the contact sheets)

- The engine draws a default **8×8 `pl-chip` tint** at the floor's corner when no heat block is present (the real 24×10 chip can only be pinned through a heat block, which would draw the congestion lab's GCell lattice — banned by the zero-overlap gate). Same as Parts 1–4; finding for Stage 6.
- Bench readout is wirelength (vacuous with `nets: []`) — Wish 6. Drag + "Start again" work; the plan's try-it (drag cells into a tighter pile than the compacted layout) works.
- No span counter, no live improved badge, no Y-untouched indicator widget — Wishes 2/5/7, as planned; the numbers ride in `tag`/`stamp`/`vocab` text copied from the checker `--json`.

## Commands (from the site repo; `P=/home/capeur/eda-venv/bin/python`, `SK=~/.vibe/skills/lesson-animator`, `T=../eda-learning-lab06`)

```bash
export PYTHONDONTWRITEBYTECODE=1; unset LD_LIBRARY_PATH
# Draft timing (silent, no VPN) — all three languages
$P $SK/scripts/draft_timing.py --transcript $T/courses/learn_compaction/module02-05-compact-1d/transcript.md --slides 28-34 --lang en --storyboard lessons/part-5/storyboard.json --repo $T --out-audio build/lessons/part-5/draft-en.m4a --out-timing build/lessons/part-5/timing-en-draft.json
# (same for fr → i18n/fr/.../transcript.md, zh → i18n/zh/.../transcript.md)
# Build + check drafts
$P $SK/scripts/build_lesson.py --storyboard lessons/part-5/storyboard.json --timing build/lessons/part-5/timing-en-draft.json --audio build/lessons/part-5/draft-en.m4a --lang en --out build/lessons/part-5/en-draft --fonts site_src/fonts --storage-key lab06-lesson-speed
$P $SK/scripts/check_lesson.py build/lessons/part-5/en-draft/index.html build/lessons/part-5/fr-draft/index.html build/lessons/part-5/zh-draft/index.html --sheets build/lessons/part-5/check-draft
# Voices (edge-tts; flaky NoAudioReceived — rerun the same command, finished sentences are cached)
$P $SK/scripts/voice_build.py --transcript <transcript> --slides 28-34 --lang <lang> --voice <voice> --rate=-4% --storyboard lessons/part-5/storyboard.json --repo $T --workdir .cache/voice --out-audio build/lessons/part-5/lesson-<lang>.m4a --out-timing build/lessons/part-5/timing-<lang>.json
# ZH subs (against EN timing) for the EN/FR pages' subtitle menus
$P $SK/scripts/subs_build.py --transcript i18n/zh/module02-05-compact-1d/transcript.md --slides 28-34 --lang zh --against build/lessons/part-5/timing-en.json --out build/lessons/part-5/subs-zh.json
# Final builds
$P $SK/scripts/build_lesson.py --storyboard lessons/part-5/storyboard.json --timing build/lessons/part-5/timing-en.json --audio build/lessons/part-5/lesson-en.m4a --lang en --out docs/lessons/part-5 --fonts site_src/fonts --storage-key lab06-lesson-speed --subs fr=build/lessons/part-5/timing-fr.json --subs zh=build/lessons/part-5/subs-zh.json
$P $SK/scripts/build_lesson.py ... --lang fr --out docs/fr/lessons/part-5 --subs en=build/lessons/part-5/timing-en.json --subs zh=build/lessons/part-5/subs-zh.json
$P $SK/scripts/build_lesson.py ... --lang zh --out docs/zh/lessons/part-5 --subs en=build/lessons/part-5/timing-en.json --subs fr=build/lessons/part-5/timing-fr.json
# Check all three
$P $SK/scripts/check_lesson.py docs/lessons/part-5/index.html docs/fr/lessons/part-5/index.html docs/zh/lessons/part-5/index.html --sheets build/lessons/part-5/check-final
# Players (titles files = the part_titles of i18n/strings.py, copied to build/lessons/part-5/titles-<lang>.json)
$P $SK/scripts/build_player.py --lessons docs/lessons --lang en --heading "1-D compaction (X pass)" --eyebrow "Lab 06 · animated lessons" --other fr=fr/lessons/index.html --other zh=zh/lessons/index.html --back ../index.html#lessons --back-label "Back to the lab page" --next-url ../tools/compact-1d/index.html --next-label "Open the browser lab" --storage-key lab06-lessons --titles build/lessons/part-5/titles-en.json
# (fr: --lessons docs/fr/lessons --heading "Compactage 1-D (passe X)" --eyebrow "Lab 06 · leçons animées" --other en=../lessons/index.html --other zh=../zh/lessons/index.html --back-label "Retour à la page du lab" --next-label "Ouvrir le lab dans le navigateur" …; zh: --lessons docs/zh/lessons --heading "一维压实（X 轴过程）" --eyebrow "实验六 · 动画课" --other en=../lessons/index.html --other fr=../fr/lessons/index.html --back-label "返回实验页面" --next-label "打开浏览器实验" …)
# Site + tests
$P build_site.py --repo $T
$P $SK/scripts/serve.py docs 8090 &   # then: $P tools/test_site.py; $P tools/test_lab_site.py; stop the server
```

## Check results

- Draft timing (silent, estimated words): EN 109.7 s · FR 129.5 s · ZH 56.8 s, 29 sentences each; anchor audit (`build/lessons/part-5/audit_anchors.py`, replicating the engine's `findWords`): all 42 anchor resolutions (14 anchors × 3 languages) land on the intended sentence. `check_lesson.py` on the three drafts: **0 errors / 0 warnings** on the first build. Contact sheets of all three languages reviewed.
- Voices (edge-tts; flaky `NoAudioReceived` — retried the same command through the cache, no VPN switch needed; `unset LD_LIBRARY_PATH` before each run): **EN 126.5 s · FR 138.7 s · ZH 138.2 s, all 29 sentences, all `"words": "exact"`** (`en-US-AndrewMultilingualNeural` / `fr-FR-RemyMultilingualNeural` / `zh-CN-YunxiNeural`, `--rate=-4%`). Anchor audit re-run on the voiced timings: all 42 resolutions still land on the intended sentence (ZH edge-tts character-split tokens resolve by joined substring exactly like Latin ones — e.g. `落在1` lands on sentence 15, not inside sentence 14's `14`).
- Final voiced pages, `check_lesson.py` on `docs/lessons/part-5`, `docs/fr/lessons/part-5`, `docs/zh/lessons/part-5`: **EN 0 errors / 0 warnings · FR 0 / 0 · ZH 0 / 0** (checkpoints at EN 10.8/27.4/124.4 s, FR 10.3/30.1/136.1 s, ZH 10.6/30.3/135.6 s). Final contact sheets of all three languages reviewed (stamp clear of the floor, four y tags stacked clear on the right, vocab glossary top-right, cards centered over the dimmed floor, CJK anchors on the right words).
- Players rebuilt for EN/FR/ZH (5 parts each, 9.7 / 10.9 / 10.8 min; v5.8.1-correct `--other` inputs — EN emits `../fr/lessons/index.html` + `../zh/lessons/index.html`, FR/ZH emit `../../lessons/index.html` etc., all strict relative, subpath-safe). Site rebuilt (`build_site.py --repo ../eda-learning-lab06`, sentence check clean 145/145/145), served on 8090: **`tools/test_site.py` 326 checks, 0 failed** (en 100 · fr 100 · zh 100 · static 26, including the part-5 gates in all three languages: player lists 5 of 5 parts, language link carries `#part-5`, part-5 page `__lesson.errors` empty, subtitles menu offers the other languages, audio 200) and **`tools/test_lab_site.py` 221 PASS, 0 FAIL**. Server stopped. Not committed, not pushed.
