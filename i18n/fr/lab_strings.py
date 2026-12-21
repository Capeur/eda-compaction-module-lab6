"""French text for the Lab 06 browser lab (1-D compaction, X pass), except the strings module.

Every word of the lab UI lives in platform/tools/compact-1d/compact-1d-strings.js, which carries en + fr + zh
blocks; the build patches its DEFAULT_LANG to "fr" for the French copy (after the tools/strings_shape.mjs
same-shape check).

What is left here are exact (file, English snippet, French text) replacements for the page of the lab
(index.html) and for the shared challenge chrome (assets/clustering-ui.js). If a snippet is no longer found
(the lab or the shared file changed in eda-learning), the build stops, so a half-translated lab is never published.

Paths are relative to docs/fr/. Challenge ids, CSS classes, cell names (A/B/C/W) and numbers stay as they are.
"Run Compact X", "min_gap", "improved", "tiny_compact", "touching" stay untranslated by design (they are the
method's and the instance's proper names, referenced as such in the French strings module).
Vocabulary: compactage (compaction), passe (pass), cellule (cell), fil (wire), écart (gap), envergure (span),
départ (starter), défi (challenge), épingler (pin), étiquette (label), graphe de contraintes (constraint graph).
The shared chrome buttons are Commencer / Vérifier / Recommencer — the French strings module references them
with the same words.
"""

LAB = "tools/compact-1d/"
UI = "assets/clustering-ui.js"
MODEL = "tools/compact-1d/compact-1d-lab-model.js"

STRINGS = [
    # ---------------- challenge levels (the model file renders them in the challenge menu) ----------------
    (MODEL, 'level: "Intro"', 'level: "Initiation"'),
    (MODEL, 'level: "Practice"', 'level: "Pratique"'),
    (MODEL, 'level: "Stretch"', 'level: "Approfondissement"'),

    # ---------------- page (index.html) ----------------
    (LAB + "index.html", '<html lang="en">', '<html lang="fr">'),
    (LAB + "index.html", "<title>1-D compaction (X pass) — EDA Algorithms Platform</title>",
     "<title>Compactage 1-D (passe X) — EDA Algorithms Platform</title>"),
    (LAB + "index.html", ">Skip to content<", ">Aller au contenu<"),
    (LAB + "index.html", '<div class="eyebrow">Interactive tool</div>', '<div class="eyebrow">Outil interactif</div>'),
    (LAB + "index.html", "<h1>1-D compaction (X pass)</h1>", "<h1>Compactage 1-D (passe X)</h1>"),
    (LAB + "index.html",
     "Rebuild the 1-D X compaction pass by hand: slide the cells and the wire along X until the span drops 20 → 14 while every gap stays at exactly min_gap — nine challenges, and nothing passes on load, from a preset or from the study reveal until you build it yourself.",
     "Reconstruisez la passe de compactage 1-D en X à la main : faites glisser les cellules et le fil le long de X jusqu'à ce que l'envergure passe de 20 → 14 tandis que chaque écart reste exactement au min_gap — neuf défis, et rien ne passe au chargement, depuis un préréglage ou depuis la révélation d'étude tant que vous ne l'avez pas construit vous-même."),

    # ---------------- shared challenge chrome (clustering-ui.js) ----------------
    (UI, 'statusText: "Idle"', 'statusText: "En attente"'),
    (UI, '"Challenge armed — act, then Check"', '"Défi lancé : agissez, puis Vérifier"'),
    (UI, '"Starter loaded (reference)"', '"Exemple de départ chargé (référence)"'),
    (UI, '"Load a challenge with Start"', '"Lancez un défi avec Commencer"'),
    (UI, '"PASS"', '"RÉUSSI"'),
    (UI, '"Not yet — try again or show hint"', '"Pas encore : réessayez ou affichez l\'indice"'),
    (UI, '"Load starter example"', '"Charger l\'exemple de départ"'),
    (UI, "<h2>Challenges</h2>", "<h2>Défis</h2>"),
    (UI, "${challenges.length} cleared</span>", "${challenges.length} réussis</span>"),
    (UI, '<label for="lab-chal-sel">Pick one</label>', '<label for="lab-chal-sel">Choisir</label>'),
    (UI, '"Pick a challenge and click <strong>Start</strong>. The starter example above stays available as a reference — reload it anytime."',
     '"Choisissez un défi et cliquez sur <strong>Commencer</strong>. L\'exemple de départ ci-dessus reste disponible comme référence : rechargez-le quand vous voulez."'),
    (UI, "<strong>Hint:</strong>", "<strong>Indice :</strong>"),
    (UI, 'state.challengeOn ? "Restart" : "Start"', 'state.challengeOn ? "Recommencer" : "Commencer"'),
    (UI, 'state.challengeHint ? "Hide hint" : "Show hint"', 'state.challengeHint ? "Masquer l\'indice" : "Afficher l\'indice"'),
    (UI, ">Check</button>", ">Vérifier</button>"),
    (UI, ">Next challenge</button>", ">Défi suivant</button>"),
    (UI, ">Stop checking</button>", ">Arrêter le défi</button>"),
    (UI, 'el("h2", { text: "Graph" })', 'el("h2", { text: "Disposition" })'),
    (UI, 'el("h2", { text: "Reference / metrics" })', 'el("h2", { text: "Référence / métriques" })'),
]
