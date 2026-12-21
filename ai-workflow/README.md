# How this lab was built with AI

Lab 06 (1-D compaction, X pass — `learn_compaction` course) was upgraded stage by stage with Mistral Vibe,
using the `lab-upgrade` skill, and the lessons were made with the `lesson-animator` skill (v5.9.1, placement
scene). Every change was reviewed and run by the student; nothing was pushed to the teacher's repository.

- The stage-by-stage record (decisions D1–D23, golden cross-checks, closure maps, commands) was copied out
  of the teacher clone at Stage 6 to `../../tools/lab06-notes/UPGRADE_NOTES.md` — a directory **shared with
  the learn_congestion Lab 06**, see `README-shared-dir.md` there (this lab's other files carry the
  `compaction_` prefix).
- `../WHAT_CHANGED.md`: what was built, test results, part lengths, and the findings for the teacher and
  for the lesson engine.
- `../lessons/part-N/README.md`: one build record per lesson part (inputs, deviations from the lesson
  plans, known limitations, exact commands).
- What the site is: **lessons only** (no slide video): five animated lessons with EN / FR / ZH voices and
  subtitles (one player per language, all parts), the 9-challenge browser lab, Track A (the checker and the
  example files), an 8-item quiz, the full transcript — trilingual EN / FR / ZH with a language switcher
  and a Light/Dark theme toggle. See `../README.md`.

Stage 6 (hand-off, 2026-12-22) completed this page. What was built: a **lessons-only trilingual** site —
five animated lessons (EN `en-US-AndrewMultilingualNeural`, FR `fr-FR-RemyMultilingualNeural`, ZH
`zh-CN-YunxiNeural`, all at `-4%`, word-exact timings; the ZH voice was added by user instruction during
Stage 5b, overriding the earlier subtitles-only decision D3), the 9-challenge X-only browser lab with
anti-gaming gates (0/9 pass on load/Start/Reset/reveal), Track A, an 8-item quiz, the full 34-slide
transcript (145 sentences per language) — plus this record.

Timeline (all 2026-12-22):

- Stages 1–5: audit (Gate 0) → golden checker (103 PASS, JS twin bit-for-bit) → beginner transcript in
  5 parts (1,129 words, lint clean) + lesson plans + facts check (81 PASS) → X-only browser lab rebuild
  (model 276 PASS, Playwright 89 PASS) → trilingual site shell (`test_site.py` 167 checks,
  `test_lab_site.py` 221 PASS at the time).
- Stage 5b, one session per part (storyboards 02:24–04:28 +0800, built pages 02:34–04:40): Part 1's
  session hit its turn limit near the end — the gate was re-verified manually and the FR/ZH player
  back-links fixed; Parts 2–5 followed the Part 1 pattern (two mid-part Pause & Predict cards per part,
  added by user instruction). Per-part deviations and engine findings are in `../lessons/part-N/README.md`.
- Stage 6: site rebuilt, both suites green (`tools/test_site.py` **326 checks, 0 failed**;
  `tools/test_lab_site.py` **221 PASS, 0 FAIL**), `check_lesson.py` **0 errors / 0 warnings** on all 15
  part pages, `check_sentences.py` clean (34 slides, EN/FR/ZH 145 sentences each, per-slide identical),
  clone `git status` clean outside the two allowed folders — then this hand-off, `../WHAT_CHANGED.md`,
  and the notes copy-out.

The problems met (JS↔Python parity DELTAs closed by rebuilding the model against the Python twin,
upstream anti-gaming auto-passes, the turn-limit runner stop, player link depth on the Pages subpath,
ZH anchor substring collisions, overlay collision fixes measured in the browser) and their fixes are in
`../WHAT_CHANGED.md` and the notes. Result: all tests green (numbers above). The repo is **not yet
committed or pushed** and GitHub Pages is **not enabled** — publishing is the student's step.
