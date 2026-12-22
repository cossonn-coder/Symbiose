# Sprint BROUETTE — état partagé

Série ATELIER & EAU (D153), sprint **④/9**. Conception FIGÉE le 2026-12-16 :
`docs/joueur/outils/conception_atelier_eau.md` §5. Golden **intact** attendu. Pas de DeepSeek.

## Décisions (2026-12-16)
- Brouette construite à l'Atelier bâti (fagots + Vigueur, roue en bois). Elle se **pose** (pas portée) ;
  près du joueur (même tuile que le dernier geste) ou en main → capacité d'inventaire **+3**.
- Reliquat D149 : le **broyeur** se pousse → 2 places d'inventaire, transportable seulement avec la brouette.
- Transport : brassée de glanage (bois, litière) ×2, cumulable avec le panier.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — recette, objet, capacité, broyeur, glanage, pont | **FAIT** (2026-12-22) |
| ② | `02_vue.md` — brouette en splats (au sol, chargée), inventaire, banc, §F5 | à faire |

## §① — fait (2026-12-22)
- `sim/brouette.py` (neuf, 56 LDC) : `sert`, `bonus_capacite`, `facteur_glanage`, `trop_lourd`, `a_portee`, `suivre`.
- `sim/outils.py` : entrée `brouette` (pièce `manche` = brancards) ; clés neuves `places`, `pousse` (broyeur), `suit`.
- `sim/outils_objets.py` : `encombrement`, `place_pour` ; `saisir` / `poser` / `ranger` / `ramasser_pour` adaptés.
- `sim/atelier_construire.py` : recette ; `sim/catalogue.py` : colis du broyeur ; `sim/actions/paillage.py` : brassée.
- Tests : `tests/test_brouette.py` 42/42. Golden `bce813af…` inchangé. Pont **0.6.47**. Aucun C# touché.
  Suites outils / appentis / atelier / abri / établi / mains / catalogue vertes, `test_sim_server` 414/414 ;
  `tests.bancs.test_acces_gestes` 64/65, même résultat sur HEAD (échec antérieur au tronçon).
- Snapshot HEAD vs après (`full`, seed 42, 5 semaines) : identique hors version, `perf`, `outils[*].places` et
  `appentis.bois_brouette`.

### Choix « suit » (et non « posée près »)
Lieu `suit` : on la prend, elle accompagne (posée au point du dernier geste), on la pose ou la range. État explicite :
la capacité ne change que si le joueur le décide, pas parce qu'un clic tombe dans la tuile voisine, les bras pleins.
Conséquence : posée au jardin sans qu'on la reprenne, elle n'aide pas, même dans la tuile où l'on travaille.

### Contrat de pont (pour ②)
- `construire {recette: "brouette", lot?}` : `lot` = fagot des brancards (droit, ≥ 3 cm, ≥ 80 cm, masse ≥ 1) ; reste pris
  dans les autres fagots, osier exclu ; 15 Vigueur ; naît au lieu `atelier`. `q` / `sur` sans effet (pas de mini-jeu).
  Refus : « il te faudrait un atelier », « tu as déjà une brouette », « pas assez de bois à l'appentis, dont un fagot
  droit et gros pour les brancards », « trop las pour monter une brouette ».
- `player.appentis.bois_brouette` (booléen : le bois y est) ; `fagots[*].recettes` peut contenir `"brouette"`.
- `player.outils[]` id `brouette` : `lieu` ∈ `suit` | `jardin` | `abri` | `atelier` ; en `suit`, `x_cm`/`y_cm` = point
  MONDE du dernier geste (**null** si elle sort d'un abri et qu'aucun geste n'a suivi) ; à décaler côté vue pour ne pas
  couvrir la plante. `etat` : `neuf` | `manche_use` | `manche_casse` (= brancards ; cassés → plus aucun effet).
- `player.outils[*].places` : 2 pour le broyeur, 1 sinon. Cases occupées = somme des `places` des outils `main`/`porte`
  (la brouette n'en prend pas). `capacite_outils` : 2, +1 panier, +3 brouette.
- « Chargée » = au moins un outil porté pendant qu'elle suit (à lire dans `outils`, pas de clé dédiée).
- `saisir_outil {brouette}` → « la brouette te suit » (`en_main` inchangé, 0 Vigueur). `poser_outil` / `ranger_outil
  {brouette}` : refus « la brouette est chargée : pose ou range d'abord des outils » si le contenu ne tient pas sans elle
  ou si le broyeur est à bord.
- `saisir_outil {broyeur}` sans elle : refus « broyeur : trop lourd à porter, il te faudrait une brouette ».
- `action broyer` : permis si le broyeur est porté, OU à moins de 4 m du squelette (son point au jardin, ou le bord du
  bâtiment où il est rangé). Sinon, sans dépense : `result.refus` = `outil_trop_lourd` (sans brouette) ou `outil_absent`,
  + `outil_requis`.
- **À traiter en ②** : armer « broyer » envoie `saisir_outil` si le broyeur est rangé (`OutilAuChangementDeGeste`) →
  message « trop lourd » alors que le geste peut marcher à portée. La rangée d'inventaire compte encore 1 case par outil.
  La pièce de l'appentis dessine la place du broyeur, mais le moteur le range à l'abri ou à l'atelier (pré-existant, D185).

### Mesures
- Pont `full` seed 42, Atelier et fagot posés par script : construite → suivie (capacité 2 → 5) → colis du broyeur pris
  sur soi → broyé avec elle, broyé sur place, refusé au loin ; bois glané 1,0 sans, 1,91 avec [n=1 plot, qui n'avait
  que 1,91 de bois].
- Ligneux à portée du broyeur rangé : abri 2/14, appentis 3/14, atelier 1/14 [seed 42 seul, semaine 1, Atelier posé
  d'office en coin de tuile]. `PORTEE_CM` = 400 est un placeholder F5.
- Brancards de frêne laissés dehors : −0,028 en 4 semaines [n=1, seed 42].

### Écarts au kickoff
- « À portée » n'était pas défini : 4 m, bâtiments compris, sinon un broyeur acheté avant l'Atelier ne servirait à rien.
- Litière tendre NON doublée : `glaner` ramasse déjà toute celle du plot, la doubler créerait de la matière.
- Brancards : longueur et masse minimales ajoutées ; osier épargné (réservé aux paniers).
- Usure ajoutée au glanage (le kickoff dit « elle s'use » sans dire quand) ; la pluie agit aussi pendant qu'elle suit.
- L'automate ne déplace pas la brouette (il passe par les façades, pas par `cmd_action`).
- Pas de fiche d'encyclopédie (non demandée) : la brouette y est muette, à décider en ②.

## §REPRISE
① fait, prochain = ② `02_vue.md` (lire d'abord « Contrat de pont » ci-dessus).
`/sprint-auto sprint_brouette` — lire `CLAUDE.md`, ce fichier, puis le premier kickoff « à faire ».
Prérequis : sprints ①②③ de la série clos.
