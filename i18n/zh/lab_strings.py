"""Chinese text for the Lab 06 browser lab (1-D compaction, X pass), except the strings module.

Every word of the lab UI lives in platform/tools/compact-1d/compact-1d-strings.js, which carries en + fr + zh
blocks; the build patches its DEFAULT_LANG to "zh" for the Chinese copy (after the tools/strings_shape.mjs
same-shape check).

What is left here are exact (file, English snippet, Chinese text) replacements for the page of the lab
(index.html) and for the shared challenge chrome (assets/clustering-ui.js). If a snippet is no longer found
(the lab or the shared file changed in eda-learning), the build stops, so a half-translated lab is never published.

Paths are relative to docs/zh/. Challenge ids, CSS classes, cell names (A/B/C/W) and numbers stay as they are.
"Run Compact X", "min_gap", "improved", "tiny_compact", "touching" stay untranslated by design (they are the
method's and the instance's proper names, referenced as such in the Chinese strings module).
The shared chrome buttons are 开始 / 检查 / 重新开始 — the Chinese strings module references them with the same words.
"""

LAB = "tools/compact-1d/"
UI = "assets/clustering-ui.js"
MODEL = "tools/compact-1d/compact-1d-lab-model.js"

STRINGS = [
    # ---------------- challenge levels (the model file renders them in the challenge menu) ----------------
    (MODEL, 'level: "Intro"', 'level: "入门"'),
    (MODEL, 'level: "Practice"', 'level: "练习"'),
    (MODEL, 'level: "Stretch"', 'level: "进阶"'),

    # ---------------- page (index.html) ----------------
    (LAB + "index.html", '<html lang="en">', '<html lang="zh">'),
    (LAB + "index.html", "<title>1-D compaction (X pass) — EDA Algorithms Platform</title>",
     "<title>一维紧凑化（X 方向）— EDA Algorithms Platform</title>"),
    (LAB + "index.html", ">Skip to content<", ">跳到主要内容<"),
    (LAB + "index.html", '<div class="eyebrow">Interactive tool</div>', '<div class="eyebrow">交互工具</div>'),
    (LAB + "index.html", "<h1>1-D compaction (X pass)</h1>", "<h1>一维紧凑化（X 方向）</h1>"),
    (LAB + "index.html",
     "Rebuild the 1-D X compaction pass by hand: slide the cells and the wire along X until the span drops 20 → 14 while every gap stays at exactly min_gap — nine challenges, and nothing passes on load, from a preset or from the study reveal until you build it yourself.",
     "亲手重建一维 X 紧凑化过程：沿 X 方向滑动单元和导线，使跨度从 20 降到 14，同时每个间距恰好保持在 min_gap 上——共九个挑战，在你自己构建之前，加载时、预设或学习揭示都不会让任何挑战通过。"),

    # ---------------- shared challenge chrome (clustering-ui.js) ----------------
    (UI, 'statusText: "Idle"', 'statusText: "空闲"'),
    (UI, '"Challenge armed — act, then Check"', '"挑战已开始：先操作，再按“检查”"'),
    (UI, '"Starter loaded (reference)"', '"已载入起始示例（参考）"'),
    (UI, '"Load a challenge with Start"', '"请先按“开始”载入挑战"'),
    (UI, '"PASS"', '"通过"'),
    (UI, '"Not yet — try again or show hint"', '"还没通过：再试一次或查看提示"'),
    (UI, '"Load starter example"', '"载入起始示例"'),
    (UI, "<h2>Challenges</h2>", "<h2>挑战</h2>"),
    (UI, "${challenges.length} cleared</span>", "${challenges.length} 已通过</span>"),
    (UI, '<label for="lab-chal-sel">Pick one</label>', '<label for="lab-chal-sel">选择</label>'),
    (UI, '"Pick a challenge and click <strong>Start</strong>. The starter example above stays available as a reference — reload it anytime."',
     '"选择一个挑战并点击“开始”。上面的起始示例始终可作为参考——随时可以重新载入。"'),
    (UI, "<strong>Hint:</strong>", "<strong>提示：</strong>"),
    (UI, 'state.challengeOn ? "Restart" : "Start"', 'state.challengeOn ? "重新开始" : "开始"'),
    (UI, 'state.challengeHint ? "Hide hint" : "Show hint"', 'state.challengeHint ? "隐藏提示" : "显示提示"'),
    (UI, ">Check</button>", ">检查</button>"),
    (UI, ">Next challenge</button>", ">下一个挑战</button>"),
    (UI, ">Stop checking</button>", ">停止挑战</button>"),
    (UI, 'el("h2", { text: "Graph" })', 'el("h2", { text: "布局" })'),
    (UI, 'el("h2", { text: "Reference / metrics" })', 'el("h2", { text: "参考 / 指标" })'),
]
