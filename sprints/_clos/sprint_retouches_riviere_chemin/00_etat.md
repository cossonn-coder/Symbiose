# Sprint RETOUCHES RIVIÈRE & CHEMIN (D157) — état partagé

Ouvert le 2026-12-16 par `/conception` (retours F5 de D155, cf.
`sprints/rendu/splatting/sprint_riviere_chemin_splats/00_etat.md` §F5). **Phase A (dialogue).**

## Constat au code (2026-12-16)
- **Bord du chemin** : `data/code/sim/boite_aux_lettres.py` `geometrie()` tire le côté de la maison
  (nord/sud/ouest/est) par `_hash_noise(seed, 0, 7927, 0)`, SANS regarder la ceinture → peut tomber
  côté falaise. Exclusion falaise = changement Python (pont : position de la boîte), golden non
  concerné (le smoke n'a ni ceinture ni boîte). Toujours ≥ 1 côté non-falaise (une falaise n'existe
  qu'à côté d'une rivière, `fields/peripherie.generer_ceinture` passage 2).
- **Rivière** : bandes de ceinture en `u ∈ [0, W]` seulement (`DecorLayer.EdgeMonde`) ; `RubanLit`
  s'arrête aux carrés de coin (`DrawAssise` fin : aplat de fond 36 m × 36 m). « Bord à bord » =
  prolonger lit + eau + berges dans les deux carrés de coin jusqu'à `FondCm` (vue seule ; les coins
  ne sont pas simulés). Configurations [2000 graines, générateur actuel] : 0 rivière 31 %, 1 : 44 %,
  2 adjacentes 12,3 %, 2 opposées 7 %, 3 : 5,1 %, 4 : 0,6 % → ~18 % des graines ont 2 rivières qui
  se rencontrent dans un coin.
- **Passerelle** : `tools/splat/recettes/lisiere_passerelle.js`, garde-corps côté −z seul.
- **Chemin** : `visuals/chemin_lisiere.gdshaderinc` (CH_HERBE 0,23, CH_ORNIERE 0,64 ± 0,10),
  évasement 90 cm/côté sur 200 cm (`DecorLayer.Franchissements.cs` / `Chemin`), largeur 2,2 m.
- Pas de cycle jour/nuit en vue (grep) → lampions sans lumière émise.

## Décisions arrêtées (Nico, lot 1, 2026-12-16)
- Q1 **Confluence** : 2 rivières qui se rencontrent dans un coin → la mieux classée (rang au hash
  `SeedSecteur`) va de bord de carte à bord de carte ; l'autre est un AFFLUENT qui finit dans le coin
  en s'y jetant (son courant coule vers la confluence). Rivières opposées = 2 rivières parallèles
  complètes. Cas rare d'une rivière moins bien classée que ses deux voisines (3-4 rivières, ~2 %) :
  bras entre deux rivières, accepté.
- Q2 **Piste à 2 traces très effacées** : esprit « petit chemin carrossable » gardé (colis), traces de
  roues à peine lisibles et intermittentes, herbe presque partout, largeur ~1,8 m (2,2 m avant),
  évasement au bord du jardin ~30 cm (90 avant). Passerelle inchangée en largeur.
- Q3 **(d) maintenant**, vue seule (lit + eau + berges prolongés dans les carrés de coin jusqu'à
  `FondCm`) ; D158 la reposera sur le relief.
- Défauts agent (non contestés) : 2ᵉ garde-corps symétrique ; lampions ÉTEINTS et fixes aux deux bouts
  (pas de jour/nuit) ; marches plus jamais posées mais code + recette CONSERVÉS en dormance (règle
  « conserver le code ») ; banc `chemin_falaise` → banc TÉMOIN (falaise présente, chemin ailleurs).
- Règle du bord : tirage au hash inchangé ; si le côté tiré est une falaise → GLISSEMENT au prochain
  côté non-falaise en sens horaire (les graines sans falaise gardent leur boîte au même endroit ; le
  banc `chemin_riviere`, qui tourne la ceinture vers le chemin, reste stable). Sans clé `ceinture` :
  comportement actuel.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_bord_chemin.md` — Python : chemin jamais côté falaise (glissement horaire) + tests + banc témoin | **FAIT** 2026-12-16 (non commité) |
| ② | `02_recettes_passerelle_lampion.md` — 2ᵉ garde-corps + recette lampion, cuisson | **FAIT** 2026-12-16 (non commité) |
| ③ | `03_vue_chemin_passerelle.md` — piste forestière effacée, lampions posés, marches en dormance | **FAIT** 2026-12-16 (non commité) |
| ④ | `04_vue_riviere_bord_a_bord.md` — rivière prolongée dans les coins + confluence | **FAIT** 2026-12-16 (non commité) |
| ⑤ | `05_banc_cloture.md` — bancs, planche, perf, §F5, clôture | **FAIT** 2026-12-16 (non commité) |

## Mesures
- ① `sim/boite_aux_lettres._cote_chemin` : tirage historique gardé, glissement horaire dans l'ordre
  ceinture (`NOMS_COTES` nord/est/sud/ouest, vérifié au code). 184 graines sur 1000 glissent
  [`generer_ceinture`, graines 0-999] ; 0 côté falaise ; graines sans falaise et monde sans ceinture :
  bord identique. Banc `chemin_falaise` = témoin (chemin sur la rivière voisine) [graines 0-49],
  `chemin_riviere` inchangé. Suite `tests/test_boite_chemin.py` 7/7 ; catalogue_objets 45/45,
  fleurs_lisiere 29/29, outils_objets 36/36, acquisition_outils 31/31. Golden INCHANGÉ `bce813af…`.
  Pont : aucune clé, aucun bump.
- ② `lisiere_passerelle.js` : garde-corps doublé (z = ±46), tous deux AJOURÉS (poteau + main courante),
  poses/segment/largeur/attache inchangés. Nouvelle `lisiere_lampion.js` : poteau 120 cm, potence (bras +
  jambe de force), globe de papier pendu (bas ≈ 80 cm), poses `a` (ronde, bras 30) / `b` (oblongue, poteau
  penché, bras 24), 4 lacets (la lanterne pend vers +x = le lacet), attache = pied du poteau. Couches
  `charpente` (déjà teintée `EcorceBrune` par `OuvragesLisiere.Teinte`) + **`papier` (NEUVE : le ③ doit
  l'ajouter à `OuvragesLisiere.Teinte`, sinon repli roche)**. Cuites ×0,5→×8, 4 vues : 5 prises en parallèle,
  ~1 h 45 [VM, n=1, charge ~10]. Planche `controle_lisiere_ouvrages.js` (lampion ajouté, rampe témoin
  papier `#d8a058`) relue : 2 garde-corps lisibles, tablier visible entre eux, lampion lisible (ni bougie ni
  réverbère), sans contour, ombres cohérentes. Golden INCHANGÉ `bce813af…`, aucun C#.
- ③ Vue seule, 4 fichiers (`DecorLayer.Chemin.cs`, `DecorLayer.Franchissements.cs`, `OuvragesLisiere.cs`,
  `chemin_lisiere.gdshaderinc`). **Écart au kickoff** : `CheminLargeCm` reste 220 (aplats Maj+F11, dégagement
  des arbres, mare) ; le ruban splats lit une NOUVELLE `PisteLargeCm` = 180 → rendu en aplats réellement
  inchangé. Évasement 30 cm sur 150 cm (200 avant). Shader : herbe rase partout, terre seulement dans les
  traces (59 ± 7 cm de l'axe), intermittentes au bruit de valeur MONDE (`trace_vive`, plaques ~0,8 m, seuil
  0,5), fondues au Bayer ; contraste faible = terre battue jusqu'au cœur, creux = relief abaissé d'un cran
  (`pal_orniere` n'est plus lue, uniform gardé) ; flaques seulement sur la terre nue des traces ; effilochure
  0,82 (0,88). Lampions : 1 par bout, en DIAGONALE (u+85 au bout jardin, u−85 au bout lointain, 30 cm en
  retrait vers la terre), globe tourné vers l'axe, variante a/b au hash ; couche `papier` = `#d8a058` dans
  `OuvragesLisiere.Teinte`. Marches : `MarchesActives = false` (static readonly) coupe `PosesMarches` et
  `DrawCheminPlateau` ; code conservé, commenté DORMANT ; côté falaise le ruban s'arrête au pied (garde-fou).
  Captures VM [n=1 graine, 42] : `chemin_riviere` ×1/×4/×8 (traces devinées, interrompues ; 2 garde-corps ;
  lampions aux 2 bouts), `chemin_falaise` ×1 (chemin au nord sur la rivière, aucune marche), `full` ×4
  (piste en friche, raccord au jardin masqué par les feuillages). Build vert 0 avertissement, golden
  INCHANGÉ `bce813af…`. LDC : 102 / 99 / 72 / 67.
- ④ Vue seule, 4 fichiers : NOUVEAU `visuals/DecorLayer.Confluence.cs` (classement + embouchures + berges du
  coin) ; `DecorLayer.Riviere.cs` (`RubanLit` de −FondCm à W+FondCm, pas calé sur u = 0 → sommets de [0, W]
  inchangés ; `DrawEmbouchures` après le lit) ; `DecorLayer.Eau.cs` (`DrawBerges` dense étendu aux coins, mêmes
  cases iu dans [0, W], `BergeHorsCoin`) ; `DecorLayer.cs` (`ClasserConfluences()` dans Build, une fois par
  profil). Rang = `SeedSecteur` le plus grand ; affluent → aval forcé vers la confluence (ruban seul).
  **Écarts au kickoff** : (a) le tronçon de coin d'un affluent est peint dans la TRANCHE DE LA PRINCIPALE, après
  son ruban (l'ordre des tranches suit les côtés : sans ça, le gravier de la principale barrait la bouche) ;
  (b) arrêt sur l'axe tenu PAR RIVE (l'axe de la principale ondule, pente jusqu'à ~2) et, dans l'eau de la
  principale, chaque sommet de l'affluent prend la profondeur de la principale (travers codé) → pas de couture ;
  la recette « rigole » (arrêt au bord d'eau + lit refermé) essayée d'abord laissait haut-fond droit et éperons
  de gravier [captures graines 0/7/13] ; (c) `SensAval` des OUVRAGES (seuil, rigole) NON forcé (kickoff :
  ouvrages inchangés) → sur un affluent endigué/dérivé, amont du seuil / pente de rigole peuvent contredire le
  courant (rare, à trancher au F5). Aplats (Maj+F11) : chemin de code intact (DrawBerges non dense = mêmes cases).
  Captures VM [`-b full`, n=1 par graine] : 1 rivière graine 1 ×0,5 (N jusqu'aux deux bords du cadre) ; 2 opposées
  graine 27 ×0,5 (N et S complètes) ; 2 adjacentes graines 7 (×0,5, ×1, ×2), 13 (×1), 0 (×1) : continue jusqu'au
  bord, rien dans le jardin, jonction propre en graine 0, résidus en 7 (flèche de gravier droite ~2 m au coin
  intérieur) et 13 (îlot de gravier, léger trait de haut-fond). ×4 au coin impossible : butée caméra (cadre
  identique au ×4 « avant ») → vérif à ×2. Perf maille ×4 graine 7 (centre −400,2400) : avant 490,5 / 492,6 ms,
  203 121 sommets → après 500,4 / 509,1 ms, 218 289 sommets [VM, n=2 chacun, charge ~1-1,7] : ≈ +3 % temps,
  +7,5 % sommets ; zéro au tick. Build vert 0 avertissement, golden INCHANGÉ `bce813af…`.
  LDC : Confluence 121 / Riviere 80 / Eau 105 / DecorLayer.cs 241.

- ⑤ Python banc seul (aucun C#) : NOUVEAU banc `rivieres_confluence` (`data/code/bancs/rivieres_confluence.py`,
  enregistré dans `bancs/__init__.py` : fabrique + post-init) = monde du banc `peripherie`, ceinture rivière N +
  rivière E (confluence au coin NE), forêt d'aulnes S, friche O ; pas de boîte aux lettres (coin nu). Planche VM
  relue [n=1 capture par cas] : `chemin_riviere` graine 42 ×1 beau temps (2 garde-corps, lampions aux 2 bouts en
  diagonale, piste à traces devinées au-delà de la rivière), ×4 / ×8 pluie (herbe rase, traces fines + flaques
  dedans), ×4 neige (neige en creux dans les traces), passerelle ×8 / ×16 (planches nettes, sans contour, globe
  lisible) ; `chemin_falaise` ×0,5 (falaise à l'ouest, chemin au nord sur la rivière, passerelle 2 garde-corps,
  aucune marche) ; `rivieres_confluence` ×0,5 (N et E jusqu'aux bords du cadre), coin ×2 et ×4 (bec de terre
  pointu entre les deux rivières, jonction sans couture — le ×4 au coin passe ici, centre 2150,−150) ; `full`
  graine 1 ×0,5 (1 rivière bord à bord), 27 ×0,5 (2 opposées complètes + passerelle), 7 coin ×4. **Défaut vu, NON
  corrigé (non trivial, pré-existant)** : le carré de coin intérieur entre deux rivières reste l'aplat de fond uni à
  bords droits (graine 7 coin SO ×4 : triangle vert uni entre deux franges texturées) — devenu visible parce que
  la rivière traverse désormais les coins. Perf ×4 banc `chemin_riviere` [VM llvmpipe, n=8 relevés de 1 s] :
  centre −150,1000 (passerelle) 11,5 FPS / 58 draw calls [charge 1,3] ; centre par défaut (maison) 7,4 FPS / 60
  draw calls [charge 3,5] ; `rivieres_confluence` coin 2150,−150 9,0 FPS / 39 draw calls [charge 3,9]. D155 ⑥ :
  10,0 FPS / 58 draw calls [VM, n=8, centre non consigné] → draw calls inchangés (58-60), FPS dans le bruit de
  charge. Golden INCHANGÉ `bce813af…`, `test_boite_chemin` 7/7. LDC : `rivieres_confluence.py` 19,
  `bancs/__init__.py` 126.

## F5
Lancer : F5, puis dans l'écran de sélection de monde taper le nom du banc dans le filtre. Graines `full` : champ
`Seed` de `WorldView.tscn` (0, 7, 13 = 2 rivières voisines ; 27 = 2 opposées ; 1 = une seule rivière).

A. Banc `chemin_riviere` (chemin ouest sur la rivière, graine 42)
1. Passerelle : DEUX garde-corps ajourés, symétriques, tablier lisible entre eux (×4, ×8, ×16), sans contour.
2. Lampions : un à chaque bout, en diagonale (bout jardin décalé d'un côté, bout lointain de l'autre), éteints,
   globe de papier lisible (ni bougie ni réverbère) ; position (85 cm de l'axe, 30 cm en retrait) à juger.
3. Piste : « petit chemin carrossable » très effacé — herbe rase partout, deux traces de roues à peine lisibles et
   intermittentes ; largeur 1,8 m (`PisteLargeCm`), évasement 30 cm au bord du jardin. Trop / pas assez marquée ?
4. Pluie : flaques seulement dans les traces de terre nue ; séchage par paliers.
5. Neige : la neige remplit d'abord les traces (lignes blanches) puis couvre tout.
6. Maj+F11 (aplats) : rendu ancien inchangé (largeur 2,2 m, pas de passerelle) — attendu.

B. Banc `chemin_falaise` (TÉMOIN)
7. La falaise est bien à l'ouest, le chemin part au NORD sur la rivière (passerelle) ; AUCUNE marche nulle part.

C. Banc `rivieres_confluence` (rivière nord + rivière est)
8. ×0,5 : les deux rivières vont jusqu'au bord du cadre, jamais dans le jardin.
9. Coin nord-est ×2 / ×4 : l'une des deux (la mieux classée au hash) file jusqu'au bord, l'autre s'y jette
   (embouchure ouverte, pas de berge en travers) ; bec de terre pointu entre les deux.
10. Courant : l'affluent coule VERS la confluence (sens des rides), la principale garde son sens.

D. Monde `full`
11. Graine 0 (coin, ×2) : jonction propre. Graine 7 (coin sud-ouest) : flèche de gravier droite ~2 m au coin
    intérieur. Graine 13 : petit îlot de gravier + léger trait de haut-fond. Gênant ou naturel ?
12. Graine 7 coin ×4 : le carré de coin INTÉRIEUR (entre les deux rivières) reste l'aplat de fond uni à bords
    droits — défaut pré-existant devenu visible ; à verser en dette ou à rattacher à D158 (relief) ?
13. Graine 27 : deux rivières opposées complètes, parallèles, chacune d'un bord à l'autre.
14. Graine 1 (dézoom ×0,5) : la rivière nord va jusqu'aux deux bords du cadre.
15. Ouvrage (endiguer / dériver) posé sur un AFFLUENT : sens amont du seuil et pente de la rigole NON forcés dans
    le sens du courant forcé → peuvent le contredire. À trancher : forcer aussi `SensAval` des ouvrages ?

Reliquats connus (pas des régressions) : lettres N/E/S/O de la rose des vents géantes au-dessus du chemin
(D146 (x)) ; berges en escalier (relief plat, D158) ; aplats de coin.
Placeholders réglables : `PisteLargeCm` 180, évasement 30 cm sur 150 cm, traces 59 ± 7 cm de l'axe, `trace_vive`
(plaques ~0,8 m, seuil 0,5), effilochure 0,82, lampions ±85 cm / retrait 30 cm, `PasBoucheCm` 10.

## Coût perf estimé
Zéro au tick ; maille du décor un peu plus grosse (prolongements de ruban), reconstruite au changement de
palier seulement. À mesurer au ④ et au ⑤.

## REPRISE
**F5 VALIDÉ le 2026-12-16, sprint ARCHIVÉ sous `sprints/_clos/`** (Nico : `chemin_riviere` OK, confluence « super » ; coins vert uni → D158 ; aucun gel perçu). D157 fermée (`DETTE_ARCHIVE.md`). Suite : `/conception D158`.

**Sprint CLOS CÔTÉ CODE le 2026-12-16 (①→⑤), F5 attendu** (checklist §F5, 15 points). Golden `bce813af…` intact à
tous les tronçons, pont inchangé (0.6.35). ①②③④ commités ; ⑤ à commiter : `data/code/bancs/rivieres_confluence.py`
(nouveau), `data/code/bancs/__init__.py`, ce `00_etat.md`, `DETTE.md`, `BACKLOG.md`,
`docs/rendu/splatting/backlog_splatting.md`, `journal.md`, `journal/230_2026-12-16_sprint-retouches-riviere-chemin-CLOS.md`.
À faire : F5 de Nico, puis retours en dette ; ensuite D158 (topologie) → D159/D160.
