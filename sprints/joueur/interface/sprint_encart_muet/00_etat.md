# Sprint ENCART MUET (D151) — état partagé

Conception FIGÉE le 2026-12-11 : `docs/joueur/interface/conception_encart_muet.md` (décisions E1-E6).
Source : D151 (a)(b), rattaché à D54 (a). Golden **`bce813af…` intact à tous les tronçons**. Pas de DeepSeek.

## Décisions clés (Nico, 2026-12-11)
- Paliers 1-2 `météo` : **aucun texte** sous l'encart (ni lecture du fond, ni libellé du composé).
  Le préavis du composé reste visible pour tous : plomb + liseré rouge.
- Palier 3 : la ligne de lecture revient ; palier 4 : nom du composé (inchangé).
- Gate CÔTÉ MOTEUR : `ciel.lisible` (palier ≥ `LECTURE_PALIER` 3), pont 0.6.29.
- Au palier 3, le texte se déduit de l'état PEINT de la vignette (crans lissés), 5 noms aux seuils
  mêmes du dessin : grand ciel bleu / beau, quelques nuages / ciel voilé / ciel couvert / ciel bas et lourd.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — `LECTURE_PALIER`, `CielSemaine.lisible`, `ciel.lisible` au pont 0.6.29, tests | **FAIT** 2026-12-11 (golden `bce813af…` intact) |
| ② | `02_vue_encart.md` — libellés gatés, lecture tirée de l'état peint, banc `-Z ciel`, §F5, clôture | à faire |

## Mesures / verdicts
- ① : `sim/ciel.py` `LECTURE_PALIER = 3` + `CielSemaine.lisible` ; pont `ciel.lisible`, version **0.6.29**
  (attendus de version bumpés dans `tests/simserver/{voix,conteneurs,structures,delta}.py`).
  `tests.test_ciel_compose` vert (nouveau `test_lisible_gate_par_palier` : paliers 0-4, signe du composé
  présent partout, nom au 4). Aucune suite simserver ne teste le bloc `ciel` → pas de test pont ajouté.
  `signe_compose` NON vidé sous le palier (liseré rouge). Golden `bce813af…` inchangé.

## REPRISE
① FAIT (non commité au moment de l'écriture). Prochain : ② `02_vue_encart.md`. Après ② : F5 de Nico (checklist §F5 écrite par ②).
