#!/usr/bin/env python3
"""Playwright test of the built site (docs/), in English, French and Chinese. Lessons-only site: no video, no slides.

    python3 ~/.vibe/skills/lesson-animator/scripts/serve.py docs 8090     # from this repo's root, in another shell
    python3 tools/test_site.py [--base http://127.0.0.1:8090] [--docs docs] [--teacher ../eda-learning-lab06]

(Serve docs/ with lesson-animator's serve.py, not `python3 -m http.server`: only serve.py answers Range requests,
so the audio can jump.) Per language (EN / FR / ZH): no console error, no 404, no request outside the site (0
external requests, fonts included); self-hosted fonts load; one transcript section per slide; the quiz scores n/n
when answered right and 0/n when answered wrong; the Track A guide is rendered in the page language; downloads
(transcript, quiz, the example files the page lists; examples/wrong is not offered); the EN | FR | 中文 switcher
has exactly one active link, keeps #hash and preserves the Light/Dark theme across the language jump (page and
lab); the Light/Dark theme toggle flips <html data-theme>, persists in localStorage["site-theme"] across a reload,
and reaches the lab (bootstrap on load + live storage-event sync between two open pages); the lab opens in the
same language with no leftover text of the other languages; the EN, FR and ZH transcripts have the same number of
sentences in every slide (tools/check_sentences.py); the page has no video, subtitles file, slide deck or PDF; the
model and strings files of the lab are there, each built copy defaults to its own language (DEFAULT_LANG), the
strings module has the same shape in en/fr/zh, and the lab has no tests/ folder.

The lesson player is shown on the page only when docs/<lang>/lessons/index.html exists (Stage 5b builds it), and
the page says nothing about lessons otherwise: both directions are checked. Once the player exists (per language):
the section sits in a wide wrap with a padded title block and a rounded card; PART 1 AUTO-LOADS ON THE FIRST
VISIT WITH NO CLICK (frame src set, part-1 page fetched, window.__lesson up); the player lists every built part
with a title and a length; #part-N opens part N; `ended` from a part shows the countdown and then loads part N+1;
the language link carries #part-N; the theme toggle reaches the lesson iframe and the part page inside it live
(storage event); and every built part page has the subtitles menu with the other languages and 中文, the "Sounds"
button, window.__lesson.errors empty, audio that answers 200, no console error, no request outside the site.
Parts not built yet are skipped, and the output says how many of the five exist.
The lab's own challenges and widgets are tested by tools/test_lab_site.py.

The test Chromium cannot decode the audio, so `ended` is dispatched on #lesson-audio instead of playing it.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--base", default="http://127.0.0.1:8090")
ap.add_argument("--docs", default=HERE / "docs", type=Path)
ap.add_argument("--teacher", default=HERE.parent / "eda-learning-lab06", type=Path)
args = ap.parse_args()
BASE = args.base.rstrip("/")
DOCS = args.docs.resolve()
MODULE = args.teacher / "courses/learn_compaction/module02-05-compact-1d"
TOOL = "compact-1d"

sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("build_site", HERE / "build_site.py")
build_site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_site)  # PARTS, LANGS, LANGS_META (the same constants the build uses)
N_PARTS = len(build_site.PARTS)
PREFIX = {lang: meta[0] for lang, meta in build_site.LANGS_META.items()}

N_SECTIONS = {}
QUIZ = {}
for lang in ("en", "fr", "zh"):
    if lang == "en":
        tr, qz = MODULE / "transcript.md", MODULE / "quiz.json"
    else:
        tr = HERE / "i18n" / lang / "module02-05-compact-1d" / "transcript.md"
        qz = HERE / "i18n" / lang / "quiz.json"
    N_SECTIONS[lang] = len(re.findall(r"^## Slide ", tr.read_text(encoding="utf-8"), flags=re.M))
    QUIZ[lang] = json.loads(qz.read_text(encoding="utf-8"))

TXT = {  # words the pages show per language
    "en": {"prefix": "", "pass": "passed", "fail": "try again", "lab_btn": "Open the lab", "reset": "Reset",
           "theme_btn": "Dark", "theme_btn_other": "Light", "title_word": "1-D compaction",
           "track_word": "Golden 1", "lab_heading": "Challenges", "lab_status_pass": "PASS", "leftover_lab": []},
    "fr": {"prefix": "fr/", "pass": "réussi", "fail": "réessayez", "lab_btn": "Ouvrir le lab", "reset": "Recommencer",
           "theme_btn": "Sombre", "theme_btn_other": "Clair", "title_word": "Compactage 1-D",
           "track_word": "Référence 1", "lab_heading": "Défis", "lab_status_pass": "RÉUSSI",
           "leftover_lab": ["Challenges", "Pick one", "Show hint", "Hide hint", "Next challenge", "Stop checking",
                            "Load starter example", "Reset workspace", "Reveal pass result", "Idle", "Your job:",
                            "Slide B to exactly", "Check</button>", ">Start<"]},
    "zh": {"prefix": "zh/", "pass": "通过", "fail": "再试一次", "lab_btn": "打开实验", "reset": "重来",
           "theme_btn": "深色", "theme_btn_other": "浅色", "title_word": "一维紧凑化",
           "track_word": "黄金值 1", "lab_heading": "挑战", "lab_status_pass": "通过",
           "leftover_lab": ["Challenges", "Pick one", "Show hint", "Hide hint", "Next challenge", "Stop checking",
                            "Load starter example", "Reset workspace", "Reveal pass result", "Idle", "Your job:",
                            "Défis", "Commencer", "Vérifier", "Check</button>", ">Start<"]},
}
EXAMPLE_FILES = sorted(Path(f).name for f, _ in build_site.LANGS["en"]["files"])  # examples/wrong/ is not offered

rows: list[tuple[str, str, bool]] = []


def check(lang: str, what: str, ok: bool, detail: str = "") -> None:
    rows.append((lang, what + (f" ({detail})" if detail and not ok else ""), bool(ok)))


def correct_index(item: dict) -> int:
    return (0 if item["answer"] else 1) if item["type"] == "true_false" else item["answer"]


def watch(pg, problems: list[str]) -> None:
    pg.on("console", lambda m: m.type == "error" and problems.append(f"console: {m.text}"))
    pg.on("pageerror", lambda e: problems.append(f"page error: {e}"))
    # v5.1: preload="metadata" makes the media element abort its own range request once the metadata is in
    # (net::ERR_ABORTED on the lesson audio is that, not a failed download: the audio answering 200 is checked
    # separately below)
    pg.on("requestfailed", lambda r: problems.append(f"request failed: {r.url} {r.failure}")
          if not (r.url.endswith((".m4a", ".mp3", ".wav")) and r.failure and "ERR_ABORTED" in r.failure) else None)
    pg.on("response", lambda r: r.status >= 400 and problems.append(f"HTTP {r.status}: {r.url}"))
    pg.on("request", lambda r: not r.url.startswith((BASE, "data:", "blob:")) and problems.append(f"external: {r.url}"))


def built_parts(docs_lang: Path) -> list[int]:
    return sorted(k for k in range(1, N_PARTS + 1) if (docs_lang / f"lessons/part-{k}/index.html").is_file())


def lesson_frame(pg, k: int):
    """The frame of the player that shows part k (None until it loads)."""
    for f in pg.frames:
        if f.url.split("?")[0].rstrip("/").endswith(f"part-{k}/index.html"):
            return f
    return None


def wait_part(pg, k: int, timeout: float = 15000):
    pg.wait_for_function("k => document.querySelector('.pl-frame').src.includes('part-' + k + '/index.html')", arg=k, timeout=timeout)
    for _ in range(int(timeout / 100)):
        f = lesson_frame(pg, k)
        if f is not None:
            try:
                if f.evaluate("window.__lesson !== undefined"):
                    return f
            except Exception:
                pass
        pg.wait_for_timeout(100)
    raise AssertionError(f"part {k} did not load in the player")


def t_next_title(lang: str, parts: list[int], i: int) -> str:
    return build_site.LANGS[lang]["part_titles"][parts[i] - 1]


def check_lessons(b, lang: str, t: dict, docs_lang: Path) -> None:
    """The lesson player and every built part page. Nothing to check (and nothing on the page) before the player exists."""
    pre = t["prefix"]
    player_there = (docs_lang / "lessons/index.html").is_file()
    parts = built_parts(docs_lang)
    page = b.new_page(viewport={"width": 1280, "height": 2000})
    problems: list[str] = []
    watch(page, problems)
    page.goto(f"{BASE}/{pre}index.html", wait_until="networkidle")
    frame_el = page.locator("iframe.lesson-player")
    nav = page.locator(".toc a[href='#lessons']")
    check(lang, "the page shows the lesson player (iframe, nav link) only when lessons/index.html exists"
          if player_there else "no lesson player, nav link or section on the page while lessons/index.html is missing",
          (frame_el.count() == 1 and nav.count() == 1 and page.locator("#lessons").count() == 1) if player_there
          else (frame_el.count() == 0 and nav.count() == 0 and page.locator("#lessons").count() == 0))
    if not player_there:
        check(lang, f"lessons: no player yet (Stage 5b builds it), player gates skipped (0 of {N_PARTS} parts built)", True)
        page.close()
        return
    src = frame_el.get_attribute("src")
    allow = frame_el.get_attribute("allow") or ""
    check(lang, "the iframe points at lessons/index.html and allows autoplay + fullscreen (v5.11.0 allow chain)",
          src == "lessons/index.html" and "autoplay" in allow and "fullscreen" in allow)
    check(lang, "the lessons section is wide (wrap-wide) with a padded title block and a rounded player card",
          page.locator("#lessons .wrap-wide").count() == 1 and page.locator("#lessons .lessons-head").count() == 1
          and page.locator("#lessons .lessons-card").count() == 1 and page.locator("#lessons h2").count() == 1)
    page.wait_for_timeout(1500)
    h = page.evaluate("document.querySelector('iframe.lesson-player').getBoundingClientRect().height")
    check(lang, f"the frame is sized by the player (no inner scrollbar): {h:.0f} px high", h > 400)
    wide = page.evaluate("document.querySelector('#lessons .wrap-wide').getBoundingClientRect().width")
    narrow = page.evaluate("document.querySelector('main > .wrap').getBoundingClientRect().width")
    check(lang, f"the player column is wider than the reading column ({wide:.0f} > {narrow:.0f} px)", wide > narrow + 100)
    check(lang, "the page with the player: no console error, no failed request, 0 external requests", not problems, "; ".join(problems[:3]))

    # ---- the theme toggle reaches the lesson iframe live (storage event), and survives a reload
    page.evaluate("localStorage.clear()")
    page.reload(wait_until="networkidle")
    page.click("#theme-toggle")
    page.wait_for_timeout(400)
    after = page.get_attribute("html", "data-theme")
    pf = next((f for f in page.frames if f.url.split("#")[0].rstrip("/").endswith("lessons/index.html")), None)
    check(lang, "the lesson player iframe is in the page", pf is not None)
    if pf is not None:
        pf.wait_for_timeout(400)
        check(lang, "the lesson player iframe follows the theme live (storage event)",
              pf.evaluate("document.documentElement.dataset.theme || ''") == after,
              pf.evaluate("document.documentElement.dataset.theme || ''"))
        partf = lesson_frame(page, parts[0]) if parts else None
        if partf is not None:
            partf.wait_for_timeout(400)
            check(lang, "the part page inside the player follows the theme too (storage event)",
                  partf.evaluate("document.documentElement.dataset.theme || ''") == after,
                  partf.evaluate("document.documentElement.dataset.theme || ''"))
    page.reload(wait_until="networkidle")
    page.wait_for_timeout(400)
    check(lang, "the theme choice survives a reload (data-theme still set)",
          page.get_attribute("html", "data-theme") == after and page.evaluate("localStorage.getItem('site-theme')") == after)
    page.evaluate("localStorage.clear()")
    page.close()

    # ---- the player itself
    pg = b.new_page(viewport={"width": 1280, "height": 1800})
    problems = []
    watch(pg, problems)
    pg.goto(f"{BASE}/{pre}lessons/index.html", wait_until="networkidle")
    btns = pg.locator(".pl-parts button")
    nums = [int(re.sub(r"\D", "", x)) for x in btns.evaluate_all("els => els.map(e => e.querySelector('.n span').textContent)")]
    titles = btns.evaluate_all("els => els.map(e => e.querySelector('.t').textContent.trim())")
    lens = btns.evaluate_all("els => els.map(e => e.querySelector('.d').textContent.replace('✓','').trim())")
    check(lang, f"the player lists every built part ({len(parts)} of {N_PARTS}: {parts}), each with a title and a length",
          nums == parts and all(titles) and all(re.fullmatch(r"\d+:\d\d", x) for x in lens), f"{nums} {titles} {lens}")
    want_titles = build_site.LANGS[lang]["part_titles"]
    check(lang, "the part titles are the ones of the page (i18n/strings.py part_titles)",
          titles == [want_titles[k - 1] for k in parts], str(titles))
    links = pg.locator(".pl-links a[data-lang]").evaluate_all("els => els.map(e => [e.dataset.lang, e.getAttribute('href')])")
    others = sorted(l for l in ("en", "fr", "zh") if l != lang)
    check(lang, "the player links to the voice in the other languages", sorted(l[0] for l in links) == others, str(links))
    back = pg.locator(".pl-links a[target=_top]")
    check(lang, "a link back to the lab page opens in the top window", back.count() == 1 and back.get_attribute("href").startswith("../index.html"),
          str(back.count()))
    check(lang, "the player's script is running (window.__player)", pg.evaluate("window.__player ? true : false"))

    first = parts[0]
    # v5.3 (lesson-animator >= 5.3): PART 1 LOADS AND RENDERS ON THE VERY FIRST VISIT — no click needed.
    # This gate runs on a fresh landing, before any click on a Part button.
    src0 = pg.evaluate("document.querySelector('.pl-frame').getAttribute('src')")
    n_res = pg.evaluate("performance.getEntriesByType('resource').filter(e => /part-\\d+\\/index\\.html/.test(e.name)).length")
    check(lang, f"part {first} auto-loads on the first visit, no click (frame src {src0!r}, {n_res} part page(s) fetched)",
          bool(src0) and f"part-{first}/index.html" in src0 and n_res >= 1, f"src={src0!r} fetched={n_res}")
    check(lang, "without any click, the first part's button is the current one",
          pg.evaluate("window.__player.current()") == 0 and btns.nth(0).get_attribute("aria-current") == "true")
    f = wait_part(pg, first)
    check(lang, f"part {first} renders in the frame without clicking a Part button (__lesson up)",
          f.evaluate("window.__lesson !== undefined") and pg.evaluate("window.__player.current()") == 0)

    # #part-N opens part N
    for k in parts[1:]:
        pg.goto(f"{BASE}/{pre}lessons/index.html#part-{k}", wait_until="networkidle")
        pg.reload(wait_until="networkidle")
        wait_part(pg, k)
        i = parts.index(k)
        check(lang, f"#part-{k} opens part {k}", pg.evaluate("window.__player.current()") == i
              and btns.nth(i).get_attribute("aria-current") == "true" and pg.locator(".pl-parts button[aria-current=true]").count() == 1)
        break  # one jump is enough; the loop below walks every part through `ended`

    # the language link carries #part-N
    pg.goto(f"{BASE}/{pre}lessons/index.html#part-{parts[-1]}", wait_until="networkidle")
    pg.reload(wait_until="networkidle")
    wait_part(pg, parts[-1])
    href = pg.locator(".pl-links a[data-lang]").first.get_attribute("href")
    check(lang, f"the language link carries #part-{parts[-1]}", f"#part-{parts[-1]}" in href, href)

    # `ended` shows the countdown, then loads the next part
    if len(parts) > 1:
        pg.goto(f"{BASE}/{pre}lessons/index.html#part-{parts[0]}", wait_until="networkidle")
        pg.reload(wait_until="networkidle")
        f = wait_part(pg, parts[0])
        f.evaluate("document.getElementById('lesson-audio').dispatchEvent(new Event('ended'))")
        pg.wait_for_selector(".pl-next.on", timeout=3000)
        msg = pg.inner_text(".pl-next")
        check(lang, "after `ended` the countdown box names the next part", t_next_title(lang, parts, 1) in msg, msg.replace("\n", " | "))
        check(lang, "the finished part is marked done in the list", "✓" in btns.nth(0).inner_text())
        wait_part(pg, parts[1], timeout=9000)
        check(lang, f"the countdown ends and part {parts[1]} loads by itself", pg.evaluate("window.__player.current()") == 1
              and not pg.locator(".pl-next.on").count())
    pg.evaluate("localStorage.clear()")
    check(lang, "the player: no console error, no failed request, 0 external requests", not problems, "; ".join(problems[:3]))
    pg.close()

    # ---- every built part page, alone
    for k in parts:
        lp = b.new_page(viewport={"width": 1280, "height": 1600})
        probs: list[str] = []
        watch(lp, probs)
        lp.goto(f"{BASE}/{pre}lessons/part-{k}/index.html", wait_until="networkidle")
        lp.wait_for_function("window.__lesson !== undefined", timeout=10000)
        info = lp.evaluate("""() => ({errors: window.__lesson.errors || [],
            plc: window.__lesson.placement ? {checked: window.__lesson.placement.dataChecked, differ: window.__lesson.placement.dataDiffer}
                : null,
            subs: [...document.querySelectorAll('.subsel select option')].map(o => o.textContent.trim()),
            sounds: !!document.querySelector('button[data-snd=sfx]'),
            audio: document.getElementById('lesson-audio').getAttribute('src')})""")
        who = f"lesson part {k}"
        check(lang, f"{who}: no console error, no failed request, 0 external requests", not probs, "; ".join(probs[:3]))
        check(lang, f"{who}: window.__lesson.errors is empty", info["errors"] == [], str(info["errors"][:3]))
        if info["plc"]:
            check(lang, f"{who}: placement.dataDiffer = 0 (the lesson's replay agrees with the checker; {info['plc']['checked']} runs checked)",
                  info["plc"]["differ"] == 0, str(info["plc"]))
        # subtitles: Off, the voice's own language, the other languages and 中文
        other_names = [n for l, n in (("en", "English"), ("fr", "Français"), ("zh", "中文")) if l != lang]
        check(lang, f"{who}: the subtitles menu offers the other languages ({', '.join(other_names)})",
              all(n in info["subs"] for n in other_names), str(info["subs"]))
        check(lang, f"{who}: the 'Sounds' button is there", info["sounds"])
        got = lp.request.get(f"{BASE}/{pre}lessons/part-{k}/{info['audio']}").status if info["audio"] else None
        check(lang, f"{who}: audio file answers 200", got == 200, str(got))
        lp.close()
    check(lang, f"lessons built: {len(parts)} of {N_PARTS} parts" + ("" if len(parts) == N_PARTS else " (the others are skipped)"), True)


def run_lang(b, lang: str, t: dict) -> None:
    pre = t["prefix"]
    docs_lang = DOCS / pre
    ctx = b.new_context(viewport={"width": 1280, "height": 2000})
    pg = ctx.new_page()
    problems: list[str] = []
    watch(pg, problems)
    url = f"{BASE}/{pre}index.html"
    pg.goto(url, wait_until="networkidle")
    pg.evaluate("localStorage.clear()")
    pg.reload(wait_until="networkidle")
    pg.wait_for_timeout(300)

    # --- page structure
    check(lang, "html lang attribute", pg.get_attribute("html", "lang") == lang)
    check(lang, "page title is in the page language", t["title_word"] in pg.title(), pg.title())
    fonts = pg.evaluate("document.fonts.check('16px \"Source Sans 3\"') && document.fonts.check('700 16px Fraunces')")
    check(lang, "self-hosted fonts load", fonts)
    check(lang, f"{N_SECTIONS[lang]} transcript sections", pg.locator("#transcript h3").count() == N_SECTIONS[lang], str(pg.locator("#transcript h3").count()))
    check(lang, "no video, no slides, no walkthrough, no speed buttons on the page",
          pg.locator("video, .player, .parts, .speed, .slides, .walk, #slides, #walkthrough, #video").count() == 0)

    # --- downloads: transcript, quiz, and the example files the page itself lists
    for f in ("transcript.md", "quiz.json"):
        check(lang, f"download {f}", pg.request.get(f"{BASE}/{pre}{f}").status == 200)
    links = pg.eval_on_selector_all(".files a", "as => as.map(a => a.href)")
    names = sorted(Path(l).name for l in links)
    check(lang, f"{len(EXAMPLE_FILES)} example files listed (no examples/wrong)", names == EXAMPLE_FILES, str(names))
    for l in links:
        check(lang, f"download {Path(l).name} (page link)", pg.request.get(l).status == 200, l)
    check(lang, "the Track A guide is rendered in the page language",
          pg.locator("#implement .md h2").count() >= 8 and t["track_word"] in pg.inner_text("#implement"))

    # --- quiz: right answers give n/n, wrong ones 0/n
    quiz = QUIZ[lang]
    n = len(quiz["items"])
    for label, pick in (("right", lambda it: correct_index(it)),
                        ("wrong", lambda it: 1 - correct_index(it) if it["type"] == "true_false" else (correct_index(it) + 1) % len(it["choices"]))):
        pg.locator(f"#quiz-root button:has-text('{t['reset']}')").first.click()
        for i, item in enumerate(quiz["items"]):
            pg.locator(f"#quiz-root input[name=q{i}]").nth(pick(item)).check()
        pg.locator("#quiz-root button.primary").click()
        score = pg.inner_text("#quiz-root .score")
        want = f"{n} / {n}" if label == "right" else f"0 / {n}"
        word = t["pass"] if label == "right" else t["fail"]
        check(lang, f"quiz {label} answers -> {want}", score.startswith(want) and word in score, score)
    check(lang, "quiz text is in the page language", quiz["items"][0]["prompt"][:20] in pg.inner_text("#quiz-root"))

    # --- the EN | FR | 中文 switcher: one active link, keeps #hash, preserves the theme
    sw = pg.locator("nav.langs a[data-lang]")
    check(lang, "the switcher has EN, FR and 中文 links", sw.count() == 3
          and sw.evaluate_all("els => els.map(e => e.dataset.lang)") == ["en", "fr", "zh"])
    on = pg.eval_on_selector_all("nav.langs a.on", "els => els.map(e => e.dataset.lang)")
    check(lang, "exactly one switcher link is active, and it is this language", on == [lang], str(on))
    for other in ("en", "fr", "zh"):
        if other == lang:
            continue
        pg.goto(f"{url}#quiz", wait_until="networkidle")
        pg.evaluate("localStorage.setItem('site-theme', 'dark')")
        pg.locator(f"nav.langs a[data-lang='{other}']").click()
        pg.wait_for_load_state("networkidle")
        want_url = f"{BASE}/{PREFIX[other]}index.html#quiz"
        check(lang, f"switch to {other} keeps #hash and lands on the {other} page", pg.url == want_url, pg.url)
        check(lang, f"switch to {other}: the target page is in {other}", pg.get_attribute("html", "lang") == other)
        check(lang, f"switch to {other}: the theme is preserved (localStorage site-theme)",
              pg.get_attribute("html", "data-theme") == "dark", pg.get_attribute("html", "data-theme"))
    pg.evaluate("localStorage.clear()")

    # --- the Light/Dark theme toggle: flips data-theme, persists across reload
    pg.goto(url, wait_until="networkidle")
    pg.evaluate("localStorage.clear()")
    pg.reload(wait_until="networkidle")
    tg = pg.locator("#theme-toggle")
    check(lang, f"the header has a Light/Dark theme toggle (label {t['theme_btn']!r} in light mode)",
          tg.count() == 1 and tg.inner_text().strip() == t["theme_btn"], tg.inner_text() if tg.count() else "missing")
    before = pg.get_attribute("html", "data-theme")
    tg.click()
    pg.wait_for_timeout(200)
    after = pg.get_attribute("html", "data-theme")
    saved = pg.evaluate("localStorage.getItem('site-theme')")
    check(lang, f"clicking the toggle flips data-theme ({before!r} -> {after!r}) and persists it in localStorage",
          after == ("dark" if before != "dark" else "light") and saved == after, f"saved={saved!r}")
    check(lang, f"the toggle label now offers the other theme ({t['theme_btn_other']!r})",
          tg.inner_text().strip() == t["theme_btn_other"])
    pg.reload(wait_until="networkidle")
    pg.wait_for_timeout(200)
    check(lang, "the theme choice survives a reload", pg.get_attribute("html", "data-theme") == after
          and pg.evaluate("localStorage.getItem('site-theme')") == after)
    tg.click()
    pg.wait_for_timeout(200)
    check(lang, "toggling back restores the light theme", pg.get_attribute("html", "data-theme") != "dark")
    pg.evaluate("localStorage.clear()")

    # --- lab: opens in the same language; its switcher goes to the other labs; the theme reaches it
    pg.goto(url, wait_until="networkidle")
    pg.locator(f"a.btn.primary:has-text('{t['lab_btn']}')").click()
    pg.wait_for_selector("#lab-chal-sel")
    check(lang, "lab opens in the same language", pg.get_attribute("html", "lang") == lang)
    text = pg.inner_text("body")
    check(lang, f"the lab shows its own language ({t['lab_heading']!r})", t["lab_heading"] in text)
    left = [w for w in t["leftover_lab"] if w in text]
    if lang == "en":
        check(lang, "the English lab shows its English text", t["lab_heading"] in text and "Check" in text)
    else:
        check(lang, "no leftover text of the other languages in the lab", not left, str(left))
    n_opts = pg.locator("#lab-chal-sel option").count()
    check(lang, "9 challenges listed", n_opts == 9, str(n_opts))
    check(lang, "Check is disabled on load (0/N on load)", pg.is_disabled("#lab-chal-check"))
    lab_url = pg.url
    # the lab header switcher goes to the same lab in the other languages
    lsw = pg.locator("nav.langs a[data-lang]")
    check(lang, "the lab header has the EN | FR | 中文 switcher", lsw.count() == 3)
    other = "fr" if lang == "en" else "en"
    pg.locator(f"nav.langs a[data-lang='{other}']").click()
    pg.wait_for_selector("#lab-chal-sel")
    check(lang, f"lab switch goes to the {other} lab", pg.get_attribute("html", "lang") == other
          and pg.url == f"{BASE}/{PREFIX[other]}tools/{TOOL}/index.html", pg.url)
    # the theme reaches the lab: stored choice applied on load
    pg.evaluate("localStorage.setItem('site-theme', 'dark')")
    pg.goto(lab_url, wait_until="networkidle")
    pg.wait_for_selector("#lab-chal-sel")
    check(lang, "the lab applies the stored theme on load (bootstrap reads site-theme)",
          pg.get_attribute("html", "data-theme") == "dark", pg.get_attribute("html", "data-theme"))
    pg.evaluate("localStorage.clear()")
    # live storage-event sync between two open pages (shell <-> lab), no reload
    p2 = ctx.new_page()
    pr2: list[str] = []
    watch(p2, pr2)
    p2.goto(lab_url, wait_until="networkidle")
    p2.wait_for_selector("#lab-chal-sel")
    pg.goto(url, wait_until="networkidle")
    pg.evaluate("localStorage.clear()")
    pg.reload(wait_until="networkidle")
    p2.reload(wait_until="networkidle")
    pg.click("#theme-toggle")
    p2.wait_for_timeout(400)
    check(lang, "the theme toggle on the shell reaches the open lab page live (storage event, no reload)",
          p2.get_attribute("html", "data-theme") == "dark", p2.get_attribute("html", "data-theme"))
    pg.click("#theme-toggle")
    p2.wait_for_timeout(400)
    check(lang, "toggling back on the shell reaches the lab live too",
          p2.get_attribute("html", "data-theme") != "dark", p2.get_attribute("html", "data-theme"))
    p2.close()
    pg.evaluate("localStorage.clear()")
    # lab header links back to the page
    pg.goto(lab_url, wait_until="networkidle")
    pg.locator(".site-nav a", has_text=re.compile("Lab 06 home|Accueil du Lab 06|第06实验首页")).first.click()
    pg.wait_for_load_state("networkidle")
    check(lang, "lab header links back to the page", pg.locator("#lab").count() == 1)
    check(lang, "0 console errors, 404s or external requests", not problems, "; ".join(problems[:4]))
    ctx.close()
    check_lessons(b, lang, t, docs_lang)


# ===================== Gate 5 extras (added 2026-12-22) =====================
# Three standing Gate-5 suites this repo's suite predated: (a) mobile viewport 390x844+touch,
# (b) UI geometry + WCAG contrast at 1360x1000 and 1024x768, (c) GitHub Pages subpath + language-
# switcher click gate. They reuse check()/rows/BASE/DOCS/PREFIX and the same style as the suites above.
# Selectors are adapted to THIS repo's actual class names (shell: #theme-toggle, .card h2, .eyebrow,
# bare <footer>; lab: .btn-primary, #lab-chal-*, #lab-status, .metrics-pre, .chal-progress, .rule.*,
# .gap-badge, .chal-hint, .panel-head h2; player: .pl-links a[data-lang], .pl-frame; part: .ov-question
# .live .qcard, .qbtns .btn). The lab renders into #lab-root; the inspect/metrics readout is
# .metrics-body > pre.metrics-pre (its first line is "selected: X", then "span (bbox over ALL objects)").

CONTRAST_JS = r"""
(sels) => {
  function parseRGB(s){const m=s.match(/rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,\s\/]+([\d.]+))?\s*\)/);
    return m?{rgb:[+m[1],+m[2],+m[3]],a:m[4]===undefined?1:+m[4]}:null;}
  function parseHex(h){const m=(h||'').trim().match(/^#([0-9a-f]{6})$/i);if(!m)return null;
    const n=parseInt(m[1],16);return {rgb:[(n>>16)&255,(n>>8)&255,n&255],a:1};}
  function lum(c){const f=c.map(v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);});
    return 0.2126*f[0]+0.7152*f[1]+0.0722*f[2];}
  function effBg(el){ // composite ancestor background-colors over the root base (html bg or --bg token)
    const chain=[];let n=el;while(n&&n.nodeType===1){chain.push(n);n=n.parentElement;}
    const htmlCS=getComputedStyle(document.documentElement);
    let base=parseRGB(htmlCS.backgroundColor);
    if(!base||base.a<0.95){base=parseHex(htmlCS.getPropertyValue('--bg'))||{rgb:[255,255,255],a:1};}
    let acc=base.rgb.slice();
    for(let i=chain.length-1;i>=0;i--){const node=chain[i];if(node===document.documentElement)continue;
      const p=parseRGB(getComputedStyle(node).backgroundColor);
      if(p&&p.a>0){acc=[0,1,2].map(k=>p.rgb[k]*p.a+acc[k]*(1-p.a));}}
    return acc.map(Math.round);}
  function ratio(fg,bg){const L1=lum(fg),L2=lum(bg);const hi=Math.max(L1,L2),lo=Math.min(L1,L2);return (hi+0.05)/(lo+0.05);}
  const out={};
  for(const sel of sels){const el=document.querySelector(sel);
    if(!el){out[sel]=null;continue;}
    const cs=getComputedStyle(el);const fg=parseRGB(cs.color);const bg=effBg(el);const r=el.getBoundingClientRect();
    out[sel]={ratio:fg?+ratio(fg.rgb,bg).toFixed(2):null,fg:cs.color,bg:'rgb('+bg.join(',')+')',
      w:Math.round(r.width),h:Math.round(r.height),left:Math.round(r.left),right:Math.round(r.right),
      hclip:(r.right>window.innerWidth+1||r.left<-1)};}
  return out;}
"""

SHELL_PROBES = ["nav.langs a.on", "nav.langs a:not(.on)", "#theme-toggle", "h1", ".lead",
                ".card h2", ".eyebrow", "footer", ".btn.primary", ".toc a"]
LAB_PROBES = ["#lab-chal-check", "#lab-starter", ".lab-extra-actions .btn.btn-primary", "#lab-status",
              ".metrics-pre", ".chal-progress", "#lab-chal-sel", ".chal-prompt", ".trace-table th",
              ".trace-table td", ".rule.ok", ".panel-head h2", ".gap-badge", "#lab-run", "h1", ".lead"]


def _overflow(pg):
    return pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")


def _set_theme(pg, theme):
    pg.evaluate(f"localStorage.setItem('site-theme','{theme}')")


def _contrast_checks(tag, pg, probes, kind):
    res = pg.evaluate(CONTRAST_JS, probes)
    for sel in probes:
        r = res.get(sel)
        if r is None:
            check(tag, f"{kind} contrast probe present: {sel}", False, "element not found")
            continue
        check(tag, f"{kind} contrast >= 4.5:1 on {sel}", r["ratio"] is not None and r["ratio"] >= 4.5,
              f"{r['ratio']}:1 fg={r['fg']} bg={r['bg']}")


def run_mobile_suite(b):
    """(a) 390x844 + hasTouch, per EN/FR/ZH and both themes."""
    for lang in ("en", "fr", "zh"):
        pre = PREFIX[lang]
        for theme in ("light", "dark"):
            tag = f"mobile/{lang}/{theme}"
            ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
            pg = ctx.new_page()
            # --- shell: overflow + lesson-player iframe auto-sized
            pg.goto(f"{BASE}/{pre}index.html", wait_until="domcontentloaded")
            _set_theme(pg, theme); pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(1600)
            check(tag, "shell applies the theme", pg.get_attribute("html", "data-theme") == theme)
            ov = _overflow(pg)
            check(tag, "shell: no horizontal overflow at 390x844", ov <= 1, f"overflow={ov}px")
            ds = pg.evaluate("""() => { const f=document.querySelector('iframe.lesson-player');
                if(!f||!f.contentDocument) return null;
                return {sh:f.contentDocument.documentElement.scrollHeight, ch:f.clientHeight}; }""")
            check(tag, "shell lesson-player iframe auto-sized (no double scrollbar)",
                  ds is not None and ds["sh"] <= ds["ch"] + 2, str(ds))
            # --- player: overflow + .pl-frame auto-sized
            pg.goto(f"{BASE}/{pre}lessons/index.html", wait_until="domcontentloaded")
            _set_theme(pg, theme); pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(1800)
            ov = _overflow(pg)
            check(tag, "lessons player: no horizontal overflow at 390x844", ov <= 1, f"overflow={ov}px")
            ds = pg.evaluate("""() => { const f=document.querySelector('.pl-frame');
                if(!f||!f.contentDocument) return null;
                return {sh:f.contentDocument.documentElement.scrollHeight, ch:f.clientHeight}; }""")
            check(tag, "player .pl-frame auto-sized (no double scrollbar)",
                  ds is not None and ds["sh"] <= ds["ch"] + 2, str(ds))
            # --- part page: overflow + Pause & Predict checkpoint card geometry/tappability
            pg.goto(f"{BASE}/{pre}lessons/part-1/index.html", wait_until="domcontentloaded")
            _set_theme(pg, theme); pg.reload(wait_until="domcontentloaded")
            pg.wait_for_function("window.__lesson !== undefined", timeout=15000)
            ov = _overflow(pg)
            check(tag, "lesson part page: no horizontal overflow at 390x844", ov <= 1, f"overflow={ov}px")
            qs = pg.evaluate("""() => { const L=window.__lesson; let qs=[];
                if(L.questions&&L.questions.length) qs=L.questions.map(q=>(q&&typeof q==='object')?(q.t!=null?q.t:q.at):q).filter(x=>typeof x==='number'&&isFinite(x));
                else if(typeof L.question==='number') qs=[L.question]; return qs; }""")
            if qs:
                t = qs[0]
                pg.evaluate(f"() => {{ window.__lesson.seek({max(0.0, t - 1.0)}); window.__lesson.play(); }}")
                try:
                    pg.wait_for_function("document.querySelector('.stage') && document.querySelector('.stage').classList.contains('asking')", timeout=20000)
                    reached = True
                except Exception:
                    reached = False
                check(tag, "Pause & Predict checkpoint auto-pauses (stage.asking)", reached)
                if reached:
                    pg.wait_for_timeout(300)
                    geo = pg.evaluate("""() => { const vp={w:window.innerWidth,h:window.innerHeight};
                        const card=document.querySelector('.stage.asking .ov-question.live .qcard');
                        const cr=card.getBoundingClientRect();
                        const btns=[...card.querySelectorAll('.qbtns .btn')].map(b=>{const r=b.getBoundingClientRect();
                          return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom};});
                        return {vp, card:{x:cr.x,y:cr.y,w:cr.width,h:cr.height,right:cr.right,bottom:cr.bottom}, btns}; }""")
                    vp, card = geo["vp"], geo["card"]
                    check(tag, "Pause & Predict card fully inside the 390x844 viewport",
                          card["x"] >= -1 and card["y"] >= -1 and card["right"] <= vp["w"] + 1 and card["bottom"] <= vp["h"] + 1,
                          str(card))
                    check(tag, f"checkpoint shows {len(geo['btns'])} option buttons", len(geo["btns"]) >= 2, str(len(geo["btns"])))
                    for i, bt in enumerate(geo["btns"]):
                        check(tag, f"option button {i} inside viewport and >= 44px tall",
                              bt["x"] >= -1 and bt["right"] <= vp["w"] + 1 and bt["y"] >= -1 and bt["bottom"] <= vp["h"] + 1 and bt["h"] >= 44,
                              str(bt))
                    # tappability: on a short (16:9) stage the card scrolls internally (engine v5.8 design);
                    # center each option in the card's visible area and assert elementFromPoint hits it.
                    tappable = pg.evaluate("""() => { const card=document.querySelector('.stage.asking .ov-question.live .qcard');
                        card.style.scrollBehavior='auto';
                        const btns=[...card.querySelectorAll('.qbtns .btn')]; const res=[];
                        for(const b of btns){ const br=b.getBoundingClientRect(), cr=card.getBoundingClientRect();
                          card.scrollTop += (br.top-cr.top) - (card.clientHeight/2 - br.height/2);
                          const r=b.getBoundingClientRect(); const cx=r.left+r.width/2, cy=r.top+r.height/2;
                          const el=document.elementFromPoint(cx,cy);
                          res.push({hit: el?(el===b||b.contains(el)):false, cy:Math.round(cy)}); }
                        return res; }""")
                    check(tag, "every option button is hittable (elementFromPoint) when scrolled into view",
                          len(tappable) >= 2 and all(t["hit"] for t in tappable), str(tappable))
                    # one real touchscreen.tap on the first option must register an answer
                    fb = pg.evaluate("""() => { const card=document.querySelector('.stage.asking .ov-question.live .qcard');
                        card.style.scrollBehavior='auto'; const b=card.querySelector('.qbtns .btn');
                        const br=b.getBoundingClientRect(), cr=card.getBoundingClientRect();
                        card.scrollTop += (br.top-cr.top) - (card.clientHeight/2 - br.height/2);
                        const r=b.getBoundingClientRect(); return {cx:r.left+r.width/2, cy:r.top+r.height/2}; }""")
                    pg.touchscreen.tap(fb["cx"], fb["cy"]); pg.wait_for_timeout(400)
                    answered = pg.evaluate("() => { const c=document.querySelector('.ov-question.live .qcard'); const a=document.querySelector('.ov-question.live .qans'); return {cls:c?c.className:'', qans:a?a.textContent.trim():''}; }")
                    check(tag, "touchscreen.tap on an option registers an answer",
                          "answered" in answered["cls"] or bool(answered["qans"]), str(answered))
            else:
                check(tag, "lesson part page exposes question times", False, "no questions")
            # --- lab: overflow + canvas scales + tap-to-inspect parity
            pg.goto(f"{BASE}/{pre}tools/compact-1d/index.html", wait_until="domcontentloaded")
            _set_theme(pg, theme); pg.reload(wait_until="domcontentloaded")
            pg.wait_for_selector("#lab-chal-sel", timeout=15000); pg.wait_for_timeout(400)
            ov = _overflow(pg)
            check(tag, "lab: no horizontal overflow at 390x844", ov <= 1, f"overflow={ov}px")
            cv = pg.evaluate("""() => { const c=document.querySelector('canvas.cluster-canvas'); const r=c.getBoundingClientRect();
                return {w:r.width, cw:document.documentElement.clientWidth}; }""")
            check(tag, "lab canvas scales inside the viewport", 0 < cv["w"] <= cv["cw"] + 1, str(cv))
            before = pg.evaluate("() => (document.querySelector('.metrics-pre')||{}).textContent.split('\\n')[0]")
            pg.evaluate("() => { document.documentElement.style.scrollBehavior='auto'; const c=document.querySelector('.tool-layout canvas'); c.scrollIntoView({block:'center',inline:'center',behavior:'instant'}); }")
            pg.wait_for_timeout(350)
            pt = pg.evaluate("""() => { const c=document.querySelector('.tool-layout canvas');
                const r=c.getBoundingClientRect(); const chip=window.__lab.instance().chip;
                const p=window.__lab.model.chipToCanvas(10,3.5,c.clientWidth,c.clientHeight,chip);
                return {x:r.left+p.px, y:r.top+p.py}; }""")
            pg.touchscreen.tap(pt["x"], pt["y"]); pg.wait_for_timeout(300)
            after = pg.evaluate("() => (document.querySelector('.metrics-pre')||{}).textContent.split('\\n')[0]")
            check(tag, "tap on a canvas object updates the inspect readout (tap-to-inspect parity)",
                  before != after and "B" in after, f"{before!r} -> {after!r}")
            ctx.close()


def run_geometry_contrast_suite(b):
    """(b) 1360x1000 and 1024x768, per EN/FR/ZH and both themes: overflow, auto-sized iframes, clipped
    controls, canvas visible, WCAG contrast >= 4.5:1 on shell + lab probes."""
    for vw, vh, min_canvas in ((1360, 1000, 300), (1024, 768, 280)):
        for lang in ("en", "fr", "zh"):
            pre = PREFIX[lang]
            for theme in ("light", "dark"):
                tag = f"geo/{lang}/{theme}/{vw}"
                ctx = b.new_context(viewport={"width": vw, "height": vh})
                pg = ctx.new_page()
                # shell
                pg.goto(f"{BASE}/{pre}index.html", wait_until="domcontentloaded")
                _set_theme(pg, theme); pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(1400)
                ov = _overflow(pg)
                check(tag, "shell: no horizontal overflow", ov <= 1, f"overflow={ov}px")
                ds = pg.evaluate("""() => { const f=document.querySelector('iframe.lesson-player');
                    if(!f||!f.contentDocument) return null;
                    return {sh:f.contentDocument.documentElement.scrollHeight, ch:f.clientHeight}; }""")
                check(tag, "shell lesson-player iframe auto-sized (no inner scrollbar)",
                      ds is not None and ds["sh"] <= ds["ch"] + 2, str(ds))
                hdr = pg.evaluate(CONTRAST_JS, ["nav.langs", "#theme-toggle"])
                check(tag, "header controls (nav.langs, #theme-toggle) not clipped",
                      all(hdr[s] and not hdr[s]["hclip"] and hdr[s]["w"] > 0 for s in ("nav.langs", "#theme-toggle")), str(hdr))
                _contrast_checks(tag, pg, SHELL_PROBES, "shell")
                # player + part overflow
                pg.goto(f"{BASE}/{pre}lessons/index.html", wait_until="domcontentloaded")
                _set_theme(pg, theme); pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(1200)
                ov = _overflow(pg)
                check(tag, "lessons player: no horizontal overflow", ov <= 1, f"overflow={ov}px")
                pg.goto(f"{BASE}/{pre}lessons/part-1/index.html", wait_until="domcontentloaded")
                _set_theme(pg, theme); pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(800)
                ov = _overflow(pg)
                check(tag, "lesson part page: no horizontal overflow", ov <= 1, f"overflow={ov}px")
                # lab
                pg.goto(f"{BASE}/{pre}tools/compact-1d/index.html", wait_until="domcontentloaded")
                _set_theme(pg, theme); pg.reload(wait_until="domcontentloaded")
                pg.wait_for_selector("#lab-chal-sel", timeout=15000); pg.wait_for_timeout(500)
                ov = _overflow(pg)
                check(tag, "lab: no horizontal overflow", ov <= 1, f"overflow={ov}px")
                cv = pg.evaluate("() => { const c=document.querySelector('canvas.cluster-canvas'); const r=c.getBoundingClientRect(); return {w:r.width, left:r.left, right:r.right, cw:document.documentElement.clientWidth}; }")
                check(tag, f"lab canvas fully visible (width >= {min_canvas})",
                      cv["w"] >= min_canvas and cv["left"] >= -1 and cv["right"] <= cv["cw"] + 1, str(cv))
                ctl = pg.evaluate(CONTRAST_JS, ["#lab-chal-sel", "#lab-chal-start", "#lab-chal-check", "#lab-status", ".metrics-pre"])
                check(tag, "lab controls (select/start/check/status/readout) not clipped",
                      all(ctl[s] and not ctl[s]["hclip"] and ctl[s]["w"] > 0 for s in ctl), str({k: v["hclip"] for k, v in ctl.items() if v}))
                # open the trace <details> so its table is visible for a meaningful contrast probe
                pg.evaluate("() => { const d=document.getElementById('lab-trace-table'); if(d) d.open=true; }")
                pg.wait_for_timeout(200)
                _contrast_checks(tag, pg, LAB_PROBES, "lab")
                ctx.close()
    # state-dependent lab contrast probes (colors are language- and viewport-independent): drive the
    # hint / fail / pass / bad-rule states once per theme and measure those elements.
    for theme in ("light", "dark"):
        tag = f"geo/state/{theme}"
        ctx = b.new_context(viewport={"width": 1360, "height": 1000})
        pg = ctx.new_page()
        pg.goto(f"{BASE}/tools/compact-1d/index.html", wait_until="domcontentloaded")
        _set_theme(pg, theme); pg.reload(wait_until="domcontentloaded")
        pg.wait_for_selector("#lab-chal-sel", timeout=15000); pg.wait_for_timeout(400)

        def click_btn(text):
            pg.evaluate("""(t) => { const btns=[...document.querySelectorAll('.lab-extra-actions button, #lab-chal-actions button, .starter-note button')];
                const b=btns.find(x=>x.textContent.trim()===t); if(b) b.click(); return !!b; }""", text)
            pg.wait_for_timeout(120)
        # hint state
        pg.click("#lab-chal-start"); pg.wait_for_timeout(150)
        pg.click("#lab-chal-hint"); pg.wait_for_timeout(150)
        _contrast_checks(tag, pg, [".chal-hint"], "lab")
        # fail state (Check on the untouched starter never passes)
        pg.click("#lab-chal-check"); pg.wait_for_timeout(200)
        _contrast_checks(tag, pg, ["#lab-status"], "lab")
        check(tag, "status is in the fail state for the probe", "fail" in (pg.get_attribute("#lab-status", "class") or ""))
        # bad-rule / bad-gap state: select B and nudge it onto A (overlap)
        click_btn("B")
        for _ in range(4):
            click_btn("←")
        _contrast_checks(tag, pg, [".rule.bad", ".gap-badge.bad", ".metric-badge.bad"], "lab")
        # pass state: reset, solve challenge 1 (B to x=5), Check
        click_btn("Reset to starter"); pg.wait_for_timeout(150)
        pg.click("#lab-chal-start"); pg.wait_for_timeout(120)
        click_btn("B")
        for _ in range(3):
            click_btn("←")
        pg.click("#lab-chal-check"); pg.wait_for_timeout(250)
        check(tag, "status is in the pass state for the probe", "pass" in (pg.get_attribute("#lab-status", "class") or ""))
        _contrast_checks(tag, pg, ["#lab-status", ".rule.ok", ".metric-badge.ok"], "lab")
        ctx.close()


class _LimitedReader:
    def __init__(self, f, n):
        self.f, self.n = f, n

    def read(self, k=-1):
        if self.n <= 0:
            return b""
        if k < 0 or k > self.n:
            k = self.n
        d = self.f.read(k); self.n -= len(d); return d

    def close(self):
        self.f.close()


class _RangeHandler(http.server.SimpleHTTPRequestHandler):
    """Static handler with HTTP Range support + a project-subpath prefix strip (GitHub Pages shape)."""
    subpath = ""

    def translate_path(self, path):
        if self.subpath:
            p = "/" + self.subpath
            if path == p or path.startswith(p + "/"):
                path = path[len(p):] or "/"
        return super().translate_path(path)

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes"); super().end_headers()

    def send_head(self):
        rng = self.headers.get("Range"); path = self.translate_path(self.path)
        if not rng or not os.path.isfile(path):
            return super().send_head()
        m = re.match(r"bytes=(\d*)-(\d*)", rng)
        if not m:
            return super().send_head()
        size = os.path.getsize(path); first, last = m.group(1), m.group(2)
        if first == "":
            n = int(last or 0); start = max(size - n, 0); end = size - 1
        else:
            start = int(first); end = int(last) if last else size - 1
        end = min(end, size - 1)
        if start >= size or start > end:
            self.send_error(416); return None
        f = open(path, "rb"); f.seek(start)
        self.send_response(206); self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1)); self.end_headers()
        return _LimitedReader(f, end - start + 1)

    def log_message(self, *a):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError):
            pass


def run_subpath_lang_suite(b):
    """(c) Serve docs/ under a simulated GitHub Pages project subpath (with Range) and click EVERY
    language switcher — shell nav.langs and in-player .pl-links a[data-lang] — EN->FR->ZH->EN."""
    import socket
    sub = DOCS.name  # e.g. "docs" -> use the repo folder name for the subpath
    sub = "eda-compaction-module-lab6"
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    cls = type("BoundRangeHandler", (_RangeHandler,), {"subpath": sub})
    handler = functools.partial(cls, directory=str(DOCS))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}/{sub}"
    tag = "subpath"
    try:
        ctx = b.new_context(viewport={"width": 1360, "height": 1000})
        pg = ctx.new_page()
        problems = []

        def watch(pg):
            pg.on("console", lambda m: m.type == "error" and problems.append(f"console: {m.text}"))
            pg.on("pageerror", lambda e: problems.append(f"pageerror: {e}"))
            pg.on("requestfailed", lambda r: problems.append(f"reqfail: {r.url} {r.failure}")
                  if not (r.url.endswith((".m4a", ".mp3", ".wav")) and r.failure and "ERR_ABORTED" in r.failure) else None)
            pg.on("response", lambda r: r.status >= 400 and problems.append(f"HTTP {r.status}: {r.url}"))
        watch(pg)

        def norm(u):
            return u.split("#")[0].rstrip("/")

        # --- shell switcher EN -> FR -> ZH -> EN
        pg.goto(f"{base}/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(500)
        check(tag, "subpath shell loads HTTP 200", pg.request.get(f"{base}/index.html").status == 200)
        for lang, suffix in (("fr", "/fr/index.html"), ("zh", "/zh/index.html"), ("en", "/index.html")):
            pg.click(f"nav.langs a[data-lang='{lang}']")
            pg.wait_for_load_state("domcontentloaded"); pg.wait_for_timeout(400)
            ok_url = norm(pg.url).endswith(suffix.rstrip("/")) or norm(pg.url).endswith(suffix)
            status = pg.request.get(pg.url.split("#")[0]).status
            check(tag, f"shell switcher -> {lang} lands HTTP 200 under the subpath",
                  ok_url and status == 200 and f"/{sub}/" in pg.url, f"url={pg.url} status={status}")
        # --- in-player voice switcher EN -> FR -> ZH -> EN (preserves #part-N)
        pg.goto(f"{base}/lessons/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(900)
        for lang, suffix in (("fr", "/fr/lessons/index.html"), ("zh", "/zh/lessons/index.html"), ("en", "/lessons/index.html")):
            pg.click(f".pl-links a[data-lang='{lang}']")
            pg.wait_for_load_state("domcontentloaded"); pg.wait_for_timeout(700)
            ok_url = norm(pg.url).endswith(suffix.rstrip("/"))
            status = pg.request.get(pg.url.split("#")[0]).status
            check(tag, f"player voice switcher -> {lang} lands HTTP 200 under the subpath",
                  ok_url and status == 200 and f"/{sub}/" in pg.url, f"url={pg.url} status={status}")
        check(tag, "subpath: zero 404/5xx, zero failed requests, zero console/page errors",
              not problems, "; ".join(problems[:4]))
        ctx.close()
    finally:
        srv.shutdown()



with sync_playwright() as p:
    b = p.chromium.launch()
    for lang in ("en", "fr", "zh"):
        run_lang(b, lang, TXT[lang])
    # Gate 5 extras (standing battery this suite predated)
    run_mobile_suite(b)
    run_geometry_contrast_suite(b)
    run_subpath_lang_suite(b)
    b.close()

# --- static checks on the built files
docs = DOCS
for lang in ("en", "fr", "zh"):
    pre = PREFIX[lang]
    d = docs / pre / "tools" / TOOL
    check("static", f"{pre}tools/{TOOL} has no tests/ folder", d.is_dir() and not (d / "tests").exists() and not list(d.glob("test_*")))
    check("static", f"{pre}tools/{TOOL} has the model and strings files",
          (d / "compact-1d-lab-model.js").is_file() and (d / "compact-1d-strings.js").is_file())
    m = re.search(r'export const DEFAULT_LANG = "(\w+)";', (d / "compact-1d-strings.js").read_text(encoding="utf-8"))
    check("static", f"{pre}tools/{TOOL} strings module defaults to {lang!r}", bool(m) and m.group(1) == lang, m.group(1) if m else "missing")
    page = (d / "index.html").read_text(encoding="utf-8")
    check("static", f"{pre}tools/{TOOL}/index.html is <html lang={lang!r}>", f'<html lang="{lang}">' in page)
    check("static", f"{pre}tools/{TOOL}/index.html carries the theme bootstrap (site-theme)",
          'localStorage.getItem("site-theme")' in page and 'addEventListener("storage"' in page)
    check("static", f"{pre}tools/{TOOL}/index.html carries the EN | FR | 中文 switcher",
          page.count("nav.langs") >= 1 and 'data-lang="zh"' in page)
# the strings module has the same shape in en / fr / zh
shape = subprocess.run(["node", str(HERE / "tools/strings_shape.mjs"), str(docs / "tools" / TOOL / "compact-1d-strings.js")],
                       capture_output=True, text=True)
check("static", "the lab strings module has the same shape in en, fr and zh (tools/strings_shape.mjs)",
      shape.returncode == 0, (shape.stdout + shape.stderr)[:300])
# the fr/zh chrome is translated
fr_ui = (docs / "fr/assets/clustering-ui.js").read_text(encoding="utf-8")
zh_ui = (docs / "zh/assets/clustering-ui.js").read_text(encoding="utf-8")
check("static", "the French lab chrome is translated (Défis, Vérifier) and keeps no English heading",
      "<h2>Défis</h2>" in fr_ui and ">Vérifier</button>" in fr_ui and "<h2>Challenges</h2>" not in fr_ui)
check("static", "the Chinese lab chrome is translated (挑战, 检查) and keeps no English heading",
      "<h2>挑战</h2>" in zh_ui and ">检查</button>" in zh_ui and "<h2>Challenges</h2>" not in zh_ui)
check("static", "examples/wrong/ is not published", not (docs / "examples/wrong").exists())
check("static", "no video, subtitles file, deck or PDF in docs/ (parts/, video.mp4, *.vtt, *.srt, slides*, steps)",
      not [f for f in docs.rglob("*") if f.is_file() and (f.suffix in {".mp4", ".vtt", ".srt", ".pdf", ".pptx"} or f.name.startswith("slides")
           or "parts" in f.relative_to(docs).parts or "steps" in f.relative_to(docs).parts)])
cs = importlib.util.spec_from_file_location("check_sentences", HERE / "tools/check_sentences.py")
cs_mod = importlib.util.module_from_spec(cs)
cs.loader.exec_module(cs_mod)
check("static", "EN, FR and ZH have the same number of sentences in every slide (tools/check_sentences.py)",
      cs_mod.main(["--teacher", str(args.teacher)]) == 0)

ext = []
for f in list(docs.rglob("*.css")) + list(docs.rglob("*.js")) + list(docs.rglob("*.html")):
    s = f.read_text(encoding="utf-8", errors="ignore")
    ext += [f"{f.relative_to(docs)}: {m}" for m in re.findall(r"@import\s+url\(\s*[\"']?https?://[^)]+|<(?:script|link|img)[^>]+(?:src|href)=[\"']https?://[^\"']+|fonts\.(?:googleapis|gstatic)\.com", s)
            if "rel=\"alternate\"" not in m]
check("static", "no external stylesheet, script, image or font reference in docs/", not ext, "; ".join(ext[:3]))
# every switcher href is relative (GitHub Pages project subpaths 404 on root-absolute links)
bad_hrefs = []
for f in docs.rglob("*.html"):
    s = f.read_text(encoding="utf-8", errors="ignore")
    for m in re.findall(r'data-base="([^"]*)"', s):
        if m.startswith("/") or "://" in m:
            bad_hrefs.append(f"{f.relative_to(docs)}: {m}")
check("static", "every language-switcher href is a strict relative path (subpath-safe)", not bad_hrefs, "; ".join(bad_hrefs[:3]))

w = max(len(r[1]) for r in rows)
bad = [r for r in rows if not r[2]]
for lang, what, ok in rows:
    print(f"{lang:6} {what.ljust(w)}  {'ok' if ok else 'FAIL'}")
groups = {}
for _l, _w, _ok in rows:
    groups.setdefault(_l.split("/")[0], []).append(_ok)
for _k in ("en", "fr", "zh", "static", "mobile", "geo", "subpath"):
    if _k in groups:
        _m = groups[_k]
        print(f"[{ _k }] {len(_m)} checks, {sum(1 for x in _m if not x)} failed")
print(f"\n{len(rows)} checks, {len(bad)} failed")
sys.exit(1 if bad else 0)
