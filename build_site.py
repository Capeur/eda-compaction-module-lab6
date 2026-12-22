#!/usr/bin/env python3
"""Build the trilingual (English / French / Chinese) Lab 06 GitHub Pages site (1-D compaction, X pass) into docs/.

    docs/            English page + English lab
    docs/fr/         French page + French lab
    docs/zh/         Chinese page + Chinese lab
    Every shell carries the EN | FR | 中文 switcher (it rewrites the URL language segment to the same
    page/lab and keeps the #hash; the Light/Dark theme survives because it lives in
    localStorage["site-theme"] and every page applies it on load) and a Light/Dark theme toggle
    (persisted in localStorage["site-theme"], synced live into the same-origin lesson player, lesson
    pages and lab via the "storage" event).

This is a lessons-only site: there is no slide video, no video parts, no subtitles file, no slide deck. The media are
the animated lessons of the lesson-animator (docs/lessons/, docs/fr/lessons/, docs/zh/lessons/, one player with all
five parts), built by that skill in Stage 5b, not here. They survive a rebuild, and the page shows the player (an
iframe in a wide wrap with a rounded card and a padded title block) only when docs/<lang>/lessons/index.html exists,
so the site builds before the first lesson is made.

Sources
    English: your eda-learning clone (with the Lab 06 upgrade applied)
        courses/learn_compaction/module02-05-compact-1d/   transcript, EXAMPLES.md, quiz.json, examples/
        platform/tools/compact-1d/                         interactive browser lab (tests/ is not copied)
    French: this repo
        i18n/fr/module02-05-compact-1d/transcript.md       French narration (same sentences as the English one)
        i18n/fr/EXAMPLES.md, quiz.json                     Track A guide and quiz
        i18n/fr/lab_strings.py                             French text for the lab page and the shared challenge chrome
    Chinese (subtitles only for the voice; full page + lab here; transcript to be checked by a native reader):
        i18n/zh/module02-05-compact-1d/transcript.md, i18n/zh/EXAMPLES.md, i18n/zh/quiz.json, i18n/zh/lab_strings.py
    The lab's own strings module (platform/tools/compact-1d/compact-1d-strings.js) carries en + fr + zh blocks;
    the build patches its DEFAULT_LANG per language copy after a same-shape check (tools/strings_shape.mjs).
        i18n/strings.py                                     page text in the three languages
        site_src/                                           page template, CSS, quiz script, self-hosted fonts

The EN, FR and ZH transcripts must have the same number of sentences in every slide: tools/check_sentences.py runs
first and stops the build when they differ.

Usage (from this repo's root):
    python3 build_site.py --repo ../eda-learning-lab06

Needs: python3, node (to check the lab strings module), and `pip install markdown`.
"""
from __future__ import annotations

import argparse
import html
import importlib.util
import json
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "site_src"
I18N = HERE / "i18n"
FR_ROOT = I18N / "fr"
ZH_ROOT = I18N / "zh"
FR_MODULE = FR_ROOT / "module02-05-compact-1d"
ZH_MODULE = ZH_ROOT / "module02-05-compact-1d"
MODULE_REL = Path("courses/learn_compaction/module02-05-compact-1d")
TOOL_REL = Path("platform/tools/compact-1d")
TOOL = "compact-1d"
STRINGS_JS = "compact-1d-strings.js"   # every word of the lab; carries en + fr + zh, DEFAULT_LANG patched per copy
ASSET_REL = Path("platform/assets")

# The five lessons, as (first slide, last slide) of transcript.md (slides = narration sections; no PDF in this lab).
# Titles: i18n/strings.py (part_titles); the lessons themselves are built in Stage 5b (lessons/part-N/).
PARTS = [(1, 6), (7, 13), (14, 20), (21, 27), (28, 34)]

# language -> (url prefix under docs/, i18n root or None for English)
LANGS_META = {"en": ("", None), "fr": ("fr/", FR_ROOT), "zh": ("zh/", ZH_ROOT)}

sys.path.insert(0, str(I18N))
from strings import LANGS  # noqa: E402


FONTS = [  # self-hosted (fonts.googleapis.com is blocked or very slow in some regions)
    ("Source Sans 3", 400, "source-sans-3-latin-400-normal.woff2"),
    ("Source Sans 3", 600, "source-sans-3-latin-600-normal.woff2"),
    ("Source Sans 3", 700, "source-sans-3-latin-700-normal.woff2"),
    ("Fraunces", 500, "fraunces-latin-500-normal.woff2"),
    ("Fraunces", 700, "fraunces-latin-700-normal.woff2"),
    ("IBM Plex Mono", 400, "ibm-plex-mono-latin-400-normal.woff2"),
    ("IBM Plex Mono", 500, "ibm-plex-mono-latin-500-normal.woff2"),
]
GOOGLE_FONTS = re.compile(r'@import url\("https://fonts\.googleapis\.com[^)]*\);\s*')

# Light/Dark theme: one localStorage key, <html data-theme>, applied by every page on load and synced live
# into the same-origin iframes via the "storage" event (lesson-animator >= v5.3 reads the same key).
THEME_KEY = "site-theme"
THEME_BOOTSTRAP = (
    "<script>\n"
    f'try {{ var __t = localStorage.getItem("{THEME_KEY}"); if (__t === "dark" || __t === "light") document.documentElement.dataset.theme = __t; }} catch (e) {{}}\n'
    f'window.addEventListener("storage", function (e) {{ if (e.key === "{THEME_KEY}") document.documentElement.dataset.theme = (e.newValue === "dark" || e.newValue === "light") ? e.newValue : ""; }});\n'
    "</script>\n"
)
# dark overrides for the lab page (the platform CSS has no dark tokens); injected before </head>
LAB_DARK_CSS = (
    "<style>\n"
    ':root[data-theme="dark"] { color-scheme: dark; --bg: #12100c; --surface: #1b1915; --surface2: #26231d;\n'
    "  --ink: #ece7dc; --muted: #a8a294; --line: #37332b; --accent: #4ec3ae; --accent-hover: #6fd4c1;\n"
    # Gate 5 extras (WCAG): the semantic ok/err/warn tokens and their backgrounds must be overridden for
    # dark too, not just the neutrals — otherwise dark-mode badges keep the LIGHT values and fall below
    # 4.5:1 (measured on the built lab: .rule.ok 3.3, .rule.bad/.gap-badge.bad 2.71, .metric-badge.ok 3.3,
    # .challenge-status.pass 1.73, .challenge-status.fail 1.94, .chal-hint 2.22, .panel-head h2 2.34).
    # Bright text tokens for the dark surfaces + dark background tokens keep every probe >= 4.5:1.
    "  --ok: #5fce93; --err: #ef8f8f; --warn: #e8c36a; --signal: #e8c36a;\n"
    "  --ok-bg: #0f2318; --err-bg: #2c1515; --warn-bg: #2a2313; }\n"
    'html[data-theme="dark"] body { background: var(--bg); color: var(--ink); }\n'
    'html[data-theme="dark"] .site-header, html[data-theme="dark"] .site-footer { background: var(--surface); border-color: var(--line); color: var(--muted); }\n'
    'html[data-theme="dark"] .panel, html[data-theme="dark"] .card, html[data-theme="dark"] .challenge { background: var(--surface); border-color: var(--line); }\n'
    # .panel-head otherwise keeps the platform's rgba(255,255,255,.55) light band -> light ink on it = 2.34:1
    'html[data-theme="dark"] .panel-head { background: var(--surface2); border-color: var(--line); }\n'
    'html[data-theme="dark"] .btn { background: var(--surface2); border-color: var(--line); color: var(--ink); }\n'
    'html[data-theme="dark"] .btn-primary { background: var(--accent); border-color: var(--accent); color: #12100c; }\n'
    'html[data-theme="dark"] input, html[data-theme="dark"] select { background: var(--surface2); border-color: var(--line); color: var(--ink); }\n'
    'html[data-theme="dark"] canvas { background: var(--surface); }\n'
    "</style>\n"
)


def fontface_css(prefix: str) -> str:
    """@font-face rules pointing at docs/fonts/ (prefix = path from the CSS file)."""
    return "".join(
        f'@font-face{{font-family:"{fam}";font-style:normal;font-weight:{w};font-display:swap;'
        f'src:url("{prefix}{f}") format("woff2");}}\n'
        for fam, w, f in FONTS
    )


def die(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    raise SystemExit(1)


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rel_href(from_dir: str, to_file: str) -> str:
    """Relative href from a page directory (posix, under docs/) to a target file (posix, under docs/)."""
    return posixpath.relpath(to_file, start=from_dir or ".")


# ---------------------------------------------------------------- language switcher (every shell)

def langs_nav(t: dict, from_dir: str, page_rel: str) -> str:
    """The EN | FR | 中文 switcher for a page at docs/<from_dir>/<page_rel> (page_rel = e.g. "index.html" or
    "tools/compact-1d/index.html"). hrefs are relative (subpath-safe); the inline script re-appends the
    current #hash at click time, so the reader keeps their place; the theme survives via localStorage."""
    links = []
    for lang in ("en", "fr", "zh"):
        prefix, _ = LANGS_META[lang]
        target = f"{prefix}{page_rel}"
        href = rel_href(from_dir, target)
        on = ' class="on" aria-current="true"' if lang == t["lang"] else ""
        label = {"en": "EN", "fr": "FR", "zh": "中文"}[lang]
        links.append(f'<a href="{href}" data-lang="{lang}" data-base="{href}" hreflang="{lang}" lang="{lang}"{on}>{label}</a>')
    return (
        f'<nav class="langs" aria-label="{esc(t["langs_label"])}">\n'
        + "\n".join("          " + l for l in links)
        + "\n        </nav>"
    )


SWITCHER_JS = (
    "<script>\n"
    "// EN | FR | 中文: each link already points at the same page in the other language (the URL language\n"
    "// segment changes on navigation); keep the reader's #hash, and the theme survives because it lives\n"
    "// in localStorage[\"site-theme\"] and every page applies it on load.\n"
    'document.querySelectorAll("nav.langs a[data-lang]").forEach((a) =>\n'
    '  a.addEventListener("click", () => { a.href = a.dataset.base + location.hash; })\n'
    ");\n"
    "</script>\n"
)

THEME_TOGGLE_JS = (
    "<script>\n"
    "// Light/Dark theme: persisted in localStorage (\"site-theme\") and synced live into the same-origin\n"
    "// lesson player, the lesson pages and the lab via the \"storage\" event (they carry the same bootstrap).\n"
    "(function () {\n"
    f'  var KEY = "{THEME_KEY}", root = document.documentElement, btn = document.getElementById("theme-toggle");\n'
    '  function sysDark() { return window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches; }\n'
    "  function apply(t) {\n"
    "    root.dataset.theme = t;\n"
    '    if (btn) btn.textContent = t === "dark" ? btn.dataset.light : btn.dataset.dark;\n'
    "  }\n"
    '  var t = null; try { t = localStorage.getItem(KEY); } catch (e) {}\n'
    '  apply(t === "dark" || t === "light" ? t : (sysDark() ? "dark" : "light"));\n'
    "  if (btn) btn.addEventListener(\"click\", function () {\n"
    '    var next = root.dataset.theme === "dark" ? "light" : "dark";\n'
    "    try { localStorage.setItem(KEY, next); } catch (e) {}\n"
    "    apply(next);   // the storage event flips the iframes; this page flips here\n"
    "  });\n"
    '  window.addEventListener("storage", function (e) {\n'
    "    if (e.key !== KEY) return;\n"
    "    var v = e.newValue;\n"
    '    apply(v === "dark" || v === "light" ? v : (sysDark() ? "dark" : "light"));\n'
    "  });\n"
    "})();\n"
    "</script>\n"
)


def theme_button(t: dict) -> str:
    return (f'<button type="button" id="theme-toggle" class="theme-toggle" data-dark="{esc(t["theme_dark"])}" '
            f'data-light="{esc(t["theme_light"])}" aria-label="{esc(t["theme_label"])}" '
            f'title="{esc(t["theme_toggle_title"])}">{esc(t["theme_dark"])}</button>')


# ---------------------------------------------------------------- lessons (built by the lesson-animator, Stage 5b)

def lessons_ready(out: Path) -> bool:
    """The player of the lessons (docs/<lang>/lessons/index.html) was built."""
    return (out / "lessons" / "index.html").is_file()


def lessons_html(t: dict, out: Path) -> tuple[str, str]:
    """(nav link, section) for the lesson player: both empty until the player exists. The section sits in a
    wide wrap (out of the narrow reading column) with a padded title block above the rounded player card."""
    if not lessons_ready(out):
        return "", ""
    nav = f'<a href="#lessons">{t["nav_lessons"]}</a>'
    section = (
        '<section id="lessons">\n'
        '    <div class="wrap wrap-wide">\n'
        '      <div class="card lessons-head">\n'
        f'        <h2>{t["lessons_h2"]}</h2>\n'
        f'        <p>{t["lessons_intro"]}</p>\n'
        '      </div>\n'
        '      <div class="card lessons-card">\n'
        f'        <iframe class="lesson-player" src="lessons/index.html" title="{esc(t["lessons_title"])}" allow="autoplay; fullscreen; screen-wake-lock" allowfullscreen '
        'style="width:100%;border:0;min-height:700px"></iframe>\n'
        '      </div>\n'
        '      <script>\n'
        'addEventListener("message", (e) => { const f = document.querySelector(".lesson-player");\n'
        '  if (f && e.source === f.contentWindow && e.data && e.data.lessonPlayer && e.data.ev === "height"\n'
        '      && !document.documentElement.classList.contains("pseudo-fs")\n'
        '      && !matchMedia("(orientation: landscape) and (max-height: 500px)").matches) f.style.height = e.data.h + 16 + "px"; });\n'
        '      </script>\n'
        '    </div>\n'
        '  </section>')
    return nav, section


# ---------------------------------------------------------------- browser lab

def copy_lab(repo: Path, out: Path, lang: str, t: dict, docs_root: Path) -> None:
    """Copy the lab into out/tools/<tool>/ (+ the shared assets it imports), patch the strings module's
    DEFAULT_LANG to this language, and give the lab page a standalone header with the language switcher
    and the theme toggle (the platform nav/search are not deployed here)."""
    tool, assets = repo / TOOL_REL, repo / ASSET_REL
    dest_tool, dest_assets = out / "tools" / TOOL, out / "assets"
    dest_tool.mkdir(parents=True, exist_ok=True)
    dest_assets.mkdir(parents=True, exist_ok=True)
    for f in tool.iterdir():  # files only: tests/ (Playwright + model checks) stays in the course repo
        if f.is_file():
            shutil.copy2(f, dest_tool / f.name)
    assert not (dest_tool / "tests").exists()

    # Shared course assets the lab imports (follow the import graph).
    needed, todo = {"site.css", "tools-shared.css", "clustering-lab.css"}, []
    for f in tool.glob("*.js"):
        todo += re.findall(r'from\s+"\.\./\.\./assets/([^"]+)"', f.read_text(encoding="utf-8"))
    while todo:
        name = todo.pop()
        if name in needed:
            continue
        needed.add(name)
        todo += re.findall(r'from\s+"\./([^"]+)"', (assets / name).read_text(encoding="utf-8"))
    for name in sorted(needed):
        shutil.copy2(assets / name, dest_assets / name)
        if name.endswith(".css"):
            css = (dest_assets / name).read_text(encoding="utf-8")
            if GOOGLE_FONTS.search(css):
                rel = out.relative_to(docs_root)          # "" for English, "fr" / "zh" otherwise
                fonts_prefix = "../" * (len(rel.parts) + 1) + "fonts/"
                css = fontface_css(fonts_prefix) + GOOGLE_FONTS.sub("", css)
                (dest_assets / name).write_text(css, encoding="utf-8")

    # The strings module carries en + fr + zh; each built copy defaults to its own language.
    strings_path = dest_tool / STRINGS_JS
    src_text = strings_path.read_text(encoding="utf-8")
    patched, n = re.subn(r'export const DEFAULT_LANG = "\w+";', f'export const DEFAULT_LANG = "{lang}";', src_text)
    if n != 1:
        die(f"{STRINGS_JS}: expected exactly one DEFAULT_LANG export")
    strings_path.write_text(patched, encoding="utf-8")

    # Standalone header with the language switcher + theme toggle; theme bootstrap + dark CSS in <head>.
    page = (dest_tool / "index.html").read_text(encoding="utf-8")
    page = re.sub(r'\s*<script src="\.\./\.\./assets/site\.js"></script>', "", page)
    lab_dir = f"{LANGS_META[lang][0]}tools/{TOOL}"          # directory of this lab page, under docs/
    header = (
        '<header class="site-header">\n    <div class="site-header-inner">\n'
        f'      <p class="brand"><a href="../../index.html">{t["lab_brand"]}</a></p>\n'
        '      <nav class="site-nav" aria-label="Site">\n'
        f'        <a href="../../index.html">{t["lab_nav_home"]}</a>\n'
        f'        <a href="../../index.html#lessons">{t["lab_nav_lessons"]}</a>\n'
        '      </nav>\n'
        '      <div class="lab-controls">\n'
        f'        {langs_nav(t, lab_dir, f"tools/{TOOL}/index.html")}\n'
        f'        {theme_button(t)}\n'
        '      </div>\n    </div>\n  </header>'
    )
    page = re.sub(r'<header class="site-header">.*?</header>', lambda m: header, page, flags=re.S)
    page = re.sub(r'<footer class="site-footer">.*?</footer>',
                  f'<footer class="site-footer">{t["lab_footer"]}</footer>', page, flags=re.S)
    page = page.replace("</head>", THEME_BOOTSTRAP + LAB_DARK_CSS + "</head>")
    page = page.replace("</body>", SWITCHER_JS + THEME_TOGGLE_JS + "</body>")
    (dest_tool / "index.html").write_text(page, encoding="utf-8")
    # Mobile-first UI upgrade (2026-12-22): inject lab-mobile.css into the built lab page.
    # UI/CSS only — zero TTS, zero model/string changes. Reproducible on every build.
    _mob = SRC / "lab-mobile.css"
    if _mob.is_file():
        _p = dest_tool / "index.html"
        _t = _p.read_text(encoding="utf-8")
        if "lab-mobile-css" not in _t:
            _t = _t.replace("</head>", '<style id="lab-mobile-css">\n' + _mob.read_text(encoding="utf-8") + "\n</style>\n</head>")
            _p.write_text(_t, encoding="utf-8")


def translate_lab(out: Path, lang: str) -> None:
    """Apply i18n/<lang>/lab_strings.py to this language's copy; fail if the lab drifted."""
    root = LANGS_META[lang][1]
    table = load_module(root / "lab_strings.py", f"lab_strings_{lang}").STRINGS
    missing = []
    files: dict[str, str] = {}
    for rel, en, translated in table:
        path = out / rel
        text = files.get(rel) or path.read_text(encoding="utf-8")
        if en not in text:
            missing.append(f"{rel}: {en[:70]}")
            continue
        files[rel] = text.replace(en, translated)
    if missing:
        die(f"{lang} lab strings not found (the lab changed in eda-learning?). Update "
            f"i18n/{lang}/lab_strings.py:\n  " + "\n  ".join(missing))
    for rel, text in files.items():
        (out / rel).write_text(text, encoding="utf-8")


def check_strings_shape(out: Path) -> None:
    """The lab strings module must carry en + fr + zh with the same shape (keys + {placeholders})."""
    if not shutil.which("node"):
        die("node is needed to check the lab strings module")
    en_js = out / "tools" / TOOL / STRINGS_JS
    check = subprocess.run(["node", str(HERE / "tools/strings_shape.mjs"), str(en_js)], capture_output=True, text=True)
    if check.returncode:
        die(f"{STRINGS_JS} does not have the same shape in en/fr/zh:\n{check.stdout}{check.stderr}")
    # the fr/zh copies must differ from the en copy only in the DEFAULT_LANG line
    base = en_js.read_text(encoding="utf-8")
    for lang in ("fr", "zh"):
        other = (out / LANGS_META[lang][0] / "tools" / TOOL / STRINGS_JS).read_text(encoding="utf-8")
        strip = lambda s: re.sub(r'export const DEFAULT_LANG = "\w+";', "", s)
        if strip(base) != strip(other):
            die(f"docs/{LANGS_META[lang][0]}tools/{TOOL}/{STRINGS_JS} differs from the English copy beyond DEFAULT_LANG")


# ---------------------------------------------------------------- page

def render_markdown(path: Path) -> str:
    import markdown

    return markdown.markdown(path.read_text(encoding="utf-8"), extensions=["tables", "fenced_code"])


def transcript_html(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    parts = []
    for title, body in re.findall(r"^## Slide \d+ — (.+?)\n(.*?)(?=^## Slide |\Z)", text, flags=re.S | re.M):
        body = re.sub(r"```.*?```", "", body, flags=re.S)
        body = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body)
        body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
        paras = [p.strip() for p in body.split("\n\n") if p.strip()]
        parts.append(f"<h3>{esc(title)}</h3>" + "".join(f"<p>{esc(p)}</p>" for p in paras))
    return "\n".join(parts)


def check_sentences(repo: Path) -> None:
    """EN, FR and ZH have the same number of sentences in every slide (the subtitles of one language sit over the
    voice of another, sentence by sentence). Stops the build when they differ."""
    cs = load_module(HERE / "tools/check_sentences.py", "check_sentences")
    if cs.main(["--teacher", str(repo)]):
        die("the EN, FR and ZH transcripts do not have the same sentences per slide (see above)")


def build_language(repo: Path, out: Path, lang: str, base: str, docs_root: Path) -> dict:
    """Build one language into `out`. `base` is the path from `out` to the shared docs/ root."""
    t = LANGS[lang]
    prefix, i18n_root = LANGS_META[lang]
    en_module = repo / MODULE_REL
    if lang == "en":
        transcript, examples_md, quiz_path = en_module / "transcript.md", en_module / "EXAMPLES.md", en_module / "quiz.json"
    else:
        transcript = i18n_root / "module02-05-compact-1d" / "transcript.md"
        examples_md, quiz_path = i18n_root / "EXAMPLES.md", i18n_root / "quiz.json"

    out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(transcript, out / "transcript.md")
    shutil.copy2(quiz_path, out / "quiz.json")

    # Browser lab (fr/zh copies are translated after the copy).
    copy_lab(repo, out, lang, t, docs_root)
    if lang != "en":
        translate_lab(out, lang)

    quiz = json.loads(quiz_path.read_text(encoding="utf-8"))
    nav_lessons, lessons = lessons_html(t, out)
    files = "\n".join(f'<a href="{base}{f}" download><code>{Path(f).name}</code><small>{esc(d)}</small></a>'
                      for f, d in t["files"])
    page_rel = "index.html"
    fill = {k: v for k, v in t.items() if isinstance(v, str)}
    fill.update({
        "base": base,
        "quiz_intro": t["quiz_intro"].format(n=len(quiz["items"])),
        "NAV_LESSONS": nav_lessons, "LESSONS": lessons,
        "LAB_ITEMS": "\n".join(f"<li>{esc(x)}</li>" for x in t["lab_items"]),
        "QUIZ_JSON": json.dumps(quiz, ensure_ascii=False).replace("</", "<\\/"),
        "EXAMPLES_HTML": render_markdown(examples_md),
        "EXAMPLE_FILES": files,
        "TRANSCRIPT": transcript_html(transcript),
        "LANGS_NAV": langs_nav(t, prefix.rstrip("/"), page_rel),
        "THEME_BUTTON": theme_button(t),
        "SWITCHER_JS": SWITCHER_JS,
        "THEME_TOGGLE_JS": THEME_TOGGLE_JS,
        "THEME_BOOTSTRAP": THEME_BOOTSTRAP,
    })
    page = (SRC / "index.html.tmpl").read_text(encoding="utf-8")
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m.group(1)] if m.group(1) in fill else die(f"no text for {{{{{m.group(1)}}}}}"), page)
    (out / "index.html").write_text(page, encoding="utf-8")
    return {"lessons": lessons_ready(out)}


# ---------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", required=True, type=Path, help="path to your eda-learning clone")
    ap.add_argument("--out", default=HERE / "docs", type=Path, help="output folder (default: docs/)")
    args = ap.parse_args()
    repo = args.repo.expanduser().resolve()
    if not (repo / MODULE_REL / "transcript.md").is_file() or not (repo / TOOL_REL / "index.html").is_file():
        die(f"{repo} does not look like eda-learning with the Lab 06 upgrade applied")
    check_sentences(repo)

    out = args.out.resolve()
    # Built lessons (docs/lessons, docs/fr/lessons, docs/zh/lessons) are not made by this script: keep them.
    keep = HERE / ".cache/lessons-keep"   # (a crashed run leaves them here: the next run puts them back)
    for rel in ("lessons", "fr/lessons", "zh/lessons"):
        if (out / rel).is_dir():
            shutil.rmtree(keep / rel, ignore_errors=True)
            (keep / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(out / rel), str(keep / rel))
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copytree(SRC / "fonts", out / "fonts")
    (out / "page.css").write_text(fontface_css("fonts/") + (SRC / "page.css").read_text(encoding="utf-8"), encoding="utf-8")
    shutil.copy2(SRC / "quiz.js", out / "quiz.js")
    (out / "examples").mkdir()
    for f, _ in LANGS["en"]["files"]:  # code files are shared by all languages
        shutil.copy2(repo / MODULE_REL / f, out / f)

    for rel in ("lessons", "fr/lessons", "zh/lessons"):  # back before the pages are built: they look for the folders
        if (keep / rel).is_dir():
            (out / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(keep / rel), str(out / rel))
    report = {}
    for lang in ("en", "fr", "zh"):
        prefix, _ = LANGS_META[lang]
        base = "../" * len(Path(prefix).parts) if prefix else ""
        report[lang] = build_language(repo, out / prefix, lang, base, out)
    check_strings_shape(out)
    size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) / 1e6
    for lang, r in report.items():
        print(f"[{lang}] lesson player: {'yes' if r['lessons'] else 'not built yet (section hidden)'}")
    print(f"Built {out} ({size:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
