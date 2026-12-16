# Sprint RIVIÈRE & CHEMIN EN SPLATS (D155) — état partagé

Ouvert le 2026-12-15 par `/conception` (demande Nico : « la rivière en lisière + la route en terre, en
splats comme le reste de la lisière, conforme à la DA »). Rattache D118 (C) « rivière animée en SNES » et le
reliquat D149 « chemin non peint côté rivière/falaise ». Doc final prévu :
`docs/rendu/splatting/conception_riviere_chemin_splats.md` (phase B, sur OK).

## Constat (captures VM, graines 42 et 7)
- **Rivière** (`visuals/DecorLayer.Eau.cs`, 96 LDC) : seul élément de la lisière encore en APLATS vectoriels
  (7 bandes de bleus et berges beiges unies, reflets en tirets, `EauScintillement` à ~3 Hz). Rien de cuit ;
  tranche nettement sur la prairie en kit splat. Galets et roseaux du kit splat (`lisiere_galet`,
  `lisiere_roseau`) clairsemés sur la berge.
- **Chemin** (`visuals/DecorLayer.Chemin.cs`, 30 LDC) : bande plate `Bande()` brun uni + 2 ornières + herbe
  centrale, bords rectilignes ; s'arrête net au bord du jardin ; pas peint côté rivière/falaise.
- Moteur déjà complet (aucun besoin a priori) : `ligne_eau` (largeur du lit, `FacteurLit`), ouvrages
  `endiguer`/`deriver` + rupture, `creuser` une mare en lisière, `tick_berge` pousse l'humidité au jardin.
- Briques réutilisables : `TapisMateriaux` (planches résidentes par palier : terre_fine, sable_gravier,
  herbe_rase…), palettes VASE/TOURBE (E5), `eau_mare.gdshader` (eau DA : Bayer, scintillement, rides au vent,
  ronds de pluie, glace) ; décision E1 du sprint sol : « eau au shader, seul son lit est cuit ».
- Graine 42 (défaut F5) : ceinture prairie/friche, **pas de rivière** ; 69 % des graines en ont une [n=2000].

## Décisions arrêtées (Nico, lot 1, 2026-12-15)
- R1 **Rivière en splats + ouvrages visibles** : lit cuit (gravier/sable, vase aux bords), eau au shader
  de la famille mare + COURANT vers l'aval (signal = l'eau coule), berges kit splat densifiées ; endiguer =
  seuil/digue de pierres en travers, dériver = rigole qui quitte le lit, mare creusée en lisière visible,
  ouvrage rompu = restes qui s'effacent (seule touche moteur : mémoire de rupture, golden intact car le
  smoke n'a pas de ceinture).
- R2 **Chemin en lisière + franchissement** : terre battue en matériau de tapis, ornières tassées, herbe
  rase au milieu, bords irréguliers ; pas peint dans le jardin (simulé) ; raccord à l'allée de pierre si
  elle touche le bord ; passerelle en planches côté rivière, marches taillées côté falaise.
- R3 **Saisons, vue seule, lues du moteur** : flaques dans les ornières (MeteoPlantes.Pluie), neige
  (SnowRaw), glace sur les bords calmes de la rivière au grand froid (`weather.t_air` du snapshot).
- R5 (ajout Nico) : plus de vert uni au bord du jardin — les trous laissés par la frontière sinueuse de la
  lisière (fond de fenêtre `GazonChemin` visible) prennent le sol de lisière du secteur voisin ; au ⑤.
- Graines de banc vérifiées : chemin côté rivière = 15 (est), 17 (ouest) ; côté falaise = 2 (ouest), 4 (est) ;
  rivière sans chemin = 7 (sud et ouest).

Conception **FIGÉE le 2026-12-15** (OK Nico) : `docs/rendu/splatting/conception_riviere_chemin_splats.md`.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_memoire_rupture.md` — moteur + pont 0.6.35 (restes d'ouvrage rompu) | **FAIT** 2026-12-15 (golden intact) |
| ② | `02_recettes_splats.md` — seuil, fascines, restes, passerelle, marches + palettes | **FAIT** 2026-12-16 (golden intact, build vert) |
| ③ | `03_eau_lit.md` — eau de rivière au shader (courant, glace, pluie, vent) + lit en matériaux | **FAIT** 2026-12-16 (golden intact, build vert) |
| ④ | `04_berges_ouvrages.md` — berges densifiées + ouvrages visibles + mare de lisière | **FAIT** 2026-12-16 (golden intact, build vert) |
| ⑤ | `05_chemin_bord.md` — chemin en terre, passerelle/marches, flaques/neige, plus de vert uni (R5) | **FAIT** 2026-12-16 (golden intact, build vert) |
| ⑥ | `06_banc_cloture.md` — banc F5, planche de captures, perf, §F5, clôture | **FAIT** 2026-12-16 (golden intact, aucun C#) |

## Mesures
- ② (outillage + 3 rampes C#, build vert, golden intact) : 5 recettes `tools/splat/recettes/lisiere_{seuil,
  fascine,restes,passerelle,marches}.js` + briques communes `recettes/ouvrage.js` (pierre, pieu entier/cassé,
  brin de fagot, planche couchée ; pas d'échantillonnage fixe 5 mm). Poses : seuil `court`/`long` (250/400 cm),
  fascine `a`/`b` (segment 160 cm à répéter), restes `a`/`b`/`c`, passerelle **par segments 100 cm**
  `milieu_a`/`milieu_b`/`bout` (le ⑤ compose : bout + n × milieu + bout au lacet opposé ; PAS de poses par
  portée), marches `m4`/`m5`/`m6`. 4 lacets = direction à l'écran ; attache = centre au sol. Cuites ×0,5→×8,
  4 vues, sous `assets/splats/lisiere/`. Rampes `gravier_riviere`, `terre_battue`, `orniere` dans
  `visuals/RampesDa.cs` `Matieres`. Planche `tools/splat/controle_lisiere_ouvrages.js DOSSIER` relue :
  seuil, fascine, restes, passerelle lisibles, sans contour ; **marches corrigées** (joues en `pierre` =
  ellipsoïde tourné au hash → grands disques dressés lus comme des roues ; passées en `bloc` alignés) et
  recuites. Cuisson longue : ~2 h pour les marches [VM, n=1].

- ③ (vue seule, build vert, golden intact) : `visuals/eau_riviere.gdshader` (lit gravier/vase lu dans
  `TapisMateriaux.Courant` + eau : courant, glace de bord, pluie, vent, fond qui transparaît en eau peu profonde) ;
  tronc commun DÉPLACÉ tel quel dans `eau_commun.gdshaderinc` (mare) et `tapis_tore.gdshaderinc` (pavage du tapis).
  Mare avant/après : écart de pixels = bruit entre deux captures identiques (~0,5 % [VM, n=2]) → inchangée.
  Couches : tapis de prairie (semis qui évite le lit, `EviteLit`) → nœud `RiviereEau` (1 DrawMesh) → nœud
  `RiviereRives` (berges, matériau du décor) ; bord côté caméra : berges dans « devant » comme avant. Mailles
  `MeshEau`/`MeshRives` construites avec la maille du palier (mêmes tranches/invalidations). Ancienne rivière
  intacte sous `SYMBIOSE_SPLATS=0` (capture vérifiée). Sommets du décor ×1 191 997 → 175 281 (touffes sous l'eau
  évitées). Reconstruction ×4 : avant 433-1 263 ms [VM chargée, n=3], après 752-1 016 ms [n=4] — indiscernable au
  bruit ; tranches rivière 13 et 44 ms (la tranche forêt nord : 220 ms) [VM, n=1]. Glace : `--tair T` ajouté à
  `tools/capture_vm.sh` (vue seule) ; à −10 °C bords pris, chenal ouvert (capture vue). Placeholders F5 :
  `VITESSE_COURANT` 6 px/s, seuil glace −2 °C / max −12 °C, `GLACE_MAX` 0,7, bandes gravier 0,35 / fondu 0,82.

- ④ (vue seule + 1 banc Python, build vert, golden intact) : nœud `visuals/OuvragesLisiere.cs` (enfant de
  DecorLayer APRÈS RiviereEau/RiviereRives ; pièces ② lues par `PiecesSol.JeuDe("ouvrages_lisiere", …)`, palette
  indexée objets_sol, tri par Y, redessin sur signature StructuresSplats + orientation D35) ; poses calculées en
  cm MONDE dans `DecorLayer.Ouvrages.cs` (seuil = segments 100 cm en travers à `UOuvrage` (moitié aval, hash) +
  2 fascines amont ; rigole = ruban `_lotEau` APRÈS le lit, eau 30 cm / lit 60 cm, part à 30 cm dans l'eau de la
  rivière, lit qui s'ouvre sur 50 cm en franchissant la berge, pente aval 0,45, fascines 1 côté au hash ; restes =
  amas de 120 cm sur la ligne du seuil ou le long de la rigole, `ceil(n·(1 − âge/3))` gardés). Mare de lisière
  `DecorLayer.Mare.cs` : secteur non rivière `ligne_eau > 0` (AVANT : RIEN dessiné), éventail codé centre 0,5 /
  pourtour 0, rayon d'eau 60 + 2 × ligne_eau cm, hors chemin, clairière dans forêt/friche (`SurMare` aux 2 sites
  `SurChemin` des arbres/sous-bois), berges kit (galets/roseaux/herbe). Shader : `COLOR.a = 0` → eau dormante
  (pas de courant). `EdgeMonde` extrait d'`EdgePoint` ; `Secteur` gagne `Ouvrage`/`OuvrageRompu`/`AnneesRupture` ;
  `MemeProfil` compare ouvrage + rompu (pas l'âge : un snapshot à profil égal republie seulement les pièces).
  Berges de rivière : pas de pièce dans la bouche de la rigole (`SurBoucheRigole`). Banc Python
  `ouvrages_lisiere` (bancs/ouvrages_lisiere.py : N restes 1 an, E endigué +70, S forêt + mare +60, O dérivé −60).
  Captures ×0,5 / ×1 / ×2 (mare) / ×4 (seuil, restes, rigole) / ×8 (seuil) relues. Atlas ×0,5 : 52 pièces, 51 ms [VM, n=1].
  Berges densifiées (rivière splats seulement, `DrawBerges(…, dense: true)`) : pas ×0,6, un massif de roseaux
  sur 2 groupes (au lieu de 4), herbe HAUTE en haut de rive ; aplats (Maj+F11) inchangés. Maille ×2 du banc :
  101 445 sommets, 312 ms construite d'un bloc [VM, n=1].
- ⑤ (vue seule, build vert, golden intact `bce813af…`) : CHEMIN = ruban codé de `_lotEau` (COLOR.a = 0,5, r travers,
  g échelle) peint par une branche d'`eau_riviere.gdshader` (`visuals/chemin_lisiere.gdshaderinc`) : terre_fine palette
  terre_battue, ornières palette orniere un ton plus bas, herbe_rase au milieu (palette DecorPrairie), bords tramés
  (12 % extérieurs) + ondulation ±14 cm, herbe haute/touffes du kit qui débordent (lot rives) ; départ SOUS les tuiles
  (−150 cm) + évasement 90 cm/côté sur 200 cm → raccord au bord des tuiles ou au gravier des allées (le sol simulé
  recouvre) ; jusqu'à FondCm. Touffes du tapis hors de la bande de roulement (`SurRoulement`). Code commun `ombrer`
  (lit + chemin). Flaques = `MeteoPlantes.Wet` (1 sous l'averse, sèche par paliers) × cuvettes MONDE 45 cm
  (ornières 0,38, terre battue 0,1) + gouttes. Neige = manteau de la LISIÈRE (`_meteo.Neige`, DecorLayer.Saison →
  `RiviereEau.SetNeige`) sur chemin ET lit hors eau, creux d'abord. Franchissements (`DecorLayer.Franchissements.cs`) :
  passerelle = bout + n milieux (a/b au hash) + bout au lacet opposé, centrée sur l'eau à l'abscisse du chemin, berges
  ouvertes au droit du chemin ; marches = volées en LACETS (1 volée / ~110 cm de face, m4-m6 selon la hauteur), posées
  devant la face à leur hauteur (`PoseOuvrage.HauteurCm`), chemin repris sur le plateau en aplats tissés (terre_battue/
  orniere). Pièces d'un bord côté caméra → jumeau `OuvragesDevant` (enfant de la couche devant). R5 : cellule « bord du
  jardin » par pas (du bord −150 cm au tracé, frange claire tissée du secteur) + rangs extrêmes de l'assise qui
  débordent de 12 cm sous les carrés de coin (fils en T). Mesure : pixels `GazonChemin` rendus (#69845c, capture) graine
  42 ×0,5 : 16 140 → 0 ; ×0,5 graines 42 et 7 × 4 orientations : 0 partout ; ×1 / ×4 (7 rivière sud, 42 r2) : 0 [VM, n=1
  par cas]. Captures relues : 42 (friche ouest, ×1/×4, beau temps / pluie / neige), 17 et 15 (passerelle ouest / est
  côté caméra), 2 et 4 (marches ouest / est côté caméra), 7 (chemin nord en forêt : arbres devant la terre).

- ⑥ (Python banc seul, golden intact `bce813af…`, aucun C# touché) : 2 bancs F5 `chemin_riviere` / `chemin_falaise`
  (`data/code/bancs/franchissements_lisiere.py`, monde du banc `peripherie`) : au post-init, boîte aux lettres posée
  (comme un monde de jeu) puis ceinture TOURNÉE vers le bord du chemin lu dans `sim/boite_aux_lettres.geometrie` —
  juste pour toute graine (42 → ouest, 7 → nord, vérifié) ; rivière : rivière ligne 10 / falaise 650 / forêt d'aulnes /
  friche ; falaise : falaise 650 / rivière / prairie / friche (couplage falaise-rivière du générateur respecté).
  Ouvrages : banc `ouvrages_lisiere` du ④ inchangé. Planche VM (relue) : rivière ×1/×4/×8/×16 beau temps, pluie ×4/×16
  (ronds + flaques), vent ×4, glace −10 °C ×4, aplats `SYMBIOSE_SPLATS=0` ×4, falaise ×1/×4 + vue r2, ouvrages ×0,5 et ×1
  par bord (seuil + fascines E, rigole O, restes N, mare S sous les houppiers), full 42 ×4 bord ouest (pluie, flaques).
  Perf ×4 banc `chemin_riviere` : splats 10,0 FPS / 58 draw calls, aplats 10,3 FPS / 50 draw calls [VM llvmpipe, n=8
  relevés de 1 s chacun, charge 1,7-2,9] → indiscernable ; maille du décor ×4 construite 413 ms splats / 409 ms aplats
  [VM, n=1] ; falaise ×4 904 ms [VM, n=1] (maille la plus chère vue). Défauts vus, NON corrigés (hors sprint ou non
  triviaux) : lettres de la rose des vents (N/E/S/O) énormes et floues à ×4-×16, posées sur le chemin et la boîte
  (D146 (x)) ; marches à 650 cm = 6 volées empilées qui lisent « tour de blocs » sur une face lisse ; mare de lisière
  du banc à moitié sous les houppiers côté caméra ; en aplats (Maj+F11) aucun chemin côté rivière (attendu : l'ancien
  rendu n'en avait pas).

## F5
**Verdict F5 Nico, 2026-12-16** — VALIDÉS : couleur de l'eau et du lit, vitesse du courant, roseaux, galets,
passerelle ; ancien rendu en aplats « nettement moins bien ». À REPRENDRE (versé en dette, pas de dev ici) :
passerelle à 2 rambardes + lampions, chemin forestier peu marqué, marches abandonnées (chemin jamais côté falaise),
rivière de bord à bord (hors jardin) → **D157** ; falaise « en briques » + terrain plat → **D158 topologie** ;
crue → **D159** ; poissons → **D160** ; bêche qui gagne la lisière → **D161**. Sprint archivable.

Lancer : F5, puis dans l'écran de sélection de monde taper le nom du banc dans le filtre. La graine 42 du F5 n'a pas
de rivière : passer par les bancs. Autre graine en jeu (`full`) : champ `Seed` de `WorldView.tscn` dans l'inspecteur
(15 passerelle est, 17 passerelle ouest, 2 marches ouest, 4 marches est, 7 rivière sud et ouest sans chemin).

A. Banc `chemin_riviere` (le chemin traverse une rivière à l'ouest pour la graine 42)
1. ×1 puis ×4 sur la lisière ouest : couleur de l'eau (bleu sarcelle sombre) et du lit (gravier gris, vase brune aux
   bords), fondu vers la prairie.
2. Vitesse du courant (`VITESSE_COURANT` 6 px/s) : l'eau doit couler vers l'aval sans agiter l'œil. Densité des traits.
3. Densité des roseaux et des galets des berges : trop, trop peu ?
4. Passerelle : à l'échelle du chemin (2,2 m) et de la rivière ? garde-corps d'un seul côté, soles de pierre sur les
   berges. ×8 et ×16 : planches nettes, pas de contour.
5. Chemin : ornières (22 cm) et évasement au bord du jardin (90 cm/côté), herbe rase au milieu, bords irréguliers,
   herbe haute qui déborde.
6. Laisser venir une averse : flaques dans les ornières, puis séchage par paliers ; ronds de pluie sur la rivière.
7. Vent fort : rides plus serrées et inclinées.
8. Grand froid (hiver, sous −2 °C) : glace sur les bords calmes, chenal ouvert au milieu ; neige en creux sur le
   chemin et sur le lit hors de l'eau.
9. Maj+F11 : l'ancien rendu en aplats revient (rivière en bandes, pas de passerelle). Maj+F11 à nouveau : splats.

B. Banc `chemin_falaise` (le chemin monte une falaise de 6,5 m)
10. Marches taillées en lacets : lisibles comme des marches ou comme une « tour de blocs » collée à la face ?
    Teinte des marches (claire) contre la face d'ombre.
11. Tourner la vue (Page↑ / Page↓) : côté caméra, la face masque-t-elle le plateau et son chemin ? Le chemin reprend-il en haut ?

C. Banc `ouvrages_lisiere` (les gestes d'eau déjà joués)
12. Est, rivière endiguée : seuil de pierres en travers + fascines ; à ×8, la teinte des pierres est-elle trop pâle ?
13. Ouest, rivière dérivée : rigole qui quitte le lit ; fascines trop grosses (elles masquent l'eau de près) ?
    Couture droite à la bouche de la rigole.
14. Nord, ouvrage rompu il y a 1 an : amas de restes ; durée avant effacement (3 ans) à juger en jouant.
15. Sud, forêt avec mare creusée : rayon de la mare (~1 m par coup de bêche), clairière autour ; les houppiers côté
    caméra passent devant (attendu).

D. Monde `full`, graine 42
16. Bord du jardin tout autour : plus de vert uni entre les tuiles et la lisière (frange du secteur voisin à la place).
17. Chemin ouest dans la friche, raccord à l'allée de pierre ; arbres du secteur du chemin peints au-dessus des
    arbres voisins aux coins (à juger).
18. Mare du jardin (si présente) : inchangée par rapport à avant le sprint.

Reliquats connus (à ne pas compter comme régression) : lettres N/E/S/O de la rose des vents géantes et floues à ×4-×16
(D146 (x)) ; arbres d'un bord voisin dessinés sous l'eau quand leur houppier déborde (même limite que la mare).
Placeholders réglables : `VITESSE_COURANT`, seuil de glace −2 °C / max −12 °C, `GLACE_MAX` 0,7, largeur d'ornière,
évasement, cuvettes de flaque 45 cm, `RestesDureeAns` 3 ans (miroir de `RESTES_DUREE_ANS` Python).

## Coût perf estimé
Décor reconstruit seulement au changement de palier (35-58 ms [VM]) ; eau = un lot shader (1 draw call),
le lit et le chemin lisent les planches de tapis déjà résidentes → ≈ 0 sur le tick, vue seule.
Golden `bce813af…` INTACT à tous les tronçons (seul ① touche le moteur ; le smoke n'a pas de ceinture).

## REPRISE
**Sprint CLOS CÔTÉ CODE le 2026-12-16 (①→⑥), F5 attendu** (checklist §F5). Golden `bce813af…` intact à tous les
tronçons, pont 0.6.35. ⑥ : bancs `chemin_riviere`/`chemin_falaise` (`bancs/franchissements_lisiere.py`), planche VM,
perf, DETTE (D155 close côté code, D118 (C) et reliquat D149 fermés), BACKLOG et `backlog_splatting.md` à jour.
À faire : F5 de Nico, puis retours en dette.

Historique des tronçons :
① FAIT : `secteur_neutre` porte `ouvrage_rompu` (None/"endiguer"/"deriver") + `annees_depuis_rupture` ;
`tick_ouvrages` pose les restes à la rupture, les vieillit, les efface à `RESTES_DUREE_ANS = 3.0`
(placeholder F5) ; `deplacer_ligne_eau` les efface (on rebâtit dessus) ; lecture `.get` (états anciens).
Bloc pont `ceinture` : 12 champs (`CHAMPS_VUE` + les 2 clés), pont **0.6.35** (oracles de version des
suites `tests/simserver/*` bumpés). Tests : `test_peripherie_eau_roche` 68/68 (section U' restes),
`test_peripherie_pont` 51/51, `test_peripherie` 70/71 (échec pré-existant inchangé). Golden `bce813af…`
INTACT. Le ④ estompe les restes avec `annees_depuis_rupture / 3.0` (constante Python, à recopier ou
exposer si elle change). Suite : ② FAIT (voir Mesures). ③ FAIT : la rivière splats = `DecorLayer.Riviere.cs` (ruban codé `RubanLit`,
routage `SurEau`, `EviteLit`) + `RiviereEau.cs` (uniforms) + `eau_riviere.gdshader` (contrat de sommet dans son
en-tête : UV = monde, COLOR r travers / g part d'eau / b angle aval). Pour le ④ : une rigole ou une mare de lisière
= un autre ruban dans `_lotEau` (même contrat) ; pièces au-dessus de l'eau via `SurEau`. Pour le ⑤ : le sol de
lisière du chemin peut réutiliser ce shader (branche « lit » : `sol_lit`, ajouter des palettes/géométries) ou un
frère qui inclut `tapis_tore.gdshaderinc`. `t_air` lu via `DecorLayer.SetAir` (WorldView.Meteo). ④ FAIT (voir Mesures) : ouvrages = nœud `OuvragesLisiere`
(pièces cuites, couche à part) + `DecorLayer.Ouvrages.cs` (poses, rigole) + `DecorLayer.Mare.cs` ; banc
`tools/capture_vm.sh -b ouvrages_lisiere`. Pour le ⑤ : la passerelle/marches peuvent passer par le même nœud
(`OuvragesLisiere.Publier`, ajouter leurs recettes à `Recettes`) ; `EdgeMonde` donne le point monde d'un (u, d) ;
le chemin doit éviter la mare (`MareDe` évite déjà `SurChemin`) et la rigole. ⑤ FAIT (voir Mesures) : chemin =
`DecorLayer.Chemin.cs` (ruban `RubanChemin`, `BordsHerbeChemin`, `SurRoulement`, `EnHautChemin`) + shader
`chemin_lisiere.gdshaderinc` ; franchissements = `DecorLayer.Franchissements.cs` (+ `ProfilFalaise`/`WobFalaise`/
`OmbreFalaise` extraits de Roche.cs, `OuvragesLisiere` : recettes passerelle/marches, `HauteurCm`, nœud jumeau
`OuvragesDevant`) ; R5 = `BordJardin` + `UAssise` (Patchwork.cs). Écarts au kickoff : arbres du secteur du chemin au
lot « rives » (sinon le ruban, peint après la maille, les recouvrait) ; neige lue au manteau de la lisière (pas
`SnowRaw`) ; passerelle composée au pas de 100 cm (pas de « variante de portée », cf. ②) ; marches en lacets (face
190-470+ cm ≫ une volée) ; rigole jamais sur le chemin (abscisses disjointes, vérifié au code). → lancer ⑥.
