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
| ③ | `03_eau_lit.md` — eau de rivière au shader (courant, glace, pluie, vent) + lit en matériaux | à faire |
| ④ | `04_berges_ouvrages.md` — berges densifiées + ouvrages visibles + mare de lisière | à faire |
| ⑤ | `05_chemin_bord.md` — chemin en terre, passerelle/marches, flaques/neige, plus de vert uni (R5) | à faire |
| ⑥ | `06_banc_cloture.md` — banc F5, planche de captures, perf, §F5, clôture | à faire |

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

## F5
(à remplir au ⑥)

## Coût perf estimé
Décor reconstruit seulement au changement de palier (35-58 ms [VM]) ; eau = un lot shader (1 draw call),
le lit et le chemin lisent les planches de tapis déjà résidentes → ≈ 0 sur le tick, vue seule.
Golden `bce813af…` INTACT à tous les tronçons (seul ① touche le moteur ; le smoke n'a pas de ceinture).

## REPRISE
① FAIT : `secteur_neutre` porte `ouvrage_rompu` (None/"endiguer"/"deriver") + `annees_depuis_rupture` ;
`tick_ouvrages` pose les restes à la rupture, les vieillit, les efface à `RESTES_DUREE_ANS = 3.0`
(placeholder F5) ; `deplacer_ligne_eau` les efface (on rebâtit dessus) ; lecture `.get` (états anciens).
Bloc pont `ceinture` : 12 champs (`CHAMPS_VUE` + les 2 clés), pont **0.6.35** (oracles de version des
suites `tests/simserver/*` bumpés). Tests : `test_peripherie_eau_roche` 68/68 (section U' restes),
`test_peripherie_pont` 51/51, `test_peripherie` 70/71 (échec pré-existant inchangé). Golden `bce813af…`
INTACT. Le ④ estompe les restes avec `annees_depuis_rupture / 3.0` (constante Python, à recopier ou
exposer si elle change). Suite : ② FAIT (voir Mesures) → lancer ③ `03_eau_lit.md` (`/sprint-auto sprint_riviere_chemin_splats`).
