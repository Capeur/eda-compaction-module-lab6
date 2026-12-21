#!/usr/bin/env python3
"""Playwright test of the BUILT Lab 06 "1-D compaction (X pass)" lab site, in English and French.

Ported from the Stage 4 suite of the same lab (teacher clone:
../eda-learning-lab06/platform/tools/compact-1d/tests/test_lab_playwright.py — 606 lines, which serves
platform/ itself on :8124 and tests the EN lab only). This file tests the BUILT site instead — docs/
(EN) and docs/fr/ (FR) — which must be served EXTERNALLY first (this test starts no HTTP server):

    /home/capeur/eda-venv/bin/python /home/capeur/.vibe/skills/lesson-animator/scripts/serve.py docs 8090
    (run from this repo's root, in another shell)

    /home/capeur/eda-venv/bin/python tools/test_lab_site.py [--base http://127.0.0.1:8090]
                                                            [--lang en|fr|both] [--headed]

Lab URLs: {base}/tools/compact-1d/index.html (EN) and {base}/fr/tools/compact-1d/index.html (FR).
Exit 0 = 0 FAIL. Prints one PASS/FAIL line per check, a per-language summary line and a total line.

Per language the suite runs the Stage 4 matrices against the built page:
  0. page shell + chrome: html lang, h1/eyebrow/skip-link/<title> of the language, the 9 model
     challenges in #lab-chal-sel, no N+1 buttons, Check disabled on load, userActed=false on the
     starter instance, the idle status word, the 0 / 9 progress line, and every chrome label
     (Start/Check/hint/Next/Stop/picker/"Challenges" h2/starter button/panel headings) compared to
     the words DERIVED from the built files;
  1-3. anti-gaming: 0/9 pass on Start, on mid-challenge Reset-to-starter, on the study reveal and on
     reveal+one edit (per challenge), plus the chrome starter-button disarm path;
  4. the pedagogy widgets (pure views): min_gap trade-off slider with live winner badge (g=1..6),
     pass trace table, Compact-X replay stepper (prefix spans 20,20,20,16,14), live rule checklist
     (BOUNDS/OVERLAP/MIN_GAP/Y_UNTOUCHED), hatched pinned zones (canvas pixel scan), gap-shrink
     overlay badges, span counter with improved badge, Y-untouched indicator;
  5. the 9 positives (canvas click, arrow buttons, pin, Run Compact X) with their metrics lines;
  6. the negatives (wrong gap, partial build, edit after method, method while pinned, method after
     reveal, single run, not pinned, wrong touching push, untouched touching starter);
  7. colours (first object A drawn blue, wire W drawn as a line — canvas backing-store pixels, so
     the injected theme bootstrap / dark style cannot affect them), the per-language i18n check
     (FR: no English chrome left; EN: positive control that the English chrome renders), and no
     console / page / request errors.

Every expectation is read from the BUILT files, never hardcoded per language:
  - button labels, widget/metrics templates, challenge texts: the built compact-1d-strings.js of that
    language via node (S = STRINGS[DEFAULT_LANG]), exactly like the Stage 4 lab_meta();
  - the shared-chrome words (Start/Check/hint/status/progress/...): single-line regexes over the
    built assets/clustering-ui.js of that language, cross-checked against CHROME_EXPECT below
    (EN = the platform literals, FR = the build's translation table);
  - every expected number: the live model in the page (window.__lab.instance()/state()/model), never
    a constant — except the script promises the Stage 4 suite itself asserts (replay prefix spans
    20,20,20,16,14 and the g=3 trade-off span 18).

Notes / assumptions about the built layout (each is enforced by a check above):
  - "Run Compact X", "min_gap", "improved", "tiny_compact", "touching" stay untranslated by design
    and are deliberately NOT in the leftover lists; "Check"/"Start"/"Restart" are matched as exact
    button labels (">Check<", ">Start<"), not as page text, because challenge prompts may
    legitimately contain those words;
  - the canvas pixel checks read the canvas backing store (getImageData), so the theme bootstrap
    script + dark style injected before </head> (CSS variables only) cannot affect them;
  - the FR <title> is expected to contain "passe X" (mirroring the FR h1 "Compactage 1-D (passe X)");
  - the challenge level words ([Intro]/[Practice]/[Stretch]) come from the model file, not the
    strings module, so they render untranslated in the FR menu unless the build translates the
    model too (not checked here — outside this suite's scope).

Needs: /home/capeur/eda-venv/bin/python with playwright (+ chromium installed) and node on PATH.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import socket
import subprocess
import sys
import urllib.parse
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parents[1]      # the site repo root (this file lives in tools/)
DOCS = (HERE / "docs").resolve()
TOOL = "compact-1d"
LANG_PREFIX = {"en": "", "fr": "fr/"}
VIEWPORT = {"width": 1400, "height": 3000}

# The page shell of each built language (outside #lab-root, translated by the build).
PAGE_SHELL = {
    "en": {"html_lang": "en", "h1": "1-D compaction (X pass)", "eyebrow": "Interactive tool",
           "skip": "Skip to content", "title_marker": "X pass", "title_banned": "(X or Y)"},
    "fr": {"html_lang": "fr", "h1": "Compactage 1-D (passe X)", "eyebrow": "Outil interactif",
           "skip": "Aller au contenu", "title_marker": "passe X", "title_banned": "(X ou Y)"},
}

# The chrome words each built language must show. The test DERIVES the words from the built
# assets/clustering-ui.js of the language (chrome_words) and cross-checks them against this table:
# EN = the platform literals, FR = the translation table the build applies.
CHROME_EXPECT = {
    "en": {
        "passWord": "PASS", "failWord": "Not yet — try again or show hint", "idleWord": "Idle",
        "armedWord": "Challenge armed — act, then Check", "starterWord": "Starter loaded (reference)",
        "loadWord": "Load a challenge with Start", "startLabel": "Start", "restartLabel": "Restart",
        "checkBtn": "Check", "hintShow": "Show hint", "hintHide": "Hide hint",
        "nextBtn": "Next challenge", "stopBtn": "Stop checking", "pickOne": "Pick one",
        "clearedWord": "cleared", "hintStrong": "Hint:", "challengesH2": "Challenges",
        "starterFallback": "Load starter example",
    },
    "fr": {
        "passWord": "RÉUSSI", "failWord": "Pas encore : réessayez ou affichez l'indice",
        "idleWord": "En attente", "armedWord": "Défi lancé : agissez, puis Vérifier",
        "starterWord": "Exemple de départ chargé (référence)", "loadWord": "Lancez un défi avec Commencer",
        "startLabel": "Commencer", "restartLabel": "Recommencer", "checkBtn": "Vérifier",
        "hintShow": "Afficher l'indice", "hintHide": "Masquer l'indice", "nextBtn": "Défi suivant",
        "stopBtn": "Arrêter le défi", "pickOne": "Choisir", "clearedWord": "réussis",
        "hintStrong": "Indice :", "challengesH2": "Défis",
        "starterFallback": "Charger l'exemple de départ",
    },
}

# English chrome that must be ABSENT from the French lab. Text phrases are matched whole-word in the
# #lab-root text snapshots; labels as exact button texts (">Check<", ">Start<"); status words in the
# #lab-status texts. Deliberately NOT listed: "Run Compact X", "min_gap", "improved", "tiny_compact",
# "touching" (untranslated by design) and bare "Start"/"Check" as text (prompts may contain them).
LEFTOVER_TEXT = ["Challenges", "Pick one", "Show hint", "Hide hint", "Next challenge",
                 "Stop checking", "Load starter example"]
LEFTOVER_LABELS = ["Check", "Start", "Restart"]
LEFTOVER_STATUS = ["Idle", "PASS"]

# The challenge ids the ported Stage 4 flows drive by name.
REQUIRED_IDS = ["first-slide", "wire-slides", "compact-row-by-hand", "full-pass-by-hand",
                "run-compact-x", "run-twice-no-gain", "pin-and-build", "touching-by-hand", "run-touching"]

results: list[tuple[str, str, bool, str]] = []   # (lang, name, ok, detail)


def record(lang: str, name: str, ok: bool, detail: str = "") -> None:
    results.append((lang, name, bool(ok), detail))
    line = f"{'PASS' if ok else 'FAIL'}  [{lang}] {name}"
    if detail:
        line += f"  {detail}"
    print(line, flush=True)


def fill(tpl: str, **kw) -> str:
    """Same placeholder logic as the Stage 4 test: {word} -> kw[word], missing -> ""."""
    return re.sub(r"\{(\w+)\}", lambda m: str(kw.get(m.group(1), "")), tpl)


def lab_meta(model_path: Path, strings_path: Path, want: str) -> dict:
    """Challenge ids/modes/levels and the page's own strings (S = STRINGS[DEFAULT_LANG]) read from the
    BUILT files via node — the Stage 4 lab_meta() pattern, against docs/ instead of the clone."""
    model_path, strings_path = model_path.resolve(), strings_path.resolve()
    code = (
        "const M = await import(process.argv[1]);"
        "const S = await import(process.argv[2]);"
        "const want = process.argv[3];"
        "const lang = S.DEFAULT_LANG || want;"
        "const strings = S.STRINGS[lang] || S.STRINGS[want] || S.STRINGS.en || S.STRINGS.fr;"
        "console.log(JSON.stringify({lang,"
        "ids: M.CHALLENGE_IDS,"
        "meta: M.CHALLENGES.map((c) => ({id: c.id, mode: c.mode, level: c.level})),"
        "strings}));"
    )
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", code, model_path.as_uri(), strings_path.as_uri(), want],
        capture_output=True, encoding="utf-8", timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"node meta failed for {strings_path}: {proc.stderr[:1000]}")
    return json.loads(proc.stdout)


def chrome_words(path: Path) -> dict:
    """Derive every shared-chrome word from the BUILT assets/clustering-ui.js of this language.
    Single-line regexes: the file may use CRLF, but each snippet sits within one line, and the
    build's translation only replaces the string literals, so the snippets still match."""
    js = path.read_text(encoding="utf-8")

    def one(pattern: str) -> str:
        m = re.search(pattern, js)
        if not m:
            raise RuntimeError(f"chrome snippet not found in {path}: /{pattern}/")
        return m.group(1)

    def two(pattern: str) -> tuple[str, str]:
        m = re.search(pattern, js)
        if not m:
            raise RuntimeError(f"chrome snippet not found in {path}: /{pattern}/")
        return m.group(1), m.group(2)

    idle_words = re.findall(r'setStatus\("idle", "([^"]+)"\)', js)
    if len(idle_words) < 3:
        raise RuntimeError(f"expected >= 3 setStatus(\"idle\", ...) snippets in {path}, got {idle_words}")
    restart_label, start_label = two(
        r'id="lab-chal-start">\$\{state\.challengeOn \? "([^"]+)" : "([^"]+)"\}')
    hide_label, show_label = two(
        r'id="lab-chal-hint"[^>]*>\$\{state\.challengeHint \? "([^"]+)" : "([^"]+)"\}')
    h2s = re.findall(r"<h2>([^<]+)</h2>", js)
    if len(h2s) != 1:
        raise RuntimeError(f"expected exactly 1 literal <h2> in {path}, got {h2s}")
    return {
        "passWord": one(r'setStatus\("pass", "([^"]+)"\)'),
        "failWord": one(r'setStatus\("fail", "([^"]+)"\)'),
        "idleWord": one(r'statusText: "([^"]+)"'),
        "armedWord": idle_words[0],                  # startChallenge
        "starterWord": idle_words[1],                # loadStarter
        "loadWord": idle_words[2],                   # checkNow while disarmed
        "startLabel": start_label,                   # challenge off
        "restartLabel": restart_label,               # challenge on
        "checkBtn": one(r'id="lab-chal-check"[^>]*>([^<]+)</button>'),
        "hintShow": show_label,
        "hintHide": hide_label,
        "nextBtn": one(r'id="lab-chal-next"[^>]*>([^<]+)<'),
        "stopBtn": one(r'id="lab-chal-stop"[^>]*>([^<]+)<'),
        "pickOne": one(r'<label for="lab-chal-sel">([^<]+)<'),
        "clearedWord": one(r'\$\{challenges\.length\} ([^<]+)</span>'),
        "hintStrong": one(r'chal-hint"><strong>([^<]+)</strong>'),
        "challengesH2": h2s[0],
        "starterFallback": one(r'opts\.starterButtonLabel \|\| "([^"]+)"'),
    }


def server_up(base: str, timeout: float = 3.0) -> bool:
    """True if something answers TCP on the base URL's host:port (this test starts no server)."""
    try:
        u = urllib.parse.urlparse(base)
        host = u.hostname or "127.0.0.1"
        port = u.port or (443 if u.scheme == "https" else 80)
        with socket.create_connection((host, port), timeout):
            return True
    except OSError:
        return False
    return False


def run_lang(browser, lang: str, base: str) -> None:
    prefix = LANG_PREFIX[lang]
    docs_lang = DOCS / prefix
    tool_dir = docs_lang / "tools" / TOOL
    model_path = tool_dir / f"{TOOL}-lab-model.js"
    strings_path = tool_dir / f"{TOOL}-strings.js"
    chrome_path = docs_lang / "assets" / "clustering-ui.js"
    url = f"{base}/{prefix}tools/{TOOL}/index.html"
    SHELL = PAGE_SHELL[lang]
    EXP = CHROME_EXPECT[lang]

    meta = lab_meta(model_path, strings_path, lang)
    CHALLENGES = meta["ids"]
    MODES = {m["id"]: m["mode"] for m in meta["meta"]}
    S = meta["strings"]                     # STRINGS[DEFAULT_LANG] of the built module
    BTN = S["buttons"]
    W = S["widgets"]
    ME = S["metrics"]
    CW = chrome_words(chrome_path)

    pg = browser.new_page(viewport=VIEWPORT)
    pg.set_default_timeout(10000)
    errors: list[str] = []
    snapshots: list[str] = []
    labels_seen: set[str] = set()
    statuses_seen: list[str] = []
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    pg.on("requestfailed", lambda r: errors.append(f"requestfailed: {r.url}"))
    pg.goto(url, wait_until="load")
    pg.add_style_tag(content="html{scroll-behavior:auto!important}")
    pg.wait_for_function("() => window.__lab !== undefined", timeout=15000)

    # ---------- helpers (same structure as the Stage 4 test) ----------
    def status_info() -> dict:
        return pg.evaluate("() => { const e = document.querySelector('#lab-status');"
                           " return e ? { cls: e.className, text: e.textContent } : { cls: '', text: '' }; }")

    def is_pass(info: dict) -> bool:
        return "pass" in info["cls"].split() and info["text"] == CW["passWord"]

    def is_fail(info: dict) -> bool:
        return "fail" in info["cls"].split() and info["text"] == CW["failWord"]

    def show(info: dict) -> str:
        return f'cls="{info["cls"]}" text="{info["text"]}"'

    def text_of(sel: str):
        return pg.evaluate("(sel) => { const e = document.querySelector(sel);"
                           " return e ? e.textContent : null; }", sel)

    def snap() -> None:
        snapshots.append(pg.evaluate("() => document.getElementById('lab-root').textContent"))
        labels_seen.update(pg.eval_on_selector_all("#lab-root button", "els => els.map(e => e.textContent.trim())"))
        statuses_seen.append(pg.evaluate("() => { const e = document.getElementById('lab-status');"
                                         " return e ? e.textContent : ''; }"))

    def start(cid: str) -> None:
        pg.select_option("#lab-chal-sel", cid)
        pg.click("#lab-chal-start")
        pg.wait_for_timeout(80)

    def check() -> dict:
        pg.click("#lab-chal-check")
        pg.wait_for_timeout(80)
        return status_info()

    def state() -> dict:
        return pg.evaluate("() => window.__lab.state()")

    def inst() -> dict:
        return pg.evaluate("() => window.__lab.instance()")

    def btn(text: str):
        return pg.locator(f'button:text-is("{text}")')

    def click_btn(text: str) -> None:
        btn(text).click()
        pg.wait_for_timeout(60)

    def nudge(text: str, n: int) -> None:
        for _ in range(n):
            click_btn(text)

    def click_chip(cx: float, cy: float) -> None:
        pt = pg.evaluate(
            """([cx, cy]) => {
                const c = document.querySelector('.tool-layout canvas');
                c.scrollIntoView({ block: "center", inline: "center" });
                const r = c.getBoundingClientRect();
                const chip = window.__lab.instance().chip;
                const p = window.__lab.model.chipToCanvas(cx, cy, c.clientWidth, c.clientHeight, chip);
                return { px: p.px, py: p.py, x: r.left + p.px, y: r.top + p.py,
                         w: c.clientWidth, h: c.clientHeight };
            }""",
            [cx, cy],
        )
        assert 0 <= pt["px"] <= pt["w"] and 0 <= pt["py"] <= pt["h"], f"click point outside canvas: {pt}"
        pg.mouse.click(pt["x"], pt["y"])
        pg.wait_for_timeout(60)

    def metrics() -> str:
        return pg.inner_text(".metrics-body")

    def reset_action() -> None:
        click_btn(BTN["reset"])

    def layout_stats() -> dict:
        return pg.evaluate("() => { const M = window.__lab.model;"
                           " const s = M.layoutStats(window.__lab.state().layout);"
                           " return { w: s.width, h: s.height }; }")

    def gap_between(a: str, b: str):
        return pg.evaluate("([a, b]) => window.__lab.model.gapBetween(window.__lab.state().layout, a, b, 'x')",
                           [a, b])

    ARROW_L, ARROW_R, ARROW_U, ARROW_D = (
        BTN["arrows"]["left"], BTN["arrows"]["right"], BTN["arrows"]["up"], BTN["arrows"]["down"],
    )

    # ---------- 0. page shell, structure and derived chrome words ----------
    record(lang, "page: built strings module DEFAULT_LANG is this language",
           meta["lang"] == lang, f"DEFAULT_LANG={meta['lang']!r}")
    mism = {k: [CW.get(k), v] for k, v in EXP.items() if CW.get(k) != v}
    record(lang, "chrome: words derived from the built clustering-ui.js match the expected table",
           not mism, json.dumps(mism, ensure_ascii=False))
    record(lang, "page: html lang attribute",
           pg.get_attribute("html", "lang") == SHELL["html_lang"], pg.get_attribute("html", "lang"))
    record(lang, "page: h1 is the X-only title of this language", text_of("h1") == SHELL["h1"], repr(text_of("h1")))
    record(lang, "page: eyebrow text", text_of(".eyebrow") == SHELL["eyebrow"], repr(text_of(".eyebrow")))
    record(lang, "page: skip link text", text_of("a.skip-link") == SHELL["skip"], repr(text_of("a.skip-link")))
    title = pg.title()
    record(lang, "page: <title> is X-only (no X-or-Y wording)",
           SHELL["title_marker"] in title and SHELL["title_banned"] not in title, title)
    handle = pg.evaluate("() => { const l = window.__lab; return l"
                         " ? [typeof l.state, typeof l.instance, typeof l.model, typeof l.strings, typeof l.ui]"
                         " : null; }")
    record(lang, "page: window.__lab exposes state/instance/model/strings/ui",
           handle == ["function", "function", "object", "object", "object"], str(handle))
    opts = pg.eval_on_selector_all("#lab-chal-sel option", "els => els.map(e => e.value)")
    record(lang, "page has the 9 model challenges", opts == CHALLENGES, f"options={opts}")
    record(lang, "page: the Stage 4 challenge ids exist in the built model",
           set(REQUIRED_IDS) <= set(CHALLENGES), f"missing={sorted(set(REQUIRED_IDS) - set(CHALLENGES))}")
    banned_btns = ["Compact Y", "Compact 2D", "Jog W", "Shear", "Sequential", "X graph"]
    all_btn_texts = pg.eval_on_selector_all("button", "els => els.map(e => e.textContent.trim())")
    record(lang, "no N+1 buttons on the page (N1)", not any(b in all_btn_texts for b in banned_btns),
           f"buttons={all_btn_texts}")
    record(lang, "Check disabled on load", pg.locator("#lab-chal-check").is_disabled())
    st0 = state()
    record(lang, "load state: userActed false, starter instance mode",
           st0["userActed"] is False and st0["mode"] == MODES[CHALLENGES[0]],
           json.dumps({k: st0[k] for k in ("userActed", "mode")}))
    info = status_info()
    record(lang, "chrome: status on load is the derived idle word",
           "idle" in info["cls"].split() and info["text"] == CW["idleWord"], show(info))
    prog = text_of(".chal-progress")
    record(lang, "chrome: progress on load is 0 / N with the derived cleared word",
           prog == f"0 / {len(CHALLENGES)} {CW['clearedWord']}", repr(prog))
    lbl_start, lbl_check, lbl_hint = text_of("#lab-chal-start"), text_of("#lab-chal-check"), text_of("#lab-chal-hint")
    lbl_next, lbl_stop = text_of("#lab-chal-next"), text_of("#lab-chal-stop")
    lbl_pick, lbl_h2 = text_of('label[for="lab-chal-sel"]'), text_of(".chal-head h2")
    record(lang, "chrome: Start/Check/hint/Next/Stop/picker/Challenges-h2 labels are the derived words",
           (lbl_start, lbl_check, lbl_hint, lbl_next, lbl_stop, lbl_pick, lbl_h2)
           == (CW["startLabel"], CW["checkBtn"], CW["hintShow"], CW["nextBtn"], CW["stopBtn"],
               CW["pickOne"], CW["challengesH2"]),
           f"{lbl_start!r} {lbl_check!r} {lbl_hint!r} {lbl_next!r} {lbl_stop!r} {lbl_pick!r} {lbl_h2!r}")
    starter_label = text_of("#lab-starter")
    record(lang, "chrome: starter button renders S.starterButton, not the chrome fallback",
           starter_label == S["starterButton"] and starter_label != CW["starterFallback"],
           f"rendered={starter_label!r} fallback={CW['starterFallback']!r}")
    h2s = pg.evaluate("() => [...document.querySelectorAll('#lab-root .tool-layout > .panel')]"
                      ".map(p => { const h = p.querySelector('h2'); return h ? h.textContent : null; })")
    record(lang, "page: layout/metrics panel headings come from the strings module",
           h2s == [S["panels"]["layout"], S["panels"]["metrics"]], str(h2s))
    snap()

    # ---------- 1. nothing passes on Start (preset) ----------
    for i, cid in enumerate(CHALLENGES):
        start(cid)
        if i == 0:
            info = status_info()
            record(lang, "chrome: Start arms with the derived armed word",
                   "idle" in info["cls"].split() and info["text"] == CW["armedWord"], show(info))
            record(lang, "chrome: Start button flips to the derived Restart label",
                   text_of("#lab-chal-start") == CW["restartLabel"], repr(text_of("#lab-chal-start")))
            record(lang, "chrome: the challenge prompt renders the built strings prompt",
                   S["challenges"][cid]["prompt"] in pg.inner_text(".chal-prompt"), "checked")
            snap()
            pg.click("#lab-chal-hint")
            pg.wait_for_timeout(60)
            strong = pg.evaluate("() => { const e = document.querySelector('.chal-hint strong');"
                                 " return e ? e.textContent : null; }")
            record(lang, "chrome: hint button flips to the derived Hide label, hint shows the derived strong word",
                   text_of("#lab-chal-hint") == CW["hintHide"] and strong == CW["hintStrong"]
                   and S["challenges"][cid]["hint"] in pg.inner_text(".chal-hint"),
                   f"strong={strong!r} btn={text_of('#lab-chal-hint')!r}")
            snap()
            pg.click("#lab-chal-hint")  # hide again
            pg.wait_for_timeout(60)
        info = check()
        record(lang, f"start-no-pass:{cid}", not is_pass(info), show(info))
        if i == 0:
            record(lang, "chrome: a failing Check shows the derived fail word", is_fail(info), show(info))
            snap()

    # ---------- 2. mid-challenge "Reset to starter" never passes (armed-reset path) ----------
    for cid in CHALLENGES:
        start(cid)
        reset_action()
        info = check()
        record(lang, f"preset-no-pass:{cid}", not is_pass(info), show(info))
    start(CHALLENGES[0])
    pg.click("#lab-starter")  # the chrome starter button disarms the challenge
    pg.wait_for_timeout(80)
    info = status_info()
    record(lang, "chrome: the starter button disarms the challenge (Check disabled)",
           pg.locator("#lab-chal-check").is_disabled())
    record(lang, "chrome: the starter button shows the derived starter-loaded word",
           info["text"] == CW["starterWord"], show(info))
    snap()

    # ---------- 3. study reveal never passes (and taints the attempt) ----------
    for cid in CHALLENGES:
        start(cid)
        click_btn(BTN["reveal"])
        st = state()
        info = check()
        record(lang, f"reveal-no-pass:{cid}", not is_pass(info) and st["revealed"] is True,
               f'{show(info)} revealed={st["revealed"]}')
    snap()
    start("full-pass-by-hand")
    click_btn(BTN["reveal"])
    st = state()
    inst_now = inst()
    pos_ok = all(
        next(o for o in st["layout"]["objects"] if o["id"] == o2["id"])["x0"] == o2["x0"]
        and next(o for o in st["layout"]["objects"] if o["id"] == o2["id"])["x1"] == o2["x1"]
        for o2 in inst_now["run"]["objects"]
    )
    record(lang, "reveal shows the pass result", pos_ok, json.dumps(st["layout"]["objects"]))
    click_btn("A")
    click_btn(ARROW_R)  # one edit after the reveal
    st = state()
    info = check()
    record(lang, "reveal-plus-edit-no-pass:full-pass-by-hand",
           not is_pass(info) and st["revealed"] is True and st["dirty"] is True,
           f'{show(info)} revealed={st["revealed"]} dirty={st["dirty"]}')

    # ---------- 4. pedagogy widgets on the tiny starter (pure views) ----------
    start("first-slide")
    reset_action()  # tiny starter, challenge armed
    st_starter = state()
    inst_t = inst()
    run = inst_t["run"]
    before, after = run["beforeSpan"], run["afterSpan"]
    obj_starter = {o["id"]: o for o in st_starter["layout"]["objects"]}

    # 4a. min_gap trade-off slider + live winner badge
    record(lang, "widgets: trade-off slider default g=1", pg.evaluate("window.__lab.ui.gapParam") == 1)
    win = pg.inner_text("#lab-tradeoff-winner")
    exp_win = fill(W["tradeoff"]["winnerPass"], after=after, before=before)
    record(lang, "widgets: winner badge at g=1 is the pass",
           win == exp_win and "pass" in (pg.get_attribute("#lab-tradeoff-winner", "class") or ""),
           f"got '{win}' want '{exp_win}'")

    def set_slider(g: int) -> None:
        pg.evaluate(
            """(g) => { const s = document.getElementById('lab-gap-slider'); s.value = String(g); s.dispatchEvent(new Event('input')); }""",
            g,
        )
        pg.wait_for_timeout(150)

    set_slider(3)
    line3 = pg.inner_text("#lab-tradeoff-pass")
    t3 = next(r for r in inst_t["tradeoff"] if r["g"] == 3)
    exp3 = fill(W["tradeoff"]["passLine"], g=3, after=t3["afterSpan"], gain=t3["beforeSpan"] - t3["afterSpan"],
                gaps=", ".join(str(x) for x in t3["gaps"]))
    record(lang, "widgets: slider g=3 shows the model's min_gap-3 pass line (script span 18)",
           line3 == exp3 and t3["afterSpan"] == 18, f"got '{line3}'")
    set_slider(4)
    win4 = pg.inner_text("#lab-tradeoff-winner")
    t4 = next(r for r in inst_t["tradeoff"] if r["g"] == 4)
    exp4 = fill(W["tradeoff"]["tie"], after=t4["afterSpan"], before=t4["beforeSpan"])
    record(lang, "widgets: g=4 is a tie (the pass changes nothing)",
           win4 == exp4 and "tie" in (pg.get_attribute("#lab-tradeoff-winner", "class") or ""), f"got '{win4}'")
    set_slider(5)
    win5 = pg.inner_text("#lab-tradeoff-winner")
    t5 = next(r for r in inst_t["tradeoff"] if r["g"] == 5)
    exp5 = fill(W["tradeoff"]["winnerStarter"], before=t5["beforeSpan"], after=t5["afterSpan"])
    record(lang, "widgets: g=5 the starter wins (the pass would grow the layout)",
           win5 == exp5 and "starter" in (pg.get_attribute("#lab-tradeoff-winner", "class") or ""), f"got '{win5}'")
    click_btn(W["tradeoff"]["quick1"])
    record(lang, "widgets: quick button g=1 restores the pass winner",
           pg.evaluate("window.__lab.ui.gapParam") == 1 and pg.inner_text("#lab-tradeoff-winner") == exp_win,
           pg.inner_text("#lab-tradeoff-winner"))

    # 4b. pass trace table
    pg.click("#lab-trace-table summary")
    pg.wait_for_timeout(300)
    record(lang, "widgets: trace table details opens and stays open (resize rebuild keeps state)",
           pg.evaluate("document.getElementById('lab-trace-table').open") is True)
    trace_rows = pg.eval_on_selector_all("#lab-trace-table tbody tr", "els => els.map(e => e.textContent)")
    trace_ids = pg.eval_on_selector_all("#lab-trace-table tbody tr td:first-child", "els => els.map(e => e.textContent.trim())")
    run_ids = [o["id"] for o in inst_t["run"]["objects"]]
    record(lang, "widgets: trace table has one row per object",
           len(trace_rows) == len(run_ids) and trace_ids == run_ids, f"ids={trace_ids}")
    brow = next(r for r in trace_rows if r.startswith("B"))
    b_before = obj_starter["B"]
    b_after = next(o for o in inst_t["run"]["objects"] if o["id"] == "B")
    record(lang, "widgets: trace row B shows the live before -> after x range",
           f"[{b_before['x0']}, {b_before['x1']}]" in brow and f"[{b_after['x0']}, {b_after['x1']}]" in brow, brow)
    footer = pg.inner_text("#lab-trace-footer")
    exp_footer = fill(W["trace"]["footer"], before=before, after=after,
                      improved=str(run["improved"]).lower(), c=run["constraintCount"])
    record(lang, "widgets: trace footer shows the live span/improved/constraints line",
           footer == exp_footer, f"got '{footer}' want '{exp_footer}'")

    # 4c. Compact-X replay stepper
    label0 = pg.inner_text("#lab-replay-label")
    exp0 = fill(W["replay"]["step0"], n=len(inst_t["prefixes"]) - 1, span=inst_t["prefixes"][0]["span"])
    record(lang, "widgets: replay stepper starts at step 0 (starter)", label0 == exp0, f"got '{label0}'")
    for _ in range(len(inst_t["prefixes"]) - 1):
        pg.click("#lab-replay-next")
        pg.wait_for_timeout(80)
    record(lang, "widgets: replay stepper reaches the final step",
           pg.evaluate("window.__lab.ui.replayStep") == len(inst_t["prefixes"]) - 1)
    labelN = pg.inner_text("#lab-replay-label")
    last = inst_t["prefixes"][-1]
    record(lang, "widgets: replay final label shows the last slide and the final span",
           str(after) in labelN and last["placed"] in labelN, f"got '{labelN}'")
    pg.click("#lab-replay-prev")
    pg.wait_for_timeout(80)
    labelPrev = pg.inner_text("#lab-replay-label")
    record(lang, "widgets: replay Prev goes back one step",
           pg.evaluate("window.__lab.ui.replayStep") == len(inst_t["prefixes"]) - 2
           and str(inst_t["prefixes"][-2]["span"]) in labelPrev, f"got '{labelPrev}'")
    record(lang, "widgets: replay prefix spans are the script sequence 20,20,20,16,14",
           [p["span"] for p in inst_t["prefixes"]] == [20, 20, 20, 16, 14],
           str([p["span"] for p in inst_t["prefixes"]]))

    # 4d. live rule checklist
    def rule_bar() -> str:
        return pg.inner_text("#lab-rule-bar")

    bar = rule_bar()
    record(lang, "widgets: rule bar on the starter — all four rules hold",
           bar.count("✓") == 4 and "✗" not in bar, bar.replace("\n", " "))
    click_btn("B")
    nudge(ARROW_L, 7)  # B slides onto A: overlap
    bar = rule_bar()
    record(lang, "widgets: rule bar after sliding B onto A — OVERLAP and MIN_GAP break",
           bar.count("✗") == 2 and W["rules"]["OVERLAP"] in bar and W["rules"]["MIN_GAP"] in bar,
           bar.replace("\n", " "))
    reset_action()
    click_btn("B")
    click_btn(ARROW_U)  # move B up: Y no longer untouched
    bar = rule_bar()
    ybadge = pg.inner_text("#lab-y-badge")
    record(lang, "widgets: rule bar + Y badge after a Y move — Y_UNTOUCHED breaks",
           W["rules"]["Y_UNTOUCHED"] in bar and bar.count("✗") == 1
           and fill(ME["yUntouched"], y="false") in ybadge,
           f"bar={bar.replace(chr(10), ' ')} ybadge='{ybadge}'")
    reset_action()

    # 4e. gap-shrink overlay badges + span badge
    gap_txt = pg.inner_text("#lab-gap-overlay")
    g_ab, g_bc = gap_between("A", "B"), gap_between("B", "C")
    exp_ab = fill(W["gaps"]["pair"], a="A", b="B", v=g_ab)
    exp_bc = fill(W["gaps"]["pair"], a="B", b="C", v=g_bc)
    record(lang, "widgets: gap overlay on the starter shows the live A–B and B–C gaps",
           exp_ab in gap_txt and exp_bc in gap_txt, gap_txt.replace("\n", " "))
    span_badge = pg.inner_text("#lab-span-badge")
    record(lang, "widgets: span badge on the starter reads improved false",
           fill(ME["improved"], improved="false") in span_badge
           and "bad" in (pg.get_attribute("#lab-span-badge", "class") or ""), span_badge)
    click_btn("B")
    nudge(ARROW_L, 3)  # B -> A.x1 + min_gap: the A–B gap is exactly min_gap
    gap_txt = pg.inner_text("#lab-gap-overlay")
    g_ab2 = gap_between("A", "B")
    exp_ab2 = fill(W["gaps"]["pair"], a="A", b="B", v=g_ab2)
    ok_badges = pg.eval_on_selector_all("#lab-gap-overlay .gap-badge.ok", "els => els.map(e => e.textContent)")
    record(lang, "widgets: gap overlay after the slide shows the A–B gap at min_gap with the ok badge",
           exp_ab2 in gap_txt and any(exp_ab2 in t for t in ok_badges) and g_ab2 == inst_t["minGap"],
           gap_txt.replace("\n", " "))
    reset_action()

    # 4f. hatched forbidden zones over pinned objects (pixel scan)
    def scan_zone(x0, y0, x1, y1):
        return pg.evaluate(
            """([x0, y0, x1, y1]) => {
                const c = document.querySelector('.tool-layout canvas');
                const r = c.getBoundingClientRect();
                const dpr = c.width / r.width;
                const g = c.getContext('2d');
                const chip = window.__lab.instance().chip;
                const M = window.__lab.model;
                const p0 = M.chipToCanvas(x0, y0, c.clientWidth, c.clientHeight, chip);
                const p1 = M.chipToCanvas(x1, y1, c.clientWidth, c.clientHeight, chip);
                // plain cell fill = #1565c0 at alpha .85 over the canvas bg #f7faf9
                const plain = [Math.round(0.85*21+0.15*247), Math.round(0.85*101+0.15*250), Math.round(0.85*192+0.15*249)];
                let marked = 0, n = 0;
                for (let x = Math.ceil(Math.min(p0.px,p1.px)*dpr)+4; x < Math.max(p0.px,p1.px)*dpr-4; x += 2)
                  for (let y = Math.ceil(Math.min(p0.py,p1.py)*dpr)+4; y < Math.max(p0.py,p1.py)*dpr-4; y += 2) {
                    const d = g.getImageData(x, y, 1, 1).data; n++;
                    if (Math.abs(d[0]-plain[0]) + Math.abs(d[1]-plain[1]) + Math.abs(d[2]-plain[2]) > 60) marked++;
                  }
                return { n, marked };
            }""",
            [x0, y0, x1, y1],
        )

    a_obj = next(o for o in state()["layout"]["objects"] if o["id"] == "A")
    unpinned_scan = scan_zone(a_obj["x0"], a_obj["y0"], a_obj["x1"], a_obj["y1"])
    click_btn("A")
    click_btn(fill(BTN["pin"], id="A"))
    pg.wait_for_timeout(120)
    st_pin = state()
    record(lang, "widgets: pin button pins A (state + button label)",
           st_pin["pinned"] == ["A"] and btn(fill(BTN["unpin"], id="A")).count() == 1
           and btn("A" + BTN["pinnedSuffix"]).count() == 1, json.dumps(st_pin["pinned"]))
    snap()
    pinned_scan = scan_zone(a_obj["x0"], a_obj["y0"], a_obj["x1"], a_obj["y1"])
    frac_p = pinned_scan["marked"] / max(1, pinned_scan["n"])
    frac_u = unpinned_scan["marked"] / max(1, unpinned_scan["n"])
    record(lang, "widgets: pinned A's footprint is hatched (forbidden zone)",
           pinned_scan["n"] > 100 and frac_p > 0.08 and frac_p > 2 * frac_u,
           f"pinned={pinned_scan} unpinned={unpinned_scan}")
    # a pinned object cannot be moved
    click_btn("A" + BTN["pinnedSuffix"])
    click_btn(ARROW_R)
    st_mv = state()
    a_now = next(o for o in st_mv["layout"]["objects"] if o["id"] == "A")
    record(lang, "widgets: a pinned object refuses to move",
           a_now["x0"] == a_obj["x0"] and "A" not in st_mv["touched"], json.dumps(a_now))
    # the method button is disabled while pinned
    record(lang, "widgets: Run Compact X disabled while pinned", pg.locator("#lab-run").is_disabled())
    click_btn(fill(BTN["unpin"], id="A"))
    pg.wait_for_timeout(100)
    record(lang, "widgets: unpin re-enables Run Compact X", not pg.locator("#lab-run").is_disabled())
    unpinned_scan2 = scan_zone(a_obj["x0"], a_obj["y0"], a_obj["x1"], a_obj["y1"])
    record(lang, "widgets: hatch gone after unpin",
           unpinned_scan2["marked"] / max(1, unpinned_scan2["n"]) < 0.05, str(unpinned_scan2))
    reset_action()

    # 4g. colours: cell A blue, wire W a line
    px_a = pg.evaluate(
        """() => {
            const c = document.querySelector('.tool-layout canvas');
            const r = c.getBoundingClientRect();
            const dpr = c.width / r.width;
            const chip = window.__lab.instance().chip;
            const p = window.__lab.model.chipToCanvas(1, 4.4, c.clientWidth, c.clientHeight, chip);
            const d = c.getContext('2d').getImageData(Math.round(p.px*dpr), Math.round(p.py*dpr), 1, 1).data;
            return [d[0], d[1], d[2]];
        }"""
    )
    exp_a = [round(0.85 * c + 0.15 * bg) for c, bg in zip((21, 101, 192), (247, 250, 249))]
    ok_a = all(abs(a - b) <= 14 for a, b in zip(px_a, exp_a)) and px_a[2] > px_a[0] and px_a[2] > px_a[1]
    record(lang, "colour: cell A (first object) is blue", ok_a, f"pixel={px_a} expected~{exp_a}")
    px_w = pg.evaluate(
        """() => {
            const c = document.querySelector('.tool-layout canvas');
            const r = c.getBoundingClientRect();
            const dpr = c.width / r.width;
            const chip = window.__lab.instance().chip;
            const p = window.__lab.model.chipToCanvas(10, 7, c.clientWidth, c.clientHeight, chip);
            const d = c.getContext('2d').getImageData(Math.round(p.px*dpr), Math.round(p.py*dpr), 1, 1).data;
            return [d[0], d[1], d[2]];
        }"""
    )
    ok_w = px_w[0] > 140 and px_w[1] < 70 and 50 < px_w[2] < 130
    record(lang, "colour: wire W is drawn as a line (M1 colour)", ok_w, f"pixel={px_w}")

    # ---------- 5. positives (the learner's own actions) ----------
    start("first-slide")
    click_btn("B")
    click_chip(5.4, 9)  # click empty floor: slide B along X to exactly min_gap
    st = state()
    b_now = next(o for o in st["layout"]["objects"] if o["id"] == "B")
    a_now = next(o for o in st["layout"]["objects"] if o["id"] == "A")
    want_x = a_now["x1"] + inst()["minGap"]
    info = check()
    record(lang, "positive:first-slide (canvas click slides B to exactly min_gap)",
           b_now["x0"] == want_x and is_pass(info), f"B.x0={b_now['x0']} want={want_x} {show(info)}")
    snap()

    start("wire-slides")
    click_btn("W")
    nudge(ARROW_L, 4)
    info = check()
    record(lang, "positive:wire-slides", is_pass(info), show(info))

    start("compact-row-by-hand")
    click_btn("B")
    nudge(ARROW_L, 3)
    click_btn("C")
    nudge(ARROW_L, 6)
    info = check()
    m = metrics()
    dims = layout_stats()
    inst_now = inst()
    exp_span = fill(ME["span"], w=dims["w"], h=dims["h"],
                    sw=inst_now["stats"]["width"], sh=inst_now["stats"]["height"])
    record(lang, "positive:compact-row-by-hand", is_pass(info), show(info))
    record(lang, "metrics: compact-row span is the cells-only span (wire still at the old extent)",
           exp_span in m and dims["w"] == inst_now["cellsOnlySpan"], m.replace("\n", " | ")[:400])

    start("full-pass-by-hand")
    click_btn("B")
    nudge(ARROW_L, 3)
    click_btn("C")
    nudge(ARROW_L, 6)
    click_btn("W")
    nudge(ARROW_L, 4)
    info = check()
    m = metrics()
    dims = layout_stats()
    inst_now = inst()
    exp_span = fill(ME["span"], w=dims["w"], h=dims["h"],
                    sw=inst_now["stats"]["width"], sh=inst_now["stats"]["height"])
    g_ab, g_bc = gap_between("A", "B"), gap_between("B", "C")
    record(lang, "positive:full-pass-by-hand", is_pass(info), show(info))
    record(lang, "metrics: full pass span line, gaps at min_gap, improved badge true",
           exp_span in m and dims["w"] == inst_now["run"]["afterSpan"]
           and fill(ME["improved"], improved="true") in pg.inner_text("#lab-span-badge")
           and fill(ME["gapPair"], a="A", b="B", v=g_ab) in m
           and fill(ME["gapPair"], a="B", b="C", v=g_bc) in m
           and g_ab == inst_now["minGap"] and g_bc == inst_now["minGap"],
           m.replace("\n", " | ")[:400])

    start("run-compact-x")
    click_btn(BTN["runMethod"])
    info = check()
    m = metrics()
    run_now = inst()["run"]
    exp_last = fill(ME["lastRun"], txt=fill(ME["lastRunTxt"], b=run_now["beforeSpan"], a=run_now["afterSpan"],
                                            i=str(run_now["improved"]).lower(), c=run_now["constraintCount"]))
    record(lang, "positive:run-compact-x", is_pass(info), show(info))
    record(lang, "metrics: last run line shows the live before/after/improved/constraints",
           exp_last in m, m.replace("\n", " | ")[:400])

    start("run-twice-no-gain")
    click_btn(BTN["runMethod"])
    click_btn(BTN["runMethod"])
    info = check()
    m = metrics()
    inst_now = inst()
    rr = inst_now["rerun"]
    exp_last2 = fill(ME["lastRun"], txt=fill(ME["lastRunTxt"], b=rr["beforeSpan"], a=rr["afterSpan"],
                                             i=str(rr["improved"]).lower(), c=inst_now["run"]["constraintCount"]))
    record(lang, "positive:run-twice-no-gain (the second run changes nothing)",
           is_pass(info) and exp_last2 in m, f"{show(info)} | {m.replace(chr(10), ' | ')[:300]}")

    start("pin-and-build")
    click_btn("A")
    click_btn(fill(BTN["pin"], id="A"))
    click_btn("B")
    nudge(ARROW_L, 3)
    click_btn("C")
    nudge(ARROW_L, 6)
    click_btn("W")
    nudge(ARROW_L, 4)
    info = check()
    record(lang, "positive:pin-and-build", is_pass(info), show(info))

    start("touching-by-hand")
    record(lang, "mode switched to the touching instance",
           state()["mode"] == MODES["touching-by-hand"], state()["mode"])
    click_btn("B")
    click_btn(ARROW_R)
    info = check()
    m = metrics()
    dims = layout_stats()
    inst_now = inst()
    exp_span = fill(ME["span"], w=dims["w"], h=dims["h"],
                    sw=inst_now["stats"]["width"], sh=inst_now["stats"]["height"])
    record(lang, "positive:touching-by-hand (the push apart is legal, the span grows)",
           is_pass(info) and exp_span in m, f"{show(info)} | {m.replace(chr(10), ' | ')[:300]}")

    start("run-touching")
    click_btn(BTN["runMethod"])
    info = check()
    m = metrics()
    tr = inst()["run"]
    exp_last3 = fill(ME["lastRun"], txt=fill(ME["lastRunTxt"], b=tr["beforeSpan"], a=tr["afterSpan"],
                                             i=str(tr["improved"]).lower(), c=tr["constraintCount"]))
    record(lang, "positive:run-touching", is_pass(info) and exp_last3 in m,
           f"{show(info)} | {m.replace(chr(10), ' | ')[:300]}")

    prog = text_of(".chal-progress")
    record(lang, "chrome: progress after the 9 positives is N / N with the derived cleared word",
           prog == f"{len(CHALLENGES)} / {len(CHALLENGES)} {CW['clearedWord']}", repr(prog))

    # ---------- 6. negatives ----------
    start("first-slide")
    click_btn("B")
    nudge(ARROW_L, 2)  # gap 2, not exactly min_gap
    info = check()
    record(lang, "negative:wrong-gap:first-slide", not is_pass(info), show(info))

    start("full-pass-by-hand")
    click_btn("B")
    nudge(ARROW_L, 3)
    click_btn("C")
    nudge(ARROW_L, 6)  # wire left behind
    info = check()
    record(lang, "negative:wire-left-behind:full-pass-by-hand", not is_pass(info), show(info))

    start("compact-row-by-hand")
    click_btn("B")
    nudge(ARROW_L, 3)
    click_btn("C")
    nudge(ARROW_L, 5)  # B–C gap 2
    info = check()
    record(lang, "negative:wrong-second-gap:compact-row-by-hand", not is_pass(info), show(info))

    start("run-compact-x")
    click_btn(BTN["runMethod"])
    click_btn("A")
    click_btn(ARROW_R)  # edit after the method cancels it
    st = state()
    info = check()
    record(lang, "negative:edit-after-method:run-compact-x",
           not is_pass(info) and st["methodUsed"] is None and st["dirty"] is True,
           f'{show(info)} methodUsed={st["methodUsed"]} dirty={st["dirty"]}')

    start("run-compact-x")
    click_btn(BTN["reveal"])
    click_btn(BTN["runMethod"])  # method after a study view: still tainted
    st = state()
    info = check()
    record(lang, "negative:method-after-reveal:run-compact-x",
           not is_pass(info) and st["dirty"] is True, f'dirty={st["dirty"]}')

    start("run-compact-x")
    click_btn("A")
    click_btn(fill(BTN["pin"], id="A"))
    record(lang, "negative:method-while-pinned button disabled", pg.locator("#lab-run").is_disabled())
    info = check()
    record(lang, "negative:method-while-pinned check fails", not is_pass(info), show(info))
    click_btn(fill(BTN["unpin"], id="A"))

    start("run-twice-no-gain")
    click_btn(BTN["runMethod"])  # only one run
    info = check()
    record(lang, "negative:single-run:run-twice-no-gain", not is_pass(info), show(info))

    start("pin-and-build")
    click_btn("B")
    nudge(ARROW_L, 3)
    click_btn("C")
    nudge(ARROW_L, 6)
    click_btn("W")
    nudge(ARROW_L, 4)  # built correctly but A not pinned
    info = check()
    record(lang, "negative:not-pinned:pin-and-build", not is_pass(info), show(info))

    start("touching-by-hand")
    click_btn("B")
    nudge(ARROW_R, 2)  # gap 2
    info = check()
    record(lang, "negative:wrong-push:touching-by-hand", not is_pass(info), show(info))

    start("touching-by-hand")
    info = check()
    record(lang, "negative:untouched-starter:touching-by-hand (still illegal)", not is_pass(info), show(info))
    snap()

    # ---------- 7. the page's words in this language + no errors ----------
    body = "\n".join(snapshots)
    if lang == "fr":
        left_text = [w for w in LEFTOVER_TEXT if re.search(rf"\b{re.escape(w)}\b", body)]
        left_labels = [w for w in LEFTOVER_LABELS if w in labels_seen]
        left_status = [w for w in LEFTOVER_STATUS
                       if any(re.search(rf"\b{re.escape(w)}\b", s) for s in statuses_seen)]
        record(lang, "i18n: no English chrome left in the French lab",
               not (left_text or left_labels or left_status),
               f"text={left_text} labels={left_labels} status={left_status}")
        record(lang, "i18n: the French chrome renders its derived words",
               CW["challengesH2"] in body and CW["checkBtn"] in labels_seen and CW["passWord"] in statuses_seen,
               f"h2={CW['challengesH2']!r} check={CW['checkBtn']!r} pass={CW['passWord']!r}")
    else:
        missing = [w for w in LEFTOVER_TEXT
                   if w != "Load starter example" and not re.search(rf"\b{re.escape(w)}\b", body)]
        ok = (not missing and "Check" in labels_seen and "Start" in labels_seen
              and any(s == "Idle" for s in statuses_seen) and any(s == "PASS" for s in statuses_seen))
        record(lang, "i18n: the EN lab shows its English chrome (positive control)", ok,
               f"missing_text={missing} statuses={statuses_seen}")
    record(lang, "no console/page/request errors", not errors, "; ".join(errors[:6]))
    pg.close()


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default="http://127.0.0.1:8090",
                    help="base URL of the already-served built site")
    ap.add_argument("--lang", choices=["en", "fr", "both"], default="both")
    ap.add_argument("--headed", action="store_true")
    args = ap.parse_args()
    base = args.base.rstrip("/")
    langs = ["en", "fr"] if args.lang == "both" else [args.lang]

    missing = []
    for lang in langs:
        tool_dir = DOCS / LANG_PREFIX[lang] / "tools" / TOOL
        for name in ("index.html", f"{TOOL}.js", f"{TOOL}-lab-model.js", f"{TOOL}-strings.js",
                     "tiny_compact.json", "touching.json"):
            if not (tool_dir / name).is_file():
                missing.append(str(tool_dir / name))
        chrome = DOCS / LANG_PREFIX[lang] / "assets" / "clustering-ui.js"
        if not chrome.is_file():
            missing.append(str(chrome))
    if missing:
        print("FAIL built site not found — build it first, then serve it from this repo's root:")
        print("  /home/capeur/eda-venv/bin/python "
              "/home/capeur/.vibe/skills/lesson-animator/scripts/serve.py docs 8090")
        for p in missing:
            print(f"  missing: {p}")
        return 1
    if shutil.which("node") is None:
        print("FAIL node is required to read the built strings/model files (lab_meta).")
        return 1
    if not server_up(base):
        print(f"FAIL no HTTP server answers at {base} — this test starts no server; serve the built site first:")
        print("  /home/capeur/eda-venv/bin/python "
              "/home/capeur/.vibe/skills/lesson-animator/scripts/serve.py docs 8090")
        print("  (run from this repo's root, in another shell)")
        return 1

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not args.headed)
        try:
            for lang in langs:
                try:
                    run_lang(browser, lang, base)
                except Exception as exc:  # one language must not kill the other
                    record(lang, "run: completed without exception", False,
                           f"{type(exc).__name__}: {str(exc)[:300]}")
        finally:
            browser.close()

    for lang in langs:
        mine = [r for r in results if r[0] == lang]
        bad = sum(1 for r in mine if not r[2])
        print(f"[{lang}] {len(mine) - bad} PASS, {bad} FAIL  ({len(mine)} checks)")
    nfail = sum(1 for r in results if not r[2])
    print(f"TOTAL {len(results) - nfail} PASS, {nfail} FAIL  ({len(results)} checks)")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
