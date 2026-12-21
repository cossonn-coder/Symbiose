# Sprint PERSPECTIVE DES INTÉRIEURS (D185, 2ᵉ des 4 sprints) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/joueur/outils/conception_abri_etabli.md` (§2, §3). Carnet des arbitrages
P1-P15 : `conception/carnet_phase_A.md`. **Préalable : `sprints/joueur/outils/sprint_abri_jardin/` CLOS** (lieu
`abri` au moteur et au pont). Suite : `sprint_interieur_atelier` puis `sprints/joueur/gestes/sprint_minijeux_atelier/`.
Golden `bce813af…` **intact à tous les tronçons**. Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Décisions clés
- **Perspective** : œil debout ~170 cm ; point de fuite au **tiers DROIT** (mur gauche plus visible) ; **douce**
  (fond ≈ 75 % de la largeur de l'ouverture). **Une caméra par pièce**, chaque objet **cuit à sa place**.
- Abri = outils (mur à crochets + silhouettes, râtelier, arrosoir, étagère, pierre) ; appentis = ressources
  (fagots, osier, bois mêlé, feuilles, billot + hache, broyeur).
- Acquis D166 réutilisés : `world/PieceInterieure.cs` (`IContenuPiece`), `visuals/InterieurSplats.cs`,
  `visuals/ToileInterieure.cs`, bulles/menus/silhouettes ; recettes `tools/splat/recettes/interieur*.js`
  (formes, meubles, stock) ; référence `sprints/rendu/splatting/sprint_interieur_appentis/00_etat.md`.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_camera_decor_abri.md` — caméra perspective commune + décor de l'abri | **FAIT** 2026-12-21 (golden intact, pas de C#) |
| ② | `02_outils_en_place.md` — outils (et pierre) cuits à leur place dans l'abri | **FAIT** 2026-12-21 (golden intact, pas de C#) |
| ③ | `03_appentis_ressources.md` — appentis recuit : décor + stock à leur place | **FAIT** 2026-12-21 (golden intact, pas de C#) |
| ④ | `04_vue_pieces.md` — tables de places abri + appentis, accès, banc, §F5 | à faire |

## §① — fait (2026-12-21)
- **Caméra** = `CAMERA` dans `recettes/interieur.js` (optique : `lib/perspective.js`, neuf). Repère cm : x = 0 milieu de la
  pièce, **y = 0 au sol, z = 0 au mur du fond**, z = 150 à la face ouverte. Œil (54,5 ; 170 ; 600), fuite **(320 ; 36) px**,
  pièce 300 × 150 cm, fond / ouverture = 450/600 = 0,75. Échelle **1,1 px/cm au fond**, 1,467 à l'ouverture : les 1,467 au
  fond de D166 mettent le pied du mur 249 px sous l'horizon (ni sol ni toit dans 270 px) → outils ~25 % plus petits qu'en D166.
- **Point de fuite décalé** : ink n'a PAS de décentrement (vérifié). Au lieu de la toile large recadrée (640 × 468, 2,3 × les
  pixels), la scène est **cisaillée** après `S.bake` = décentrement exact ; la toile ne couvre que la fenêtre utile.
  Vérifié : silhouette identique au pixel à une photo sans cisaillement (~1 % de splats voisins permutés [n=1 essai]).
- **`raw: true`** (saute la palette finale, inutile à la cuisson) : photo ~8 × plus rapide [VM, n=1 essai], `splatId`
  identique. Posé SEULEMENT en perspective ; `lib/iso.js` pourrait en profiter (abri du jardin : 162 min CPU [VM, n=1]),
  non touché ici : à vérifier à l'octet, hors périmètre.
- **`cuire.js`** : recette avec `perspective(variante)` → `{cam, fenetre, ancre}`. Deux aides dans `interieur.js` :
  `I.pleinCadre` (décor) et **`I.aSaPlace(ancreCm, centreCm, rayonCm)`** (objet : fenêtre autour de lui, attache = ancre
  projetée ; testée : identique au plein cadre, 0,8 s la photo [VM, n=1]). `codes.js` accepte une toile non carrée ; une
  recette ortho recuite (`interieur_bois_mele`) est identique à l'octet. Le palier 2,66 (`_x2_66`) n'est plus qu'une ÉTIQUETTE.
- **Ancres** : décor → `notes.ancre_px` = [240, 135] pour toutes les poses. Objets (②③) : écrire
  `notes.ancre_px = I.ancrePx(place)` (une par pose si les places diffèrent) ; la vue pose l'attache sur ce pixel.
- **Décor** `interieur_abri` (`assets/splats/interieur/`), poses dans l'ordre : mur → gauche → droite → toit → sol → outils →
  etagere → ratelier → (objets) → **cadre**. Couches `bois, plancher, meuble, metal` (`meuble` = teinte à part, plus de cas
  spécial côté vue). Boîte réutilisable par ③ et l'atelier : `recettes/interieur_boite.js` ; meubles D166 repris tels quels.
- **Places** (`notes.places_cm` [x, y, z] ; `notes.places_px`), source unique `PLACES` de `recettes/interieur_abri.js` :
  crochets y 122, z 8 : coupe_branches -92, scie -70, serpe -51, secateur -33, greffoir -17 · râtelier y 0, z 12 : pioche 50,
  beche 84, grelinette 121 (déplacés au ②) · arrosoir (-105, 0, 75) · étagère y 147,3, z 14 : pots -98, paniers -75, voile -52, tuteurs -30, pierre -5.
- **Temps** : 9 prises, **8,6 min CPU au total** [VM, n=1, charge 1-3] ; mur 3,8 min, toit 2,8 min, autres < 30 s (porte 30 min
  tenue). **Poids** : PNG 38 837 o + JSON 6 782 o. Cuire : `--liste | xargs -P 9 … --seulement {} --cache D`, puis assemblage ;
  `/usr/bin/time` n'existe pas sur la VM.
- **Planche** `planche/abri_decor.png` (`node tools/splat/controle_perspective.js interieur_abri SORTIE.png`) : pièce, puis
  places en croix rouges et fuite en bleu. Lue : mur gauche ~2 × plus large que le droit, plancher, rangs et chevrons fuient,
  croix sur les crochets. Les veines des surfaces fuyantes ont été retirées (elles brouillaient les lignes).
- **Écarts / à juger au F5** : (a) on regarde par la face de la porte, réduite à ses deux poteaux (sablière hors cadre) ;
  (b) **toit de théâtre** : il monte vers l'œil (184 → 215 cm) alors que dehors il descend vers la porte (220 → 185), sinon son
  dessous est invisible ; (c) plancher de bois (pas de terre battue) ; (d) panneaux cuits à part : aucune ombre d'un panneau
  ou d'un meuble sur l'autre.
- **Pour ②** : la pioche (~70 cm de tête) chevauchera un peu bêche et bord du râtelier, comme en D166. Pour ③ : la caméra vaut
  telle quelle ; `controle_perspective.js` a ses rampes par couche, à compléter (écorce, bout…).

## §② — fait (2026-12-21)
- **Familles** (`assets/splats/interieur/`, une planche + un manifeste chacune) :
  `interieur_abri_outil_<nom>` (coupe_branches, scie, serpe, secateur, greffoir, pioche, beche, grelinette, arrosoir) ;
  `interieur_abri_objets` (poses `panier`, `pots`, `voile`, `tuteurs`) ; `interieur_abri_pierre` (pose et couche `pierre`).
- **Poses et couches des outils = D166** : `tete_nette`/`tete_emoussee` (ou `tete`), `manche`/`moignon` ; `metal`, `bois`, `tranchant`,
  `poignee`. Ordre : manche|moignon PUIS tête. Rouille = teinte de `metal`. Le sécateur n'a pas de pose `manche` (comme en D166).
- **Ancres** : `notes.ancre_px` = [x, y] pour outils et pierre, mais **un dictionnaire pose → [x, y] pour `interieur_abri_objets`**.
  La vue pose l'attache sur ce pixel. Les mêmes valeurs sont dans `interieur_abri.notes.places_px` (clé `paniers` pour la pose `panier`).
- **Empilement** : décor → pots, panier, voile, tuteurs, pierre → outils du mur → pioche, bêche, grelinette → arrosoir → `cadre`.
- **Silhouettes** : vérifiées sur la planche (sécateur, pioche). Masque = toutes les couches de manche + tête à la même ancre, une
  seule teinte ; il se pose à la place de l'outil.
- **Plusieurs paniers** : `PlacesAppentis.cs` les répète décalés de 6 px ; un tel décalage en perspective n'a pas été essayé (à voir au ④).
- **Pour ③** : `require('./interieur_outil')(nom, { nom: 'appentis', places })` donne `interieur_appentis_outil_<nom>` (hache,
  broyeur). `I.deplacer(ctx.S, place)` pose à sa place toute forme D166 sculptée autour de l'origine (patron :
  `interieur_abri_objets.js`). `controle_perspective.composer(man, objets)` accepte les objets avant le cadre.
- **Écarts au ① / à D166** (planche lue) :
  (a) **râtelier déplacé et panneau recuit** (seule pose de `interieur_abri` recuite) : aux places du ①, la grelinette (manches écartés
  à ±29 cm au sol) entrait dans le mur droit et mordait la bêche ; elle a maintenant DEUX encoches, une par manche ;
  (b) **fûts à bouts plats** (en place seulement) : la panse de l'arrosoir était un tube à calottes, 10 cm sous le plancher et anse
  avalée ; la trémie du broyeur en profitera au ③ (non essayé) ;
  (c) **tuteurs en biais** (45° au lieu de 70°) et traits du voile grossis : illisibles sinon.
  Les recettes ortho touchées restent identiques à l'octet (recuits comparés : objets, arrosoir, scie, hache).
- **Temps** : les 11 familles = **1,8 min CPU, 17 s réelles** [VM, n=1, charge 2-3], assemblage compris ; râtelier ~6 s. Porte 30 min tenue.
  **Poids** : PNG 5 750 o + JSON 25 103 o au total.
- **Planche** `planche/abri_outils.png` (`node tools/splat/controle_perspective_objets.js SORTIE.png`) : en haut tout rangé, neuf ; en bas
  serpe rouillée, scie émoussée, bêche au manche cassé, silhouettes. `abri_decor.png` refaite.
- **À juger au F5** : bêche au manche cassé suspendue en l'air (la tête garde sa hauteur, comme en D166) ; coupe-branches dont le
  crochet passe entre les deux bras ; pas d'ombre portée des objets sur le mur ni le sol (cuits à part) ; voile roulé petit (~18 px).

## §③ — fait (2026-12-21)
- **Noms NEUFS** (écart au kickoff) : la vue D166 (`world/PlacesAppentis.cs`) lit encore `interieur_appentis`, `interieur_fagot`,
  `_osier`, `_bois_mele`, `_feuilles`, `interieur_outil_hache|broyeur` avec l'ancienne caméra → aucun n'est recuit ni écrasé.
  **④ doit basculer sur** (`assets/splats/interieur/`) :
  | Famille | Poses | Couches |
  |---|---|---|
  | `interieur_appentis_decor` | mur, gauche, droite, toit, sol, billot, cadre | bois, terre, pierre, ecorce, bout |
  | `interieur_appentis_fagot` | `<grosseur>_<droit\|tordu>_n<0\|1\|2>` (30) | bois, bout, lien |
  | `interieur_appentis_osier` | botte | osier, lien |
  | `interieur_appentis_bois_mele` | petit, moyen, gros | bois, bout |
  | `interieur_appentis_feuilles` | petit, moyen, gros | feuille, feuille_claire |
  | `interieur_appentis_outil_hache` | tete_nette, tete_emoussee, manche, moignon | metal, bois, tranchant |
  | `interieur_appentis_outil_broyeur` | tete | metal, caisse |
- **Ancres** : `notes.ancre_px` = [x, y] partout, SAUF `interieur_appentis_fagot` : dictionnaire pose → [x, y] (la hauteur du niveau
  y est déjà). Mêmes places dans `interieur_appentis_decor.notes.places_px`, clés = noms des familles (`fagot`, et non `fagots`).
  Mots → poses : `taille_de`, `grosseur_mots`, `forme_mots` repris tels quels dans `notes`.
- **Empilement** : mur → gauche → droite → toit → sol → billot → osier → fagots (de bas en haut) → broyeur → manche|moignon puis tête de la
  hache → feuilles → bois mêlé → `cadre`. Plus de planche, d'étagère, de râtelier ni de pierre : pots, paniers, voile, tuteurs → abri.
- **Pile de fagots : translation simple REFUSÉE, trois niveaux cuits** (0, 35, 70 cm ; `notes.niveaux_cm`). « Cuire chaque étage »
  n'a pas de sens ici : les hauteurs de botte varient (8,3 à 24,7 cm), donc l'étage n n'a pas de hauteur fixe.
  **Règle** : h = somme des `notes.hauteur_cm` des bottes dessous ; i = niveau le plus proche de h ; poser `<pose>_n<i>` à son ancre,
  remontée de `round((h − niveaux_cm[i]) × notes.px_par_cm_place)` px. Plafond : arrêt si h + hauteur > 100 cm.
  Code témoin : `pile()` de `tools/splat/controle_perspective_ressources.js`. ⚠️ `hauteur_cm` a changé pour poignet et cuisse : lire le manifeste neuf.
- **Mesure** (écart de contour, translatée contre cuite pour de vrai [5 poses sur 10 à 9 hauteurs, plus brin_droit à 3 hauteurs]) :
  du sol à 90 cm : p95 2,0-2,2 px, max 2-3 px [5 poses] → au-delà de 1 px ; décalage ≤ 17,5 cm : p95 1,0 px, max 2,0 px (doigt_tordu ; 1,4 ailleurs)
  [arrondi au pixel compris] ; brin à 91,7 cm depuis le niveau 70 (pire cas de la règle) : max 1,0 px [n=1].
- **Écarts à D166** (planche lue) : (a) **bottes tournées dans l'autre sens** : la pile est à gauche de l'œil, les deux bouts étaient vus
  par la tranche ; les coupes claires se voient maintenant à droite ; (b) **rondins (poignet, cuisse) en nid d'abeilles**, 13 et 7 au lieu
  de 9 et 5 : on voyait le mur entre eux ; (c) **feuilles** : noyau plus bas, peau plus fournie (vu d'en haut, le tas se lisait comme
  une tarte) ; (d) billot droit (option `A` = 0), sol de **terre battue** plan (l'appentis est ouvert ; l'abri a un plancher).
  Tout passe par `ctx.plongee` / une option : `interieur_feuilles` et `interieur_fagot` ortho recuits = identiques à l'octet.
  Le code ortho est conservé, marqué supplanté.
- **Temps** : CPU total ~57 min, ~10 min réelles à 12 prises de front [VM, n=1] ; fagots 40 min à eux seuls (les 6 poses `brin`,
  ~4 min chacune), mur 4,5 min, osier 4,2 min, toit 3,3 min. La porte de 30 min est tenue **par prise** (max 4,5 min), pas pour la famille fagot entière.
  **Poids** : PNG 68 169 o + JSON 30 373 o au total.
- **Recettes** : `interieur_appentis_decor.js` (PLACES, source unique), fabrique `interieur_appentis_stock.js`, 6 recettes d'une ligne.
- **Planche** `planche/appentis_ressources.png` (`node tools/splat/controle_perspective_ressources.js SORTIE.png`) : plein ; mêlé (hache en
  silhouette, petit tas vermoulu, places vides) ; vide avec les places en croix. Lue : pile lisible ; le gros tas de bois mêlé mord un peu le pied de la pile.
- **À juger au F5** : botte d'osier qui se lit comme un **balai** (forme D166 inchangée) ; mur du fond très nu quand l'appentis est vide ;
  plateau de roue du broyeur qui se lit comme une boule ; pas d'ombre portée au sol (cuits à part) ; hache posée SUR le billot, pas plantée dedans.

## REPRISE
①②③ faits. Lancer ④ `04_vue_pieces.md` (lire §①, §② et §③ : noms neufs de l'appentis, règle de pile). F5 en fin de série.
