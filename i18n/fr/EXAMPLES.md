# Exemples — compactage 1-D (passe X)

Piste A (implémentation). L'instance canonique est `examples/tiny_compact.json` (puce 24×10, min_gap 1, cellules
A(0,2)-(4,5) B(8,2)-(12,5) C(16,1)-(20,6) + fil W(4,7)-(16,7) sur M1). La clé de réponse est
`examples/compact_1d_check.py` ; **chaque nombre ci-dessous a été imprimé par ce vérificateur**
(`python3 examples/compact_1d_check.py --show`, `--json`). Lancez-le depuis ce dossier de module ; il n'a besoin que de
la bibliothèque standard Python (`--vs-node` nécessite aussi `node`). La passe est **entièrement déterministe** — aucun
PRNG nulle part — donc Python et JavaScript sont d'accord bit pour bit sur chaque instance et sonde (`--vs-node` exécute
`examples/compact_node.mjs`, un portage JS fidèle des règles écrites, et compare en profondeur les deux sorties).

Périmètre (limite du Lab 06, X uniquement) : la passe de compactage 1-D sur l'**axe X dans son ensemble** — construire
graphe → positions de plus long chemin → **réécrire les vraies coordonnées X** → envergure avant/après → drapeau
`improved` → écarts à exactement min_gap → Y intact → légalité préservée. La construction du graphe (Lab 04) et la
relaxation de plus long chemin (Lab 05) sont des prérequis, référencés en une phrase chacun, non réenseignés ici.

## Objectif

Exécutez une passe de compactage X sur une disposition et rapportez ce qui a changé : la largeur chute **20 → 14** sur
l'instance canonique, les écarts A–B et B–C rétrécissent **4 → exactement min_gap 1**, chaque coordonnée Y reste
intacte, le fil W glisse en X mais reste exempté de légalité, et le résultat est toujours légal.

## Définitions (les règles, écrites exactement — R1…R13 dans la docstring du vérificateur)

- **R1 bbox/span sur TOUS les objets** (cellules ET fils) : `width`/`height` = envergure de la bbox ; un fil de
  hauteur nulle compte pour une hauteur 1 dans `object_area` ; `whitespace` = chip_area − object_area. Canonique :
  width **20**, height **6**, bbox.y1 **7**, object_area **56**, whitespace **184**.
- **R2 nœuds du graphe** : `L_<id>`/`R_<id>` par objet sur x ; les fils sont conservés dans le graphe **uniquement**
  sur x.
- **R3 arêtes de taille** : une par objet `(hi, lo, size)`, taille convertie en int et bornée ≥ 1.
- **R4 arêtes d'écart** : uniquement entre paires dont les projections **se chevauchent strictement** sur l'axe
  orthogonal ; objets triés par lo (stable) ; au **premier** objet droit dont la projection se chevauche, émettre
  l'arête (les paires qui se touchent — `left.hi <= right.lo` — la reçoivent aussi), puis **break**
  (first-overlap-only, R13).
- **R5 ancre de puce** : `SRC_X` + arêtes de poids 0 depuis chaque nœud lo, **uniquement** lorsque la disposition a
  une puce.
- **R6 conversions int** : intervalles, tailles, poids sont tronqués par `int()` ; contrat d'instance : coordonnées
  entières.
- **R7 plus long chemin** : relaxation avec epsilon 1e-12, plafond `len(edges)+len(nodes)+1`, `SRC_*` forcé à 0 à la
  fin, les nœuds inaccessibles restent à 0 ; l'ordre des arêtes ne change pas le résultat.
- **R8 réécriture des coordonnées (la règle possédée, critique pour la parité)** : `int(round(pos))` — le round() de
  Python est **half-even** (0.5→0, 2.5→2, 4.5→4, −0.5→0, −2.5→−2), **pas** le `Math.round` de JS half-up. Seul
  l'axe choisi est réécrit ; la disposition d'entrée n'est jamais modifiée.
- **R9 envergure avant/après + improved** : envergure sur la bbox de TOUS les objets ; `improved` = **strict**
  `after < before` — l'égalité donne False, et une passe qui *agrandit* la disposition donne aussi False.
- **R10 écarts après la passe** : les paires contraintes atterrissent à **exactement** min_gap ; l'égalité est légale
  (R12). `gap_between(layout, a, b, axis)` = `max(0, max(b.lo − a.hi, a.lo − b.hi))`.
- **R11 Y intact** : une passe X pure ne modifie jamais y0/y1 ; le fil glisse en X mais reste exempté.
- **R12 is_legal** : par paires sur les rects non-fils ; illégal en cas de chevauchement (`dx==0 && dy==0`) ou
  `0 < gap < min_gap` sur un axe avec l'autre qui se touche ; **l'égalité à exactement min_gap passe** ; le
  quasi-échec diagonal (`0<dx<gap` ET `0<dy<gap`) n'est **pas** détecté (angle mort partagé, le Lab 03 possède la
  règle) ; gap par défaut = `layout["min_gap"]`.
- **R13 particularité du break first-overlap-only** : un objet gauche dont le premier voisin droit à projection
  chevauchante le chevauche sur l'axe n'émet aucune arête et saute les candidats suivants — sur de telles entrées la
  passe peut produire des dispositions **illegal** dans les deux jumeaux (sonde `quirk_b`). Conservé identique dans
  les deux jumeaux ; le Lab 04 possède la construction du graphe ; les instances du vérificateur évitent de telles
  entrées.

## API (ce que `--impl` cherche)

`data`/`layout` est le dict d'instance chargé depuis un fichier `examples/*.json`. Mêmes signatures que
`common/solvers.py` lorsqu'elles existent. Les fonctions que vous n'avez pas encore écrites sont rapportées comme
SKIP ; ne modifiez jamais la disposition qui vous est donnée (`compact_1d` et `apply_axis_positions` travaillent sur
une copie). Votre `compact_1d` peut importer les prérequis `build_constraint_graph` / `longest_path_compact` depuis
`common/solvers.py` (Labs 04/05) — le vérificateur met `common/` sur `sys.path` lorsqu'il existe.

```python
def layout_stats(data)                        -> {"bbox", "width", "height", "chip_width",
                                                  "chip_height", "object_area", "whitespace",
                                                  "object_count"}          # R1: ALL objects
def apply_axis_positions(layout, axis, pos)    -> NEW layout dict           # R8: half-even rewrite
def compact_1d(layout, axis="x")              -> {"layout", "axis", "graph", "positions",
                                                  "constraint_count", "before_span",
                                                  "after_span", "improved"}  # the whole pass
def gap_between(layout, a_id, b_id, axis="x")  -> int                       # R10
def is_legal(layout, min_gap=None)            -> bool                      # R12
```

## Pseudocode

```text
INPUT:  layout (chip, min_gap, objects), axis = "x"
before  = layout_stats(layout)                     # R1: bbox over ALL objects
graph   = build_constraint_graph(layout, "x")      # R2-R5 (Lab 04 prerequisite)
pos     = longest_path_compact(graph)              # R7 (Lab 05 prerequisite)
after   = apply_axis_positions(layout, "x", pos)   # R8: int(round()) HALF-EVEN, X only (R11)
stats   = layout_stats(after)
OUTPUT: before_span = before.width, after_span = stats.width,
        improved = after_span < before_span STRICT (R9),
        gaps of constrained pairs = exactly min_gap (R10), is_legal(after) (R12)
```

## Référence 1 — l'instance canonique (`examples/tiny_compact.json`)

| quantité | valeur | pourquoi c'est important |
|---|---|---|
| Stats R1 | bbox {x0 0, y0 1, x1 20, y1 7}, width **20**, height **6**, object_area **56**, whitespace **184**, count **4** | la bbox couvre TOUS les objets — le fil fixe y1 = 7 |
| Graphe x R2–R5 | **9 nœuds**, **10 arêtes** = 4 taille + 2 écart + 4 ancre | `GOLDENS.xConstraintMin = 8` en amont est obsolète ; le vrai compte est 10 |
| Arêtes ordonnées | `[R_A,L_A,4] [R_B,L_B,4] [R_C,L_C,4] [R_W,L_W,12]` · `[L_B,R_A,1] [L_C,R_B,1]` · `[L_A,SRC_X,0] [L_B,SRC_X,0] [L_C,SRC_X,0] [L_W,SRC_X,0]` | le fil W a une arête de taille (12) et une ancre ; W ne se projette sur aucune cellule → pas d'arête d'écart pour W |
| Plus long chemin x R7 | `L_A=0 R_A=4 L_B=5 R_B=9 L_C=10 R_C=14 L_W=0 R_W=12 SRC_X=0` | étiquettes sur les nœuds du graphe (Lab 05) |
| Passe R9 | before_span **20** → after_span **14**, improved **true**, constraint_count **10** | la référence possédée |
| Coordonnées après R8 | A(0,2)-(4,5) · B(5,2)-(9,5) · C(10,1)-(14,6) · W(0,7)-(12,7) | la géométrie bouge réellement (les étiquettes du Lab 05 ne bougeaient pas) |
| Écarts R10 | A–B **4 → 1**, B–C **4 → 1** | exactement min_gap, pas moins |
| Y intact R11 | **true** — chaque y0/y1 inchangé ; W glisse x 4→0, 16→12 | le point de passation au Lab 07 |
| Légalité R12 | avant **true**, après **true** | l'égalité à min_gap passe |

## Référence 2 — cinq petites instances qui inversent chacune un résultat

| fichier | ce qui change | l'inversion (toutes depuis le vérificateur) |
|---|---|---|
| `examples/already_compact.json` | l'instance canonique **après** sa passe (écarts déjà à min_gap) | envergure **14 → 14**, improved **false** (`<` strict, R9) ; les écarts restent 1 → 1 ; même graphe à 10 arêtes |
| `examples/touching.json` | A(0,0)-(4,4) et B(4,0)-(8,4) se **touchent** (gap 0) | les paires qui se touchent reçoivent quand même l'arête d'écart (R4) : 5 arêtes ; la passe pousse B 4→5, gap **0 → 1**, envergure **croît 8 → 9**, improved **false** ; la légalité bascule **illegal → legal** (se toucher est `dx==0 && dy==0`) |
| `examples/no_wire.json` | les cellules canoniques **sans** le fil W | la passe X donne encore **20 → 14** improved true, mais la hauteur bascule **6 → 5**, object_area **56 → 44**, whitespace **184 → 196**, graphe **10 → 8 arêtes** (R1 : la bbox inclut les fils) |
| `examples/min_gap3.json` | l'instance canonique avec **min_gap 3** | les arêtes d'écart portent un poids **3** ; les écarts **4 → 3** ; after_span **18** (4+3+4+3+4), pas 14 — la largeur compactée est dérivée du JSON, pas d'une constante |
| `examples/two_rows.json` | quatre cellules en **deux rangées y qui ne se chevauchent pas** (y 0–3 et y 5–8) | arêtes d'écart uniquement dans les rangées (A→B, C→D), **aucune arête inter-rangées** (R4 chevauchement strict de projection) ; chaque rangée se compacte indépendamment jusqu'à x 0..9 ; envergure **16 → 9** |

Exécutez l'un d'eux avec `python3 examples/compact_1d_check.py --instance examples/touching.json --show`.

## Sondes (règles figées par le vérificateur)

- **Arrondi R8** : `int(round(v))` pour `[0.5, 1.5, 2.5, 3.5, 4.5, 10.5, −0.5, −2.5]` →
  **[0, 2, 2, 4, 4, 10, 0, −2]** (half-even). Positions fournies à la main `{L_A: 0.5, R_A: 2.5, L_B: 3.5,
  R_B: 4.5}` → A x**[0, 2]**, B x**[4, 4]** — half-up donnerait A[1,3], B[4,5].
- **Particularité R13 quirk_b** : P(0,0)-(10,4), Q(5,0)-(8,4), R(12,0)-(14,4) → la seule arête d'écart est
  **`[L_R, R_Q, 1]`** (7 arêtes au total) ; après la passe Q(0,0)-(3,4) se trouve **à l'intérieur** de P(0,0)-(10,4) :
  envergure 14 → 10, improved **true**, is_legal **false** — dans les deux jumeaux. Particularité partagée
  documentée ; non utilisée comme instance.
- **is_legal R12** (gap = 2 explicite) : overlap **F**, x_eq_gap **T** (l'égalité passe),
  x_below_gap **F**, y_below_gap **F**, diagonal_near_miss **T** (angle mort : non détecté),
  diagonal_eq_gap **T**, touching_x **F** (`dx==0 && dy==0`), wire_overlap_exempt **T**.
- **R7 e4** : graphe `{nodes: [SRC_X, A, Z], edges: [[A, SRC_X, 0], [SRC_X, A, 5]]}` →
  **{A: 25, SRC_X: 0, Z: 0}** — le plafond `len(edges)+len(nodes)+1 = 6` laisse A monter à 25, la source est
  ramenée à 0, le nœud inaccessible reste à 0. Des listes d'arêtes inversées donnent des positions identiques.
- **Entrée inversée** : des objets en ordre de fichier inverse donnent un résultat de passe identique (tri stable R4).

## À essayer

```bash
python3 examples/compact_1d_check.py                     # all PASS (every examples/*.json)
python3 examples/compact_1d_check.py --show              # the rules R1–R13 and every table above
python3 examples/compact_1d_check.py --instance examples/touching.json --show
python3 examples/compact_1d_check.py --impl my_compact.py   # YOUR functions (SKIP for missing ones)
python3 examples/compact_1d_check.py --impl examples/wrong/round_half_up.py        # FAILs on purpose (R8)
python3 examples/compact_1d_check.py --impl examples/wrong/cells_only_bbox.py      # FAILs on purpose (R1)
python3 examples/compact_1d_check.py --impl examples/wrong/improved_nonstrict.py   # FAILs on purpose (R9)
python3 examples/compact_1d_check.py --impl examples/wrong/gap_equality_illegal.py # FAILs on purpose (R12)
python3 examples/compact_1d_check.py --vs-node           # JS and Python agree bit-for-bit
python3 examples/compact_1d_check.py --json > lesson.json  # the replay file for the animated lessons
```

Les quatre ports `examples/wrong/*.py` cassent chacun exactement une règle écrite et doivent ÉCHOUER sur exactement
les contrôles de cette règle : `round_half_up.py` échoue uniquement sur la sonde R8 fournie à la main (obtenu
`{'A': [1, 3], 'B': [4, 5]}`) ; `cells_only_bbox.py` échoue les stats R1 sur les trois instances avec fil
(height 5 vs 6) ; `improved_nonstrict.py` échoue le contrôle R9 improved sur `already_compact` (True vs False) ;
`gap_equality_illegal.py` échoue les contrôles R12 `is_legal(after)` sur les six instances plus la sonde `x_eq_gap`
(l'égalité à min_gap doit passer).

## Invites de départ (demandez pourquoi)

1. Exécutez la passe sur `examples/tiny_compact.json` et affichez la liste ordonnée des arêtes. Pourquoi le fil W a-t-il
   une arête de taille et une arête d'ancre mais pas d'arête d'écart (R2/R4) ?
2. Pourquoi after_span **14** et non 12 (trois cellules de largeur 4 empilées sans écart) ? Quelles arêtes obligent les
   écarts à rester à min_gap (R4/R7) ?
3. Sur `examples/already_compact.json` la passe ne change rien (14 → 14). Pourquoi `improved` est **false** et non
   true (R9 strict) ?
4. Sur `examples/touching.json` l'envergure **croît** 8 → 9. Pourquoi une passe de « compactage » élargit-elle la
   disposition, et pourquoi la légalité bascule-t-elle illegal → legal (arête touching R4, R12 `dx==0 && dy==0`) ?
5. Sur `examples/no_wire.json` le résultat X est inchangé (20 → 14) mais la hauteur bascule 6 → 5. Pourquoi retirer un
   fil change-t-il la hauteur mesurée (R1 bbox sur TOUS les objets) ?
6. Sur `examples/min_gap3.json` l'after_span est **18**, pas 14. D'où vient la largeur compactée — une constante ou le
   JSON (poids d'écart R4, R9) ?
7. Sur `examples/two_rows.json` l'envergure chute 16 → 9. Pourquoi n'y a-t-il pas d'arête d'écart entre les deux
   rangées (R4 chevauchement strict de projection), et que se passerait-il si les rangées se chevauchaient en y d'une
   unité ?
8. Fournissez à la main les positions `{L_A: 0.5, R_A: 2.5}` à votre `apply_axis_positions`. Pourquoi A atterrit-il sur
   x[0, 2] et non x[1, 3] (R8 half-even vs half-up) ? Quand la différence compte-t-elle de bout en bout ?
9. Écrivez une phrase : pourquoi une passe X pure laisse-t-elle Y intact, et que fait le Lab 07 à ce sujet ?

## Artefacts attendus

- Un fichier avec les cinq fonctions API et un passage `--impl` propre (aucun FAIL)
- Les tables de référence pour `examples/tiny_compact.json` plus une instance d'inversion de votre choix
- Une phrase chacune pour les invites 3, 4, 8 et 9
