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
| ② | `02_vue_encart.md` — libellés gatés, lecture tirée de l'état peint, banc `-Z ciel`, §F5, clôture | **FAIT** 2026-12-11 (golden `bce813af…` intact, build vert) |

## Mesures / verdicts
- ① : `sim/ciel.py` `LECTURE_PALIER = 3` + `CielSemaine.lisible` ; pont `ciel.lisible`, version **0.6.29**
  (attendus de version bumpés dans `tests/simserver/{voix,conteneurs,structures,delta}.py`).
  `tests.test_ciel_compose` vert (nouveau `test_lisible_gate_par_palier` : paliers 0-4, signe du composé
  présent partout, nom au 4). Aucune suite simserver ne teste le bloc `ciel` → pas de test pont ajouté.
  `signe_compose` NON vidé sous le palier (liseré rouge). Golden `bce813af…` inchangé.

- ② : `SkyVignette` expose `Lecture` (nom tiré des crans de la DERNIÈRE image peinte, vide avant) +
  événement `Repeinte` ; bornes `PicHalo` 0,45 / `FinHalo` 0,72 nommées et partagées dessin ↔ mots
  (`DemiHalo` 0,27 gardé en littéral : 0,72f−0,45f tombe un ulp à côté → image changée). `SkyPanel` lit
  `lisible` (absente → muet), texte = composé médian sinon `Lecture`, relu à chaque repeinte ; `SkyRead`
  supprimé. Banc `-Z ciel` : lecture ambre sous chaque vignette, les 7 états couvrent les 5 noms
  (planche `planche/encart_muet.png`, image 200 du banc, transitions finies ; encart réel muet).
  LDC : SkyVignette 170, SkyPanel 103, BancCiel 48.
- Notes : (1) « ciel couvert » (neb 0,625) montre encore un halo pâle — voulu par les seuils (le halo
  s'éteint à 0,72) ; à juger au F5. (2) Le défilé F12 ne passe pas `lisible` → plus de ligne de lecture
  pendant le défilé (seul le nom « jardin vivant · … » reste) ; non touché (hors périmètre).

## F5 (Nico)
1. Partie neuve, après la lettre du ciel (palier 1-2) : **aucun texte** sous l'encart, même quand un
   composé approche.
2. Le plomb et le liseré rouge qui bat sont toujours là quand un composé approche.
3. **P** (debug, palier 3 météo) : la ligne de lecture apparaît et nomme ce que montre l'image
   (ciel nu → « grand ciel bleu », soleil plein + nuages → « beau, quelques nuages », halo → « ciel
   voilé », gris → « ciel couvert », très chargé → « ciel bas et lourd »).
4. Changement de semaine : le texte change EN MÊME TEMPS que l'image (glissement), pas avant.
5. Ciel nu et ciel avec nuages portent bien deux noms différents.
6. Clic sur l'encart → onglet replié : le texte est masqué ; re-clic → il revient.
7. Palier 4 : le nom du composé (ligne ambre) apparaît sous la lecture quand il approche.

## REPRISE
Sprint **CLOS côté code** (①②), **F5 attendu** (§F5 ci-dessus). Entrée `journal/` + pointeur
`journal.md` laissés à l'orchestrateur.
