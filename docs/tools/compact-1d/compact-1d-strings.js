/**
 * compact-1d-strings.js — ALL user-facing text of the Lab 06 "1-D compaction (X pass)" lab.
 * Pure data (no DOM, no logic): compact-1d.js composes the UI from these templates and fills the
 * {placeholders} with numbers taken from compact-1d-lab-model.js, so every number on screen comes
 * from running code, never from a string. tests read this file too (node dump) to click the exact
 * button labels and to run the EN/FR same-shape check (identical keys and identical {placeholder}
 * sets in every leaf). Add a language by adding a key next to "en" and "fr".
 *
 * Scope (D5, X-only): no Y-pass / 2-D / jog / shear / sequential / benchmark wording anywhere;
 * Labs 02/04/05 appear only as one-sentence prerequisite references; the Lab 07 handoff hook
 * lives in the transcript, not in this lab's UI.
 */

export const DEFAULT_LANG = "en";

export const STRINGS = {
  en: {
    starterButton: "Reset workspace",
    idlePrompt:
      "Pick a challenge and click <strong>Start</strong>. Slide objects along X yourself, then <strong>Check</strong>. Nothing passes until you build it: on load, on Start, from a preset or from the study reveal, no challenge passes.",
    starterNote:
      "<p><strong>Your job:</strong> rebuild the 1-D X compaction pass on the tiny chip from Lab 2 — chip {chipW}×{chipH}, min_gap {minGap}, cells A/B/C and wire W. Select an object, slide it along X (click empty floor or use the arrows), pin objects to keep them fixed, or run the pass with <em>Run Compact X</em>. Challenges check <em>your</em> layout — the starter, the presets, the method button and the study reveal are marked and never count as your build. The constraint graph (Lab 4) and the longest-path labels (Lab 5) are prerequisites, referenced here in one sentence only.</p>",
    panels: { layout: "Layout (chip view)", metrics: "Reference / metrics" },
    metricText: "chip {chipW}×{chipH} · min_gap {minGap} · span {w}×{h}",
    buttons: {
      reset: "Reset to starter",
      reveal: "Reveal pass result (study)",
      runMethod: "Run Compact X",
      runMethodBlocked: "Unpin all objects to run the pass",
      pin: "Pin {id}",
      unpin: "Unpin {id}",
      pinnedSuffix: " (pinned)",
      arrows: { left: "←", right: "→", up: "↑", down: "↓" },
    },
    view: {
      yours: "view: your layout",
      revealed: "view: pass result (study) — Reset workspace to clear",
      method: "view: method result (Compact X)",
      dirty: "view: study view was used — Reset workspace to clear",
    },
    metrics: {
      selected: "selected: {selected}",
      span: "span (bbox over ALL objects): {w} × {h} — starter {sw} × {sh}",
      improved: "improved: {improved} (strict: span < starter span)",
      gaps: "gaps now: {pairs}",
      gapPair: "{a}–{b} {v}",
      gapNone: "(no gap pairs)",
      yUntouched: "Y untouched: {y}",
      legal: "legal (min_gap {minGap}, equality passes): {legal}",
      lastRun: "last Compact X run: {txt}",
      lastRunNone: "last Compact X run: none yet",
      lastRunTxt: "before {b} → after {a} · improved {i} · constraints {c}",
      moved: "moved by you: {touched}",
      movedNone: "(none yet)",
      chip: "chip {chipW}×{chipH} · min_gap {minGap} · instance: {mode}",
      modeNames: { tiny_compact: "tiny_compact (canonical)", touching: "touching (gap 0)" },
      tip: "tip: click an object to select · click empty floor to slide it along X · arrows nudge by 1 · pin keeps an object fixed",
    },
    widgets: {
      tradeoff: {
        title: "min_gap trade-off — what if the minimum gap were g? (pass on the starter)",
        slider: "min_gap g",
        quick1: "g=1",
        quick3: "g=3",
        starter: "starter span: {before}",
        passLine: "pass at g={g}: span {after} (gain {gain}) · gaps after: {gaps}",
        winnerPass: "Winner: the pass — {after} < {before}",
        winnerStarter: "Winner: the starter — {before} < {after} (the pass would grow the layout)",
        tie: "tie — {after} = {before}: the pass changes nothing",
      },
      trace: {
        title: "Pass trace on the starter (graph → labels → rewrite)",
        note: "Graph construction is Lab 4 and the longest-path labels are Lab 5 — referenced here in one sentence; this table shows the rewrite step of the pass (Lab 6).",
        colObj: "object",
        colKind: "kind",
        colBefore: "before x",
        colLabel: "label applied (L / R)",
        colAfter: "after x",
        colDelta: "Δx",
        footer: "span {before} → {after} · improved {improved} · constraints {c}",
        wireKind: "wire",
        cellKind: "cell",
      },
      replay: {
        title: "Compact-X replay stepper (one object at a time)",
        prev: "← Prev",
        next: "Next →",
        replay: "Replay",
        step0: "step 0/{n}: starter — span {span}",
        step: "step {k}/{n}: {id} slides x {from}→{to} — span {span}",
      },
      rules: {
        title: "Rule checklist (live, this layout)",
        BOUNDS: "BOUNDS",
        OVERLAP: "OVERLAP",
        MIN_GAP: "MIN_GAP",
        Y_UNTOUCHED: "Y_UNTOUCHED",
        ok: "holds",
        bad: "broken",
      },
      zone: { tag: "PINNED" },
      gaps: {
        title: "Gap-shrink overlay (live)",
        pair: "{a}–{b} gap {v}",
        ok: "at min_gap",
        bad: "below min_gap",
        over: "above min_gap",
      },
    },
    challenges: {
      "first-slide": {
        title: "Slide B to exactly min_gap",
        prompt:
          "Select B and slide it left along X until the A–B gap is exactly min_gap (1): B starts at x=8 and A ends at x=4, so B must land at x=5. A, C and W stay untouched and the layout stays legal.",
        hint: "Click B, then click empty floor just right of A (x≈5), or press ← three times.",
      },
      "wire-slides": {
        title: "The wire slides too",
        prompt:
          "In a pure X pass the wire W is kept in the x graph, so it slides as well: move W by hand from x 4–16 to x 0–12 while A, B and C stay untouched. Wires are exempt from the legality check, so the layout stays legal.",
        hint: "Click W, then press ← four times (or click empty floor at x≈0).",
      },
      "compact-row-by-hand": {
        title: "Compact the cell row by hand",
        prompt:
          "Slide B to x=5 and C to x=10 so both gaps (A–B and B–C) are exactly min_gap. A and W stay untouched — the span is measured over ALL objects, so with W still at x 4–16 the width is 16, not 14.",
        hint: "B: ← three times. C: ← six times. Watch the span counter: it reaches 14 only when W has slid too.",
      },
      "full-pass-by-hand": {
        title: "Rebuild the whole pass by hand",
        prompt:
          "Build the full pass result yourself: A stays at x 0–4, B slides to x 5–9, C to x 10–14, and the wire W to x 0–12. The span drops 20 → 14, every gap is exactly min_gap, Y never moves, and the layout stays legal.",
        hint: "B ←3, C ←6, W ←4. The span counter drops to 14 only when the wire has slid too.",
      },
      "run-compact-x": {
        title: "Run the pass",
        prompt:
          "Press Run Compact X on the untouched starter, then Check: before span 20, after span 14, improved true, 10 constraints. Do not edit after the run — an edit cancels it.",
        hint: "Start, press Run Compact X once, then Check without touching anything.",
      },
      "run-twice-no-gain": {
        title: "A second pass changes nothing",
        prompt:
          "Run Compact X twice. The second run starts from the compacted layout: before 14, after 14, improved false — improved is STRICT (after < before), so a pass that changes nothing reports false.",
        hint: "Press Run Compact X two times, then Check.",
      },
      "pin-and-build": {
        title: "Pin A, then build",
        prompt:
          "Pin A (it stays at x 0–4 in the pass; pinned objects cannot be moved and are drawn as hatched forbidden zones), then build the rest by hand: B to x 5–9, C to x 10–14, W to x 0–12.",
        hint: "Select A and press Pin A, then slide B ←3, C ←6, W ←4. Try moving A while pinned — the lab refuses.",
      },
      "touching-by-hand": {
        title: "Touching cells get pushed apart",
        prompt:
          "This starter is ILLEGAL: A (x 0–4) and B (x 4–8) touch, gap 0. Slide B right until the gap is exactly min_gap: B lands at x 5–9, the layout becomes legal — but the span GROWS 8 → 9.",
        hint: "Select B and press → once.",
      },
      "run-touching": {
        title: "Run the pass on touching cells",
        prompt:
          "Press Run Compact X on the touching starter: the pass pushes B to x 5–9, the span grows 8 → 9, improved is false (strict), and the layout becomes legal.",
        hint: "Start, press Run Compact X once, then Check.",
      },
    },
  },

  fr: {
    starterButton: "Réinitialiser l'espace de travail",
    idlePrompt:
      "Choisissez un défi et cliquez sur <strong>Commencer</strong>. Faites glisser les objets vous-même le long de X, puis <strong>Vérifier</strong>. Rien ne passe tant que vous ne l'avez pas construit : au chargement, au Commencer, depuis un préréglage ou la révélation d'étude, aucun défi ne passe.",
    starterNote:
      "<p><strong>Votre mission :</strong> reconstruire la passe de compactage 1-D en X sur la petite puce du Lab 2 — puce {chipW}×{chipH}, min_gap {minGap}, cellules A/B/C et fil W. Sélectionnez un objet, faites-le glisser le long de X (clic sur le sol vide ou flèches), épinglez des objets pour les garder fixes, ou lancez la passe avec <em>Run Compact X</em>. Les défis vérifient <em>votre</em> disposition — le départ, les préréglages, le bouton de méthode et la révélation d'étude sont marqués et ne comptent jamais comme votre construction. Le graphe de contraintes (Lab 4) et les étiquettes de plus long chemin (Lab 5) sont des prérequis, référencés ici en une phrase seulement.</p>",
    panels: { layout: "Disposition (vue puce)", metrics: "Référence / métriques" },
    metricText: "puce {chipW}×{chipH} · min_gap {minGap} · envergure {w}×{h}",
    buttons: {
      reset: "Réinitialiser le départ",
      reveal: "Révéler le résultat de la passe (étude)",
      runMethod: "Run Compact X",
      runMethodBlocked: "Désépinglez tous les objets pour lancer la passe",
      pin: "Épingler {id}",
      unpin: "Désépingler {id}",
      pinnedSuffix: " (épinglé)",
      arrows: { left: "←", right: "→", up: "↑", down: "↓" },
    },
    view: {
      yours: "vue : votre disposition",
      revealed: "vue : résultat de la passe (étude) — Réinitialiser l'espace de travail pour effacer",
      method: "vue : résultat de la méthode (Compact X)",
      dirty: "vue : la vue d'étude a été utilisée — Réinitialiser l'espace de travail pour effacer",
    },
    metrics: {
      selected: "sélection : {selected}",
      span: "envergure (bbox sur TOUS les objets) : {w} × {h} — départ {sw} × {sh}",
      improved: "improved : {improved} (strict : envergure < envergure de départ)",
      gaps: "écarts actuels : {pairs}",
      gapPair: "{a}–{b} {v}",
      gapNone: "(aucune paire d'écart)",
      yUntouched: "Y intact : {y}",
      legal: "légal (min_gap {minGap}, l'égalité passe) : {legal}",
      lastRun: "dernière passe Compact X : {txt}",
      lastRunNone: "dernière passe Compact X : aucune pour l'instant",
      lastRunTxt: "avant {b} → après {a} · improved {i} · contraintes {c}",
      moved: "déplacés par vous : {touched}",
      movedNone: "(aucun pour l'instant)",
      chip: "puce {chipW}×{chipH} · min_gap {minGap} · instance : {mode}",
      modeNames: { tiny_compact: "tiny_compact (canonique)", touching: "touching (écart 0)" },
      tip: "astuce : clic sur un objet pour le sélectionner · clic sur le sol vide pour le faire glisser le long de X · les flèches déplacent de 1 · l'épingle garde un objet fixe",
    },
    widgets: {
      tradeoff: {
        title: "Compromis min_gap — et si l'écart minimum était g ? (passe sur le départ)",
        slider: "min_gap g",
        quick1: "g=1",
        quick3: "g=3",
        starter: "envergure de départ : {before}",
        passLine: "passe à g={g} : envergure {after} (gain {gain}) · écarts après : {gaps}",
        winnerPass: "Gagnant : la passe — {after} < {before}",
        winnerStarter: "Gagnant : le départ — {before} < {after} (la passe agrandirait la disposition)",
        tie: "égalité — {after} = {before} : la passe ne change rien",
      },
      trace: {
        title: "Trace de la passe sur le départ (graphe → étiquettes → réécriture)",
        note: "La construction du graphe est le Lab 4 et les étiquettes de plus long chemin sont le Lab 5 — référencés ici en une phrase ; ce tableau montre l'étape de réécriture de la passe (Lab 6).",
        colObj: "objet",
        colKind: "type",
        colBefore: "x avant",
        colLabel: "étiquette appliquée (L / R)",
        colAfter: "x après",
        colDelta: "Δx",
        footer: "envergure {before} → {after} · improved {improved} · contraintes {c}",
        wireKind: "fil",
        cellKind: "cellule",
      },
      replay: {
        title: "Pas-à-pas du Compact-X (un objet à la fois)",
        prev: "← Préc.",
        next: "Suiv. →",
        replay: "Rejouer",
        step0: "étape 0/{n} : départ — envergure {span}",
        step: "étape {k}/{n} : {id} glisse x {from}→{to} — envergure {span}",
      },
      rules: {
        title: "Liste de règles (en direct, cette disposition)",
        BOUNDS: "LIMITES",
        OVERLAP: "CHEVAUCHEMENT",
        MIN_GAP: "MIN_GAP",
        Y_UNTOUCHED: "Y_INTACT",
        ok: "tenue",
        bad: "cassée",
      },
      zone: { tag: "ÉPINGLÉ" },
      gaps: {
        title: "Superposition de réduction des écarts (en direct)",
        pair: "écart {a}–{b} {v}",
        ok: "au min_gap",
        bad: "sous le min_gap",
        over: "au-dessus du min_gap",
      },
    },
    challenges: {
      "first-slide": {
        title: "Glisser B jusqu'à exactement min_gap",
        prompt:
          "Sélectionnez B et faites-le glisser vers la gauche le long de X jusqu'à ce que l'écart A–B soit exactement min_gap (1) : B part de x=8 et A finit à x=4, donc B doit atterrir à x=5. A, C et W restent intacts et la disposition reste légale.",
        hint: "Cliquez sur B, puis clic sur le sol vide juste à droite de A (x≈5), ou appuyez trois fois sur ←.",
      },
      "wire-slides": {
        title: "Le fil glisse aussi",
        prompt:
          "Dans une passe X pure, le fil W est conservé dans le graphe en x, donc il glisse aussi : déplacez W à la main de x 4–16 à x 0–12 pendant que A, B et C restent intacts. Les fils sont exemptés du contrôle de légalité, donc la disposition reste légale.",
        hint: "Cliquez sur W, puis appuyez quatre fois sur ← (ou clic sur le sol vide à x≈0).",
      },
      "compact-row-by-hand": {
        title: "Compacter la rangée de cellules à la main",
        prompt:
          "Glissez B à x=5 et C à x=10 pour que les deux écarts (A–B et B–C) soient exactement min_gap. A et W restent intacts — l'envergure est mesurée sur TOUS les objets, donc avec W encore à x 4–16 la largeur est 16, pas 14.",
        hint: "B : ← trois fois. C : ← six fois. Regardez le compteur d'envergure : il n'atteint 14 que lorsque W a glissé aussi.",
      },
      "full-pass-by-hand": {
        title: "Reconstruire toute la passe à la main",
        prompt:
          "Construisez vous-même le résultat complet de la passe : A reste à x 0–4, B glisse à x 5–9, C à x 10–14, et le fil W à x 0–12. L'envergure chute de 20 → 14, chaque écart est exactement min_gap, Y ne bouge jamais, et la disposition reste légale.",
        hint: "B ←3, C ←6, W ←4. Le compteur d'envergure ne descend à 14 que lorsque le fil a glissé aussi.",
      },
      "run-compact-x": {
        title: "Lancer la passe",
        prompt:
          "Appuyez sur Run Compact X sur le départ intact, puis Vérifier : envergure avant 20, après 14, improved true, 10 contraintes. Ne modifiez rien après le lancement — une modification l'annule.",
        hint: "Commencer, appuyez une fois sur Run Compact X, puis Vérifier sans rien toucher.",
      },
      "run-twice-no-gain": {
        title: "Une deuxième passe ne change rien",
        prompt:
          "Lancez Compact X deux fois. La deuxième passe part de la disposition compactée : avant 14, après 14, improved false — improved est STRICT (après < avant), donc une passe qui ne change rien rapporte false.",
        hint: "Appuyez deux fois sur Run Compact X, puis Vérifier.",
      },
      "pin-and-build": {
        title: "Épingler A, puis construire",
        prompt:
          "Épinglez A (il reste à x 0–4 dans la passe ; les objets épinglés ne peuvent pas être déplacés et sont dessinés en zones interdites hachurées), puis construisez le reste à la main : B à x 5–9, C à x 10–14, W à x 0–12.",
        hint: "Sélectionnez A et appuyez sur Épingler A, puis glissez B ←3, C ←6, W ←4. Essayez de déplacer A épinglé — le lab refuse.",
      },
      "touching-by-hand": {
        title: "Les cellules qui se touchent sont écartées",
        prompt:
          "Ce départ est ILLÉGAL : A (x 0–4) et B (x 4–8) se touchent, écart 0. Glissez B vers la droite jusqu'à ce que l'écart soit exactement min_gap : B atterrit à x 5–9, la disposition devient légale — mais l'envergure AUGMENTE 8 → 9.",
        hint: "Sélectionnez B et appuyez une fois sur →.",
      },
      "run-touching": {
        title: "Lancer la passe sur des cellules qui se touchent",
        prompt:
          "Appuyez sur Run Compact X sur le départ touching : la passe pousse B à x 5–9, l'envergure augmente de 8 → 9, improved est false (strict), et la disposition devient légale.",
        hint: "Commencer, appuyez une fois sur Run Compact X, puis Vérifier.",
      },
    },
  },

  zh: {
    starterButton: "重置工作区",
    idlePrompt:
      "选择一个挑战并点击 <strong>开始</strong>。沿 X 轴自行滑动对象，然后 <strong>检查</strong>。在您自己构建之前没有任何挑战会通过：加载时、开始时、从预设或学习揭示进入时，都不会有挑战通过。",
    starterNote:
      "<p><strong>您的任务：</strong>在实验 2 的小芯片上重建一维 X 轴压实过程 —— 芯片 {chipW}×{chipH}，min_gap {minGap}，单元 A/B/C 和导线 W。选择一个对象沿 X 轴滑动（点击空白地面或使用箭头），固定对象使其保持不动，或使用 <em>Run Compact X</em> 运行过程。挑战检查<em>您</em>的布局 —— 起始状态、预设、方法按钮和学习揭示都已被标记，绝不算作您的构建。约束图（实验 4）和最长路径标签（实验 5）是先决条件，此处仅用一句话提及。</p>",
    panels: { layout: "布局（芯片视图）", metrics: "参考 / 指标" },
    metricText: "芯片 {chipW}×{chipH} · min_gap {minGap} · 跨度 {w}×{h}",
    buttons: {
      reset: "重置为起始状态",
      reveal: "揭示过程结果（学习）",
      runMethod: "Run Compact X",
      runMethodBlocked: "取消固定所有对象以运行过程",
      pin: "固定 {id}",
      unpin: "取消固定 {id}",
      pinnedSuffix: "（已固定）",
      arrows: { left: "←", right: "→", up: "↑", down: "↓" },
    },
    view: {
      yours: "视图：您的布局",
      revealed: "视图：过程结果（学习）—— 重置工作区以清除",
      method: "视图：方法结果（Compact X）",
      dirty: "视图：已使用学习视图 —— 重置工作区以清除",
    },
    metrics: {
      selected: "已选择：{selected}",
      span: "跨度（bbox 覆盖所有对象）：{w} × {h} —— 起始 {sw} × {sh}",
      improved: "improved：{improved}（严格：跨度 < 起始跨度）",
      gaps: "当前间隙：{pairs}",
      gapPair: "{a}–{b} {v}",
      gapNone: "（无间隙对）",
      yUntouched: "Y 轴未触动：{y}",
      legal: "合法（min_gap {minGap}，相等通过）：{legal}",
      lastRun: "最后一次 Compact X 运行：{txt}",
      lastRunNone: "最后一次 Compact X 运行：尚无",
      lastRunTxt: "之前 {b} → 之后 {a} · improved {i} · 约束 {c}",
      moved: "您移动的：{touched}",
      movedNone: "（尚无）",
      chip: "芯片 {chipW}×{chipH} · min_gap {minGap} · 实例：{mode}",
      modeNames: { tiny_compact: "tiny_compact（标准）", touching: "touching（间隙 0）" },
      tip: "提示：点击对象以选择 · 点击空白地面沿 X 轴滑动它 · 箭头微调 1 · 固定使对象保持不动",
    },
    widgets: {
      tradeoff: {
        title: "min_gap 权衡 —— 如果最小间隙是 g 会怎样？（在起始状态上运行过程）",
        slider: "min_gap g",
        quick1: "g=1",
        quick3: "g=3",
        starter: "起始跨度：{before}",
        passLine: "g={g} 时运行过程：跨度 {after}（增益 {gain}）· 之后的间隙：{gaps}",
        winnerPass: "胜出：过程 —— {after} < {before}",
        winnerStarter: "胜出：起始状态 —— {before} < {after}（过程会使布局变大）",
        tie: "平局 —— {after} = {before}：过程没有改变任何内容",
      },
      trace: {
        title: "起始状态上的过程跟踪（图 → 标签 → 重写）",
        note: "构建图是实验 4，最长路径标签是实验 5 —— 此处仅用一句话提及；这个表展示过程的重写步骤（实验 6）。",
        colObj: "对象",
        colKind: "类型",
        colBefore: "之前 x",
        colLabel: "应用的标签（L / R）",
        colAfter: "之后 x",
        colDelta: "Δx",
        footer: "跨度 {before} → {after} · improved {improved} · 约束 {c}",
        wireKind: "导线",
        cellKind: "单元",
      },
      replay: {
        title: "Compact-X 重放步进器（一次一个对象）",
        prev: "← 上一个",
        next: "下一个 →",
        replay: "重放",
        step0: "步骤 0/{n}：起始状态 —— 跨度 {span}",
        step: "步骤 {k}/{n}：{id} 滑动 x {from}→{to} —— 跨度 {span}",
      },
      rules: {
        title: "规则检查清单（实时，当前布局）",
        BOUNDS: "边界",
        OVERLAP: "重叠",
        MIN_GAP: "最小间隙",
        Y_UNTOUCHED: "Y 未触动",
        ok: "成立",
        bad: "破坏",
      },
      zone: { tag: "已固定" },
      gaps: {
        title: "间隙缩小叠加层（实时）",
        pair: "{a}–{b} 间隙 {v}",
        ok: "在 min_gap 处",
        bad: "低于 min_gap",
        over: "高于 min_gap",
      },
    },
    challenges: {
      "first-slide": {
        title: "将 B 滑动到恰好 min_gap",
        prompt:
          "选择 B 并沿 X 轴向左滑动，直到 A–B 间隙恰好为 min_gap（1）：B 从 x=8 开始，A 在 x=4 结束，所以 B 必须落在 x=5。A、C 和 W 保持不动，布局保持合法。",
        hint: "点击 B，然后点击 A 右侧的空白地面（x≈5），或按 ← 三次。",
      },
      "wire-slides": {
        title: "导线也会滑动",
        prompt:
          "在纯 X 轴过程中，导线 W 被保留在 x 图中，所以它也会滑动：手动将 W 从 x 4–16 移到 x 0–12，同时让 A、B 和 C 保持不动。导线豁免合法性检查，所以布局保持合法。",
        hint: "点击 W，然后按 ← 四次（或点击 x≈0 处的空白地面）。",
      },
      "compact-row-by-hand": {
        title: "手动压实单元行",
        prompt:
          "将 B 滑到 x=5，将 C 滑到 x=10，使两个间隙（A–B 和 B–C）都恰好为 min_gap。A 和 W 保持不动 —— 跨度是对所有对象测量的，因此当 W 仍在 x 4–16 时宽度为 16，不是 14。",
        hint: "B：按 ← 三次。C：按 ← 六次。观看跨度计数器：只有当 W 也滑动后它才达到 14。",
      },
      "full-pass-by-hand": {
        title: "手动重建整个过程",
        prompt:
          "自行构建完整的过程结果：A 保持在 x 0–4，B 滑到 x 5–9，C 到 x 10–14，导线 W 到 x 0–12。跨度从 20 → 14 下降，每个间隙都恰好为 min_gap，Y 轴从不移动，布局保持合法。",
        hint: "B ←3，C ←6，W ←4。跨度计数器只有在导线也滑动后才降到 14。",
      },
      "run-compact-x": {
        title: "运行过程",
        prompt:
          "在未触动的起始状态上按下 Run Compact X，然后检查：之前跨度 20，之后跨度 14，improved true，10 个约束。运行后不要编辑 —— 编辑会取消它。",
        hint: "开始，按下 Run Compact X 一次，然后检查而不触碰任何内容。",
      },
      "run-twice-no-gain": {
        title: "第二次过程没有任何改变",
        prompt:
          "运行两次 Run Compact X。第二次运行从压实后的布局开始：之前 14，之后 14，improved false —— improved 是严格的（after < before），所以没有任何改变的过程报告 false。",
        hint: "按两次 Run Compact X，然后检查。",
      },
      "pin-and-build": {
        title: "固定 A，然后构建",
        prompt:
          "固定 A（它在过程中保持在 x 0–4；固定的对象无法移动，并绘制为带斜线的禁止区域），然后手动构建其余部分：B 到 x 5–9，C 到 x 10–14，W 到 x 0–12。",
        hint: "选择 A 并按固定 A，然后滑动 B ←3、C ←6、W ←4。尝试在固定时移动 A —— 实验会拒绝。",
      },
      "touching-by-hand": {
        title: "接触的单元被推开",
        prompt:
          "这个起始状态是 ILLEGAL：A（x 0–4）和 B（x 4–8）接触，间隙 0。向右滑动 B 直到间隙恰好为 min_gap：B 落在 x 5–9，布局变为合法 —— 但跨度增长 8 → 9。",
        hint: "选择 B 并按 → 一次。",
      },
      "run-touching": {
        title: "在接触的单元上运行过程",
        prompt:
          "在接触型起始状态上按下 Run Compact X：过程将 B 推到 x 5–9，跨度增长 8 → 9，improved false（严格），布局变为合法。",
        hint: "开始，按下 Run Compact X 一次，然后检查。",
      },
    },
  },
};
