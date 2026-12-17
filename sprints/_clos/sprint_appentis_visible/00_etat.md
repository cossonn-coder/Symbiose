# Sprint APPENTIS VISIBLE — état partagé

Série ATELIER & EAU (D153), sprint **②/9**. Conception FIGÉE le 2026-12-16 :
`docs/joueur/outils/conception_atelier_eau.md` §3. Golden **intact** attendu. Pas de DeepSeek.

## Décisions (Nico, 2026-12-16)
- Les outils se rangent au départ dans un **coin modeste de la maison** = **l'appentis**, objet visible
  adossé à un pignon, **pris sur l'emprise de la maison** (aucun plot du jardin consommé).
- Tas de bois qui grandit avec le stock ; on y range et on y **affûte** ; on n'y construit rien (l'Atelier
  bâti, sprint ③, est le seul lieu de construction).

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — lieu `appentis`, géométrie au pignon, abri, affûter, pont | **FAIT** 2026-12-17 (golden intact `bce813af…`, pont 0.6.37) |
| ② | `02_vue.md` — appentis en splats, tas de bois, outils rangés au mur, banc, §F5 | **FAIT** 2026-12-17 (golden intact `bce813af…`, build vert) |

## Verdict ① (2026-12-17)
- `sim/appentis_lieu.py` (NEUF) : `geometrie(house, seed)` pignon est/ouest au hash (canal 7933),
  300×150 cm dans l'emprise, faîtage 220 cm ; `poser` (pont init full/propre, clé `appentis_lieu`) ;
  `refus_construire` → « il te faudrait un atelier » en monde de jeu.
- Lieu rangé `atelier` → `appentis` : `outils_usure.RANGES = (APPENTIS,)`, `ABRIS = RANGES + boite` ;
  `outils_objets.LIEU_RANGEMENT` (ranger, automate, catalogue, `livrer`). Affûter : `lieu in RANGES`.
  Emmancher : `lieu in RANGES` (sous la dispense).
- **Dispense** des bancs = monde SANS `appentis_lieu` (smoke, bancs, tests) → construire comme avant.
  `test_appentis` retire la clé après avoir vérifié le refus.
- **Migration douce** : `outils_usure.migrer_lieux` (lu par `objets()`/`_objets()`/tick d'usure) renomme
  `atelier` → `appentis`. ⚠ **Le sprint ③ doit retirer `_LIEUX_ANCIENS`** quand `atelier` redevient un
  lieu réel, et ajouter `atelier` à `RANGES` + lever `refus_construire` quand l'Atelier est bâti.
- Pont 0.6.37 : `world.appentis` (init) ; `player.appentis.tas` ∈ vide|maigre|moyen|gros (seuils
  masse 0 / 5 / 20, placeholders F5) dans `appentis_pont.py`. Snapshot full seed 42 ×3 sem HEAD vs
  après : identique hors clés neuves, version et chronos perf.
- **Écart au kickoff** : C# touché a minima (4 littéraux `"atelier"` → `"appentis"` dans
  `AtelierPanel.cs`, `WorldView.Outils.cs`) sinon l'affûtage/l'emmanchage/la saisie d'un outil rangé
  cassaient au F5 entre ① et ②. Build vert, 0 avertissement.
- Oracle d'atteignabilité : inchangé (provenance `atelier` lue « Atelier bâti, ③ ») ; commentaire posé.
  Entre ② et ③, `posseder_tuteurs`/panier/manche sont inobtenables en monde de jeu (écart voulu, AP3).
- Tests : `test_appentis_lieu` (NEUF, 14/14), appentis 34/34, outils_objets, usure, catalogue_objets,
  acquisition, atteignabilité, acces_gestes verts ; `test_sim_server` 375/375.

## Verdict ② (2026-12-17)
- Recettes NEUVES `tools/splat/recettes/appentis.js` (abri : 3 poteaux, sablière, lambourde, bardage des
  2 bouts, pan d'ardoise en rangs ; couches `bois`/`toit` ; 4 lacets ; attache à 110 cm) et
  `appentis_tas.js` (poses `maigre`/`moyen`/`gros` : fagots liés + rangs de bûches ; couches
  `ecorce`/`bout`/`lien` ; 4 lacets). Préfixe `appentis` → `structures/` dans `lib/rangement.js` ET
  `visuals/SplatRangement.cs`. Cotes lues par la cuisson dans `visuals/AppentisNode.cs` (`dimCm`).
- `visuals/AppentisNode.cs` (NEUF) : abri au lacet de la direction « hors de la maison », tas selon
  `player.appentis.tas` (rien si `vide`), outils `lieu = appentis` pendus à la sablière (icône
  `IconeOutil` dans son état, nœud enfant). `world/WorldView.Appentis.cs` (NEUF) : pose, état, clic →
  onglet Appentis. Branché dans `WorldView.Maison.cs` (BuildHouse), `.Snapshot.cs`, `.Controls.cs`.
- Banc : `world/WorldView.BancAppentis.cs` (NEUF), joué par `tools/capture_vm.sh -b full -X DIR` à chaque
  vue : `appentis_o{v}_{vide|maigre|moyen|gros}_x4.png`, `appentis_o{v}_gros_x8.png` (maison transparente
  quand l'abri est derrière).
- **Écart au kickoff (décision de vue, à valider au F5)** : le moteur met l'appentis DANS l'emprise de la
  maison ; dessinée telle quelle, la boîte des murs l'aurait caché. La vue RACCOURCIT le corps de la maison
  de 150 cm du côté de l'appentis (`CorpsMaison`) ; le faîte garde l'axe de l'emprise entière ; l'ombre
  portée et la zone de clic du hub gardent l'emprise du moteur (c'est elle qui ombre le jardin). Les deux
  bandes de l'emprise de part et d'autre de l'abri (2,5 m chacune) montrent le sol gravillonné sous la maison.
- Écarts mineurs : tas en `appentis_tas.js` (pas `tas_bois.js`, un seul préfixe neuf) ; planche de contrôle
  = celle de `cuire.js --controle` ; outils pendus = icônes (les pièces cuites des outils sont couchées au sol).
- Cuisson LENTE : le bake ink croît vite avec le nombre de splats (appentis à res 0,08 → 51 s/bake [VM,
  n=1]) ; abri cuit à res 0,05 sans solide négatif : **170 min** [VM, n=1] (bake ~2 min ×4 soleils, photo
  ×2→×8 ~170 s/pièce) ; tas en 3 prises parallèles : ~70 min [VM, n=1]. Une recuisson de l'abri se planifie.
- Poids ajouté (`du -b`) : `appentis*` 4 670 931 o au total (abri 2 783 418 o, tas 1 887 513 o) ;
  planche abri ×8 = 1549 × 7315 px.
- Banc lu (`appentis_o{0..3}_*`) : face ouverte hors de la maison aux 4 vues (vues 1-2 devant, 0-3 derrière
  pour seed 42) ; tas maigre→gros lisible ; 9 icônes d'outils serrées à la sablière, trop grosses à ×8
  (pixel des icônes ≠ pixel des splats) → à juger au F5. Corrigé après lecture : abri derrière la maison →
  tas et outils non posés (avec H ils apparaissaient sur le toit).
- Point 3 du kickoff : déjà vrai — l'onglet Atelier affiche le message du moteur (« il te faudrait un atelier »).

## §F5 (checklist pour Nico)
1. Monde `full` : l'appentis est contre le pignon est ou ouest (seed 42 : ouest) ; tourner la vue (4 quarts) :
   face ouverte toujours HORS de la maison, abri caché quand il est derrière.
2. La maison raccourcie de 1,5 m de ce côté se lit-elle bien (proportions, fenêtres du pignon, toit) ?
   Le gravier visible de part et d'autre de l'abri gêne-t-il ?
3. Tas : vide au départ ; garder du bois (réglage « garder le bois », taille, abattage) → maigre → moyen
   → gros (seuils masse 5 / 20, placeholders) ; le tas grandit-il lisiblement ?
4. Ranger un outil (case d'inventaire → « Ranger ») : son icône pend à la sablière ; émoussé/rouillé/
   manche cassé se voient-ils ? Le saisir à la palette le retire du mur.
5. Clic sur l'abri → onglet Appentis ; clic sur la maison ailleurs → hub (Carnet).
6. Onglet Atelier → « construire » : refus « il te faudrait un atelier » ; affûter à l'appentis possible.
7. Tailles (placeholders `AppentisNode` : place du tas, des outils, taille des icônes) et teintes.

## §REPRISE
Sprint **CLOS côté code** (①②). Reste : **F5 de Nico** (checklist §F5 ci-dessus), puis
`/sprint-auto sprint_atelier_batiment` (série ATELIER & EAU ③/9).

## F5 du 2026-12-17 (Nico)
- ✅ abri tourné vers le jardin aux 4 vues ; clic → onglet Appentis ; refus de construire à l'Atelier.
- ❌ toit de la maison raccourcie : le triangle haut (pignon) manque dans les 4 vues → [D167](../../../../DETTE.md) (a).
- ❌ icônes pendues trop grosses, trop serrées, résolution à revoir (et celle des icônes jouées par l'automate) → D167 (b).
- ✅ tas qui grandit (maigre → moyen → gros) vérifié.
- ⏳ outils rangés saisis depuis la palette de gestes : à rejouer.
- Sprint **non archivé** tant que D167 n'est pas traitée (avec le correctif D163).
