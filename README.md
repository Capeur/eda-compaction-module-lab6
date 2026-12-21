# Lab 06 — 1-D compaction (X pass) · Layout compaction for EDA

A standalone, **trilingual (English / French / Chinese)** GitHub Pages site for **Lab 06 (1-D compaction, X pass)** of the
[Layout compaction for EDA course](https://github.com/yongfu-li/eda-learning) — a review build of the upgraded lab, not yet
merged into the course repository.

- English: `https://capeur.github.io/eda-compaction-module-lab6/`
- Français : `https://capeur.github.io/eda-compaction-module-lab6/fr/`
- 中文：`https://capeur.github.io/eda-compaction-module-lab6/zh/`

**Lessons only.** There is no slide video, no video parts, no subtitles file and no slide deck on this site. The media are
**five short animated lessons** (drawn live in the browser, told by a voice, one player with all parts — built in Stage 5b),
with subtitles in English, French and Chinese. Each language page also has the **interactive browser lab** (9 challenges that
check what you built), the Track A material, a quiz and the full transcript. Every shell (page and lab) carries an
**EN | FR | 中文** switcher (it rewrites the URL language segment to the same page/lab, keeps the #hash and preserves the
theme) and a **Light/Dark theme toggle** persisted in `localStorage["site-theme"]`, synced live into the same-origin lesson
player, lesson pages and lab via the `storage` event.

Built from the Lab 07 site (`eda-placement-module-lab7`) with a fresh history, extended to a full trilingual bar.

## Layout

| Path | What |
|------|------|
| `build_site.py` | builds `docs/` (English), `docs/fr/` (French) and `docs/zh/` (Chinese); runs `tools/check_sentences.py` first; shows the lesson player (wide wrap, padded title block, rounded card) only when `docs/<lang>/lessons/index.html` exists; keeps `docs/lessons`, `docs/fr/lessons`, `docs/zh/lessons` across a rebuild; patches the lab strings module's `DEFAULT_LANG` per language copy |
| `site_src/` | page template, CSS (light/dark tokens, wide wrap, switcher, theme toggle), quiz script, self-hosted fonts |
| `i18n/strings.py` | all page text, English / French / Chinese (part titles, example files list, theme toggle labels) |
| `i18n/fr/module02-05-compact-1d/transcript.md` | French narration: **exactly the sentences of the English transcript, slide by slide** (numbers in words) |
| `i18n/zh/module02-05-compact-1d/transcript.md` | Chinese narration **for subtitles only**, to be checked by a native reader; same sentences again |
| `i18n/fr/EXAMPLES.md`, `i18n/fr/quiz.json`, `i18n/zh/EXAMPLES.md`, `i18n/zh/quiz.json` | French and Chinese Track A guides and quizzes |
| `i18n/fr/lab_strings.py`, `i18n/zh/lab_strings.py` | French / Chinese text of the lab page and of the shared challenge chrome (exact replacements; the build fails if they changed) |
| `lessons/part-N/` | the lesson sources (storyboards), one folder per part, filled in Stage 5b |
| `tools/check_sentences.py` | EN, FR and ZH have the same number of sentences in every slide (lesson-animator's `lessonlib.slide_sentences`) |
| `tools/strings_shape.mjs` | the lab strings module (`compact-1d-strings.js`) has the same shape in en / fr / zh (keys + placeholders) |
| `tools/test_site.py`, `tools/test_lab_site.py` | Playwright tests of the built site (EN/FR/ZH shells, switcher, theme toggle, lesson player gates) and of the lab's 9 challenges and widgets (EN/FR) |
| `docs/` | the built site served by GitHub Pages (main branch, `/docs`) |

English content comes from your `eda-learning` clone (Lab 06 upgrade applied); the clone is only read, except
`platform/tools/compact-1d/compact-1d-strings.js`, which carries the en + fr + zh blocks of the lab UI. The lab is copied
file by file (`platform/tools/compact-1d/`, **without** its `tests/` folder) plus the shared `platform/assets/` files it
imports. `examples/wrong/` (four deliberately wrong ports) stays in the course repository: the page offers the checker, the
instances and the JS twin, not the wrong programs.

## Build, test, publish

```bash
/home/capeur/eda-venv/bin/python build_site.py --repo ../eda-learning-lab06
/home/capeur/eda-venv/bin/python ~/.vibe/skills/lesson-animator/scripts/serve.py docs 8090 &   # stop it by pid afterwards
/home/capeur/eda-venv/bin/python tools/test_site.py && /home/capeur/eda-venv/bin/python tools/test_lab_site.py
```

Publish (Stage 6, after Gate 5 is green): empty GitHub repo, `git remote add origin git@github.com:<user>/<repo>.git`,
commit, push, then Settings → Pages → main, `/docs`.
