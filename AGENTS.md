# AGENTS.md — how to work in this repo (Lab 06, Stage 5b and Stage 6)

You are the coding agent for `eda-compaction-module-lab6`: a trilingual (EN/FR/ZH) lessons-only
GitHub Pages site for Lab 06 (1-D compaction, X pass) of the eda-learning course. Stage 5 (site shell,
translations, tests) is done; the remaining work is **Stage 5b** (five animated lessons, one conversation
per part) and **Stage 6** (hand-off). A remote orchestrator (Mistral Vibe chat) reviews every step:
report outputs verbatim, never skip a check.

## Where everything is (all inside this repo)

| What | Path |
|---|---|
| Lesson plans, one section per part | `../tools/lab06-notes/compaction_LESSON_PLANS.md` (authoritative for storyboards; D10 prefix — the unprefixed files there belong to the learn_congestion Lab 06) |
| Stage record, commands, expected numbers | teacher clone `../eda-learning-lab06/courses/learn_compaction/module02-05-compact-1d/UPGRADE_NOTES.md` |
| Lesson engine skill (scripts + format reference + examples) | `~/.vibe/skills/lesson-animator/` (v5.9.1) |
| Storyboard format (read before writing any storyboard) | `~/.vibe/skills/lesson-animator/reference/storyboard.md` (placement scene) |
| Transcripts | EN: teacher clone `../eda-learning-lab06/courses/learn_compaction/module02-05-compact-1d/transcript.md`; FR: `i18n/fr/module02-05-compact-1d/transcript.md`; ZH (subtitles only): `i18n/zh/module02-05-compact-1d/transcript.md` |
| Checker replay file (lesson `--data`) | teacher clone `.../examples/compact_1d_check.py --json` (Stage 2 checker; Q7(a) engine wish) |
| Build / tests | `build_site.py`, `tools/test_site.py`, `tools/test_lab_site.py`, `tools/check_sentences.py`, `tools/strings_shape.mjs` |

Environment: use `/home/capeur/eda-venv/bin/python` (call it `P`), `export PYTHONDONTWRITEBYTECODE=1`.

## Hard rules

1. **Never modify the teacher's clone** (`../eda-learning-lab06`), except `platform/tools/compact-1d/`
   when a stage explicitly says so. Read from it only.
2. **Never edit or re-run the checker's goldens**; every number in a storyboard comes from the lesson plan
   (which got them from the checker) or from the checker's `--json`.
3. **One storyboard per part, all languages in it** (each anchor has `en`, `fr`, `zh`; `word#1` = second
   occurrence). Anchors are searched only inside their slide.
4. **Follow `compaction_LESSON_PLANS.md` exactly** for timeline, show windows, headlines, claims, pauses,
   chapters and the card. Deviations go in the part's README under "Deviations from the plan".
5. **X-only scope (D5)**: no Compact-Y, no 2-D, no jog/stretch, no shear, no sequential, no benchmark
   anywhere — narration, storyboards, lab UI, all three languages. Lab 07 appears only as the one-sentence
   handoff hook.
6. **Draft timing first** (`draft_timing.py`, silent, no VPN): 0 errors, 0 warnings before anything else.
   Voices (`voice_build.py`) need edge-tts over the VPN; if a network step stalls for a minute, stop, ask
   for a VPN switch, rerun (finished sentences are cached).
7. **Run the checker before showing anything** (`check_lesson.py`, 0 errors, 0 warnings) and look at the
   contact sheets of every language.
8. Commit `lessons/*/storyboard.json` + `README.md` + `docs/<lang>/lessons`; `build/` and `.cache/` stay
   ignored. Small commits, one per step. **The user pushes** (lab-upgrade rule 3) unless the orchestrator
   explicitly asks for Gate 6 auto-publish.

## Per-part workflow (Stage 5b)

For each part N (1..5; slide ranges: part 1 = 1-6, part 2 = 7-13, part 3 = 14-20, part 4 = 21-27,
part 5 = 28-34):

1. Read `../tools/lab06-notes/compaction_LESSON_PLANS.md` → "Part N" section + the storyboard reference.
2. Write `lessons/part-N/storyboard.json` and `lessons/part-N/README.md`. Scene: `placement` (D4).
   1–2 mid-part non-trivial pre-reveal "Pause & Predict" checkpoints per part (`"questions": [...]`,
   each with `"correct"` on options), plus the closing question card; the part opens by answering the
   previous part's pause-and-guess; the first move is keyed ≥ 0.6 s into the audio.
3. Draft timing, all languages, from the site repo:
   `$P ~/.vibe/skills/lesson-animator/scripts/draft_timing.py --transcript <EN or FR transcript> --slides A-B \
   --lang en|fr --storyboard lessons/part-N/storyboard.json --repo ../eda-learning-lab06 --out build/lessons/part-N/timing-en-draft.json`
   Fix everything the checker reports, rerun until 0 errors, 0 warnings.
4. Voices (VPN up, user launches): `voice_build.py` EN `en-US-AndrewMultilingualNeural` + FR
   `fr-FR-RemyMultilingualNeural`, both `--rate=-4%` (D2); verify `"words": "exact"`; ZH subs via
   `subs_build.py --against` the EN timing (D3 — no ZH voice in this lab).
5. Build: `build_lesson.py` EN into `docs/lessons/part-N` with `--subs fr=… --subs zh=…`, FR into
   `docs/fr/lessons/part-N` with `--subs en=… --subs zh=…`, `--storage-key lab06-lesson-speed
   --fonts site_src/fonts --data <checker --json>`; then `check_lesson.py` on every built page.
6. After each part: `build_player.py` for all three languages (see SKILL.md step 7b; `--storage-key
   lab06-lessons`, `--back ../index.html#lessons`, `--next-url ../tools/compact-1d/index.html`,
   `--titles` = the `part_titles` of `i18n/strings.py`; `--other` links per language), rebuild the site
   (`$P build_site.py --repo ../eda-learning-lab06`), restart `serve.py docs 8090`, run
   `tools/test_site.py` (the player gates — Part 1 auto-load, theme sync into the iframe — activate as
   soon as the first player exists) and `tools/test_lab_site.py`.

## After the last part (Stage 6)

1. Rebuild the site, rerun both tests until 0 failed.
2. Write `WHAT_CHANGED.md` (root): concepts, files, challenges, tests, part lengths, the animated lessons
   (voices, lengths), and **Findings for the teacher** (from UPGRADE_NOTES.md §4/§14: the shared-file bugs,
   the P9/P10 shared-quirk decisions, the old slides/audio/video no longer matching the transcript).
3. Copy the module's `UPGRADE_NOTES.md` to `../tools/lab06-notes/compaction_UPGRADE_NOTES.md` (D10 prefix),
   then delete it from the module.
4. Publish per the project workflow (Gate 6) only when the orchestrator asks: commit `main`, create the
   GitHub repo under `Capeur/`, push, Pages on `main` / `/docs`.

## Known open items (do not silently change)

- The ZH transcript and ZH page strings are machine translation; a native reader must check them before
  publishing (D3).
- The lesson `--data` acceptance of the compaction checker `--json` is engine wish Q7(a): until it lands,
  parts build with the documented fallbacks (run switch + highlight + tag text) from the lesson plans.
- The lab page's dark theme styles the chrome; the canvas keeps its diagram colours (by design).
