# Sprint FENÊTRE MÉTÉO & GIROUETTE — état partagé

Conception FIGÉE le 2026-12-10 : `docs/joueur/interface/conception_fenetre_meteo_rose.md`.
Sources : D146 (q)(x), D54 (a). Golden **`bce813af…` intact à tous les tronçons**. Pas de DeepSeek.

## Décisions clés (Nico, 2026-12-10 ; détail au §2 du doc)
- Encart en splats au grain ×32 (densité 8, ×4 Nearest), réductible en languette.
- Fenêtre débloquée par une lettre du **vieux Gaston**, arrivée au palier 1 `météo` (A : survol pendant puis
  après une pluie ; B : plante flétrie → pluie → redressée ; premier venu). Lien « regarder le ciel » dans la
  lettre → ouverture immédiate.
- **Girouette coq** sur la cheminée (Atelier, après la fenêtre) ; **anémomètre** devant la porte (palier 2
  `météo`, 2ᵉ lettre de Gaston). Tout ce qui est débloqué se voit dans le jardin.
- Vent : mesure d'abord, remèdes sous portes. Banc de la chaîne complète (D10).
- Outils incarnés + usure → **D149**, conception séparée.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_banc_vent.md` — banc VM sauts / plantes figées + portes | **FAIT** 2026-12-10 (golden intact, build vert) — 2 portes OUVERTES |
| ② | `02_remedes_vent.md` — lissage de la force, pose pendant recuisson (sous portes) | **FAIT** 2026-12-10 (golden intact, build vert) — (a) lissage + (b) par anticipation |
| ③ | `03_moteur_pont.md` — palier 1 météo, lettres Gaston à action, girouette Atelier, pont 0.6.28, banc chaîne | **FAIT** 2026-12-10 (golden intact, pas de C#) — voir §③ ; ⚠ palier 1 aussi automatique (s28) |
| ④ | `04_cuisson_pieces.md` — splats ciel + coq (16 lacets × 4 vues) + anémomètre | **FAIT** 2026-12-10 (golden intact, build vert) — voir §④ |
| ⑤ | `05_vue_encart.md` — encart splats, languette, masqué avant déblocage | **FAIT** 2026-12-10 (golden intact, build vert) — voir §⑤ |
| ⑥ | `06_vue_instruments_cloture.md` — girouette, anémomètre, liens lettres, Atelier, banc, clôture + §F5 | à faire |

## Points de vigilance
- Palier 2 `météo` = stagnations `froid` levées : le ③ mesure s'il est atteignable ; s'il ne l'est presque
  pas, le SIGNALER à Nico, ne pas changer le critère.
- Palier 1 peut aussi venir d'une stagnation `froid` levée (auto-découverte) : accepté.

## Mesures / verdicts
### ① Banc du vent (2026-12-10)
Outil : `tools/capture_vm.sh -b full -c X,Y -z Z -u 10` → `--capture-vent-rampe=10`
(`world/WorldView.BancVent.cs`, sans Movie Maker, temps mural) ; journal `[BancVent] DEBUT/FIN`.
Scénario après repos du montage : calme → marche ↑0,6 (3 s) → ↓0,2 (9 s) → rampe 0,2→1,0→0,2 (2×10 s)
→ marche ↑0,8 → ↓0,2. Lecture : `PlantRenderer.PoseDemandee` (`_pose`, plafond du port) et
`PoseAffichee` (= min(_pose, cellules peintes − 1), même règle que `PlantBaker.Region`).
Saut d'**atlas** = saut affiché sans saut d'onde (la cuisson fait sauter) ; saut d'**onde** = le modèle.
Charge VM : `uptime` 3,2 avant → 6,8 / 12,0 / 15,8 pendant les 3 runs [VM chargée, FPS contaminé].

| Cadrage | plantes vis. | sauts affichés 1ʳᵉ s après marche | dont d'atlas | figées pic / > 10 % / rattrapage, marche calme→0,6 |
|---|---|---|---|---|
| ×8 c 1000,1500 [VM llvmpipe, n=2] | 40 | 0–7,5 % (max ↑0,8) | 0 | 10,0 % / 0 s / 1,7–1,8 s |
| ×4 c 1500,700 [VM llvmpipe, n=1] | 24 | 29–33 % (↓0,2, ↑0,8, ↓0,2) ; 4,2 % (calme→0,6) | 0–1 plante | **41,7 % / 1,93 s / 2,76 s** |

- Rampes 10 s (les deux sens) : **0 saut** et figées ≤ 16,7 % pendant ≤ 0,33 s [n=3] ; la pose moyenne suit
  la force dans les deux sens (courbe au journal). → une force qui varie en ~10 s ne saute pas.
- Régime établi (hors marche, ~12 s cumulées) : 0 / 0 / 3 sauts affichés au total [n=3] contre 7–8
  plantes distinctes dans la seule seconde qui suit une marche (×4) → les sauts des marches sont la
  **marche de force** elle-même (fond ∝ force qui bondit), pas le FPS (7–13 i/s [VM llvmpipe]).
- Tous les sauts sont des sauts d'**onde** (sauts d'atlas ≈ 0) : le « saute » vu au F5 vient de la marche
  hebdomadaire de `SetWind`, pas de la cuisson.
- ×8 c 1000,1500 plie très peu : abri moyen 0,17, 39/40 plantes jamais au-delà de la pose 2 même à
  force 1,0 [n=2] (lisière abritée près de la maison) — l'onde y est presque invisible, ce cadrage seul
  aurait masqué les deux effets. Le ② doit mesurer AUSSI un cadrage exposé (×4 c 1500,700 : abri 0,52).
- « Figée » se voit surtout au **calme → vent** (atlas à 1 pose, toutes les plantes à recuire) ; entre
  deux vents déjà levés, les poses atteignables sont déjà cuites (hystérésis CUISSON CADRÉE ②).

**Porte LISSAGE (② a) : OUVERTE** — 29–33 % > 5 % à ×4 [VM llvmpipe, n=1] ; 7,5 % à ×8 [n=1 sur 2].
Seuil 5 % gardé (l'écart au régime établi est net, aucun motif de l'ajuster).
**Porte POSE PENDANT RECUISSON (② b) : OUVERTE** — 41,7 % figées pendant 1,93 s > 1 s au calme→0,6,
×4 [VM llvmpipe chargée, n=1] ; fermée à ×8 (pic 10,0 %, pas > 10 %). Seuil 10 % gardé. Réserve : la
durée dépend de la vitesse de cuisson VM (charge 12–16) — au PC elle sera plus courte ; le ② re-mesure.
Note ② : le lissage (a) rend chaque image de montée « forcit » → `Apply` salit TOUTES les plantes à
chaque image de la rampe (observé sans dommage : figées ≤ 16,7 % pendant 0,33 s sur la rampe 10 s).

### ② Remèdes du vent (2026-12-10)
Fait (vue seule, `visuals/WindWave.cs`) :
- (a) **Lissage** : `Force` (affichée, lue par onde/décor/flaques/feuilles/météo) rejoint la force
  **cible** (`SetWind`) par approche exponentielle τ = `LissageTauSec` 1 s (95 % en ~3 s, calibrage F5).
  Un seul point de lissage, au `_Process` (temps = accumulateur). `SetCaptureOverride(f, d, lisser)` :
  sans lissage par défaut (captures `-v`, défilé F12 inchangés) ; le banc `-u` passe `lisser: true`.
- **Écart au kickoff** (non prévu) : la phase de l'onde était `f·échelle·t` → sous une force qui GLISSE,
  elle s'emballe ∝ t (après 15 min de jeu : des dizaines de cycles/s pendant chaque rampe). Phase désormais
  **intégrée** (`dΦ = f·échelle·dt + CentreCm·dK`, le 2ᵉ terme fige la phase au centre du jardin quand
  λ·échelle change). Régime établi identique à avant. Le shader du décor lit `onde_phase` (= `WindWave.Phase`,
  mod 4) au lieu de `onde_f × temps` (uniforme `onde_f` et `OndeFreqHz` retirés, orphelins).
- (b) **Anticipation** : invalidations (`forcit`) et dimension des atlas (`PoseMaxAtteignable`,
  `BakePoseCount` via `ActiveCuisson`) portent sur `max(affichée, cible)` → la file recuit PENDANT que la
  force monte ; la descente garde ses poses jusqu'au calme affiché. Aucune priorisation de file ajoutée :
  la mesure ne la demande pas. Densité et budget inchangés.

Banc `-u 10`, mêmes cadrages, avant = HEAD 27173f53 rejoué juste avant/après [VM llvmpipe, n=1 chacun ;
charge `uptime` 2,2→9,7 après, 8,9→12,3 avant — FPS 5-12 i/s] :

| Cadrage · événement | sauts affichés 1ʳᵉ s avant → après | figées pic / s > 10 % / rattrapage avant → après |
|---|---|---|
| ×4 c 1500,700 · marche ↑ 0,6 (calme→vent) | 29,2 % → 0 % | 41,7 % / 0,91 s / 1,37 s → 12,5 % / 0,11 s / 0,15 s |
| ×4 · marche ↓ 0,2 | 29,2 % → 4,2 % (1 plante) | 0 → 0 |
| ×4 · marche ↑ 0,8 | 37,5 % → 0 % | 0 → 0 |
| ×4 · marche ↓ 0,2 (2ᵉ) | 29,2 % → 4,2 % (1 plante) | 0 → 0 |
| ×4 · rampes 10 s ↑/↓ | 0 / 0 → 0 / 8,3 % (2 plantes, dont 1 d'atlas) | 12,5 % / 0,59 s → 4,2 % / 0 s |
| ×8 c 1000,1500 · marche ↑ 0,6 | 0 % → 0 % | 10,0 % / 0 s / 1,54 s → 5,0 % / 0 s / 0,11 s |
| ×8 · autres marches | 2,5–5,0 % → 0 % | 0 → 0 |

Coût `[Vent]` onde : ×4 0,098–0,101 → 0,073–0,081 ms/frame moy. ; ×8 0,081–0,096 → 0,078–0,080
[VM llvmpipe, n=3 fenêtres de 5 s, charges différentes] — lissage + phase : coût négligeable.
Verdict : porte (a) tenue (sauts aux marches ≤ 4,2 % < 5 %) ; porte (b) tenue (figées > 10 % pendant
0,11 s < 1 s). Le 8,3 % de la rampe ↓ (2 plantes [n=1]) est sous le front d'onde normal, à surveiller au F5.

### ③ Moteur + pont (2026-12-10)
Formes choisies :
- **Palier 1** : `sim/observation_pluie.py` (`noter_survol`), appelé par `cmd_observer` pour un survol de
  PLANTE. Semaine = `week − 1`. Pluie = `champignon_role.semaine_pluvieuse` (prédicat des carpophores, sorti
  en fonction partagée ; `pluie_semaine_precedente` l'appelle). État borné
  `game_state["observation_pluie"][joueur] = {pluie: w, sec: [tile, r, c, s0]}`, créé au 1er survol utile.
  (B) « sans le signe » = signe dominant envoyé ≠ `secheresse` (la vue n'envoie que le dominant visible).
- **Lettre sans désir** : tag de condition `("action", id, libelle, marqueur[, fiche])` dans `sim/quetes.py`
  (avancement "", atteignable, `etat_courrier` → `action {id, libelle}` tant qu'ouverte) ; clic =
  `sim/lettres_action.declencher` (marqueur `marqueurs_ecolo`, fiche découverte, lettre close,
  `recompense_versee`, ✉ au log, portes relues). Compte dans le plafond de 6.
- **Girouette** : `OUTILS["girouette"]` 35 Vigueur, clés génériques `requiert` (grammaire de `deblocage`,
  ici `("evenement", "fenetre_meteo")`, filtrée par `offre_outils` donc re-vérifiée par `acquerir_outil`)
  et `fiche` (découverte à l'achat). **Fiches** `girouette` + `anémomètre` dans `outil_corpus` ; classées
  outil via `INSTRUMENTS` (`encyclopedie_types`), sinon le test d'alignement les rejette. L'anémomètre se
  découvre au clic de sa lettre (5ᵉ élément de l'action).
- **Pont 0.6.28** (`tools/simserver/fenetre_meteo_pont.py`) : `player.{fenetre_meteo, girouette, anemometre}` ;
  commande `lettre_action {id}` → `{fait, fenetre_meteo, girouette, anemometre}` ; `debug {op:
  "instruments_meteo"}`. Snapshot/courrier/atelier comparés HEAD vs après sur 12 semaines `full` (clés neuves
  filtrées) : **identiques**.
- Tests : `tests/test_fenetre_meteo.py` 39/39 ; quêtes 52, courrier_enseigne 42, outils 32 (offre : outils
  sans `requiert`), encyclopédie 70, pressentis 49, déblocage 24, vision 38, périphérie_voix 91, pont 367/367
  (version attendue → 0.6.28 dans 4 suites). Golden `bce813af…` intact.

Banc `python3 -m tools.banc_fenetre_meteo --voie A|B [--geste-froid]`, `full`, seed 1521550718, 104 sem.
depuis s10 [n=1 seed] :
- voie A (1 survol/semaine) : pluie s16 → **palier 1 s17** → lettre du ciel s18 (4/6 lettres actives) → clic →
  girouette offerte + achetée (Vigueur 73).
- voie B (plantes assoiffées, jamais sous la pluie) : rien avant **s28**, où le palier vient d'ailleurs (voir ⚠).
- ⚠ **Prémisse fausse** : le concept `météo` n'est pas découvert en LEVANT une stagnation `froid` mais dès
  la 1ʳᵉ `❄ stagne (froid)` du log (`maitrise_pont._observer`, hook A, sans geste ni survol). Ici s28
  (1er automne) → la lettre du ciel arrive à tout joueur, même sans avoir observé la pluie. Non modifié
  (décision Nico) : A/B ne font que l'avancer (printemps/été).
- **Palier 2** : `detecter` exige un geste joueur sur la zone dans les 4 sem. puis la plante qui repart.
  Monde : 4051 stagnations `froid` en 2 ans [n=1 seed], 262 zones, dès s28 ; 200 repartent dans la fenêtre.
  Sans geste : jamais. Borne haute (`--geste-froid`, geste fictif sur chaque zone) : palier 2 à **s38**,
  lettre de l'anémomètre la même semaine. → atteignable pour un joueur qui agit sur ses plantes gelées en
  automne/hiver, inatteignable pour un joueur passif. À juger au F5.

### ④ Cuisson des pièces (2026-12-10)
Recettes (toutes cuites par `tools/splat/cuire.js`, assets sous `assets/splats/`) :
- **Ciel** `recettes/ciel.js` + `ciel_{cumulus,banc,lambeau,astre,halo,brume}.js` → `assets/splats/ciel/`
  (famille NEUVE `ciel`, ajoutée à `lib/rangement.js` ET au miroir C# `visuals/SplatRangement.cs`).
  Cumulus/banc/lambeau/brume × 2 variantes (forme choisie par la vue), astre et halo × 1. Sculptés en px
  d'art à densité 8 dans le repère écran : cumulus ~20×12, banc ~24×6, lambeau ~13×5, astre 10, halo ~24,
  brume ~60×5 [px d'art ×8, lus sur la planche]. Cuits ×8 (+ ×4 que `plafonner` ajoute, inutilisé).
  **Une seule vue** : option de recette neuve `soleilFixe` dans `cuire.js` (vue 0 seule, ce soleil-là :
  haut-gauche, un peu vers l'œil). Manque avéré : `cuire.js` imposait 4 vues au sud 45°. Sorties des
  recettes existantes inchangées à l'octet (`meteo_grelon` HEAD vs après).
- **Matériau de teinte** : couche unique par pièce (`nuage`, `astre`, `halo`, `brume`), ton 0-4 cuit,
  orientation plate ; la couleur = `PaletteIndexee.Palette(couleur)` (rampe dérivée, mémoïsée) → gris
  couvert → plomb = changer la couleur de base (palette quantifiée 6 bits/canal), 0 recuisson ; ou le
  `modulate` (appliqué par-dessus par le shader). Aucune palette nommée neuve. Choix laissé au ⑤.
- **Girouette** `recettes/girouette.js` + `girouette_coq.js` (16 lacets × 4 vues, attache = pivot) et
  `girouette_croix.js` (axe + croix cardinale FIXE, 1 lacet × 4 vues, attache = centre de la croix).
  **Écart au kickoff** : 2 recettes au lieu d'une (une croix cuite avec le coq tournerait avec lui).
  Hauteurs au-dessus du dessus du chapeau (`notes.dims_cm`) : croix 32 cm, pivot 55 cm ; chapeau =
  168 cm au-dessus du faîte (`maison_cheminee`). Lacet 0 = flèche/tête vers l'est, la flèche pointe D'OÙ
  vient le vent. Rangés dans `maison/` (préfixe `girouette` → famille maison).
- **Anémomètre** `recettes/anemometre.js` + `anemometre_mat.js` (fixe, attache = MILIEU du mât, 75 cm)
  et `anemometre_tete.js` (moyeu + 3 coupelles, 4 poses r0/r30/r60/r90, attache = haut du mât 150 cm),
  4 vues ; couches `mat` + `coupelles` ; rangés dans `structures/`. **Écart** : scindé en 2, et attaches
  centrées (croix, mât) : le coût d'une photo suit la surface de la toile carrée centrée sur l'attache
  (mât avec attache au pied : 84 s/photo à ×8 ; scindé : 19 s mât, 3 s tête [VM, n=1]).
- `recettes/structure.js` : `prefixe ?? 'struct_'` (préfixe vide permis ; recettes existantes inchangées).
- Planche : `tools/splat/controle_fenetre_meteo.js DOSSIER` → `planche/planche_ciel.png` (clair + plomb +
  encart témoin 60×38 ×4), `planche_coq.png` (16 lacets × 4 vues ×8, puis souche + croix + coq ×2/×4/×8),
  `planche_anemometre.png` (tête 4 poses × 4 vues, puis devant la porte ×2/×4/×8). Lues : échelles
  cohérentes (coq ≈ moitié de la souche, mât aux 2/3 de la porte), rotation lisible, nuages modelés.

Poids ajouté (PNG + .import + JSON) : ciel 9,6 Ko, girouette coq 270 Ko + croix 21 Ko, anémomètre 87 Ko
→ **~0,39 Mo** [mesuré `du -b`]. CPU de cuisson (mural, 4 recettes en parallèle, charge VM 3-7) : coq
1 171 s, mât 287 s, tête 251 s, croix 68 s, ciel ~1-2 s chacune [VM, n=1, charge variable].

### ⑤ Vue de l'encart (2026-12-10)
- **Pièces** : `visuals/CielSplats.cs` (neuf) charge les `ciel_*` au palier ×8 (1 texel = 1 px d'art de l'encart,
  affiché ×4 Nearest), ne garde que le TON par pixel (255 = vide), mémoïsé. Pièce absente → fond seul.
- **Peintre** `world/SkyVignette.cs` : même image 60×38, mêmes crans (repeint au changement de cran seulement),
  mêmes lois nébulosité/convergence. Fond = 4 bandes aux tons de `RampesDa.Deriver(ciel)` (2,2,2,1) ; nuages =
  n = 1 + 7·charge, forme par hash (banc ∝ charge, lambeau 30 %, sinon cumulus), variante et position par hash ;
  halo + astre pour nébulosité 0,18-0,72 (posés après les nuages) ; brume = 1 à 3 rangs ∝ brume. **Plomb par la
  couleur de base** des rampes (nuage : clair → gris → plomb ; brume/halo proches du ciel car cuits en tons 3-4),
  0 recuisson. Choix de teinte : rampe dérivée calculée au cran (pas la LUT `PaletteIndexee` : l'encart est une
  image CPU, pas un matériau indexé). Liseré du composé conservé, il bat aussi autour de l'onglet.
- **Languette** : `SkyVignette.Repliee` (onglet de 3 px d'art = tranche droite du ciel courant) ; `SkyPanel._Input`
  bascule au clic gauche dans `ZoneClic()` (cadre compris), consomme pression ET relâchement ; libellés repliés avec.
- **Déblocage** : `SkyPanel.SetDebloquee(bool)` (public, à appeler par ⑥ sur la réponse `lettre_action`) ;
  snapshot `player.fenetre_meteo` lu dans `WorldView.Snapshot.cs` (clé absente → masqué) ; `ForcerAffichage(bool)`
  au défilé F12 (début/fin, `WorldView.Defile.cs`) et au banc `-Z ciel`. CanvasLayer `Visible` coupé = encart,
  libellés, onglet et clic masqués d'un coup.
- **Banc** `-Z ciel` : 6 états en splats + un onglet replié (couvert) bas-droit. Planches
  `planche/encart_avant.png` (HEAD, pixel-art) / `planche/encart_apres.png` [VM llvmpipe, `-b smoke -n 40`].
  Lues : nuages modelés lisibles, plomb net au composé, halo lisible au voilé ; brume encore claire au ciel gris
  (calibrage F5 : base de `rampeBrume`). LDC : SkyVignette 150, SkyPanel 102, CielSplats 55.
- Écart : aucun au kickoff (la note F5 du ④ « base sombre au ciel clair » appliquée : `NuageClair` L ≈ 0,8).

## §F5
(liste exhaustive écrite au ⑥) — points ajoutés au ② :
- Changement de semaine venteux : le vent se LÈVE en ~3 s (pas de claquement) ; trop lent / trop mou → `LissageTauSec`.
- Calme → vent : aucune plante ne reste droite pendant que les autres plient (recuisson anticipée).
- Pendant la montée du vent, les fronts d'onde gardent leur vitesse (pas d'emballement), plantes ET lisière.
- Vent qui retombe au calme : les plantes se redressent en douceur, puis l'image redevient fixe.

- (③) Survoler une plante sous la pluie puis la semaine d'après : la lettre du vieux Gaston arrive au pas
  suivant ; son lien « regarder le ciel » ouvre la fenêtre aussitôt (⑤ la montrera), la girouette apparaît à l'Atelier.
- (③) Op debug `instruments_meteo` : fenêtre + girouette + anémomètre d'un coup.
- (④) Coq : silhouette lisible ? la queue en faucille (3 plumes tubulaires) peut se lire « pattes » de biais → retoucher `girouette.js` si oui.
- (④) Nuages de l'encart : modelé haut-gauche lisible au plomb ; au ciel clair, choisir une couleur de base assez sombre pour que les tons 3-4 restent distincts.
- (⑤) Encart ABSENT au lancement tant que la lettre de Gaston n'est pas venue ; présent dès qu'elle l'est (et au défilé F12).
- (⑤) Clic sur l'encart → onglet étroit contre le bord droit, libellés repliés ; clic sur l'onglet → rouvert ; aucun geste ne part dans le jardin sous le clic.
- (⑤) Composé qui approche avec l'encart replié : le liseré rouge bat autour de l'onglet.
- (⑤) Ciel gris/bas : la brume (bandes claires en bas) est-elle trop blanche ? → base `rampeBrume` (`SkyVignette.Peindre`).
- (⑤) Halo du ciel voilé : anneau lisible sans ressembler à un nuage rond ? → base du halo.

## REPRISE
`/sprint-auto sprint_fenetre_meteo_rose` — reprend au premier tronçon « à faire » (⑥ `06_vue_instruments_cloture.md`).
⑤ fait (encart splats, languette, `SkyPanel.SetDebloquee` à appeler par ⑥ sur la réponse `lettre_action`) — commit du ⑤ à faire par l'orchestrateur.
④ fait (pièces `ciel_*`, `girouette_coq`/`girouette_croix`, `anemometre_mat`/`anemometre_tete` ; famille `ciel` au
rangement JS+C#) — commit du ④ à faire par l'orchestrateur, assets compris (`.png.import` versionnés).
③ fait (pont 0.6.28 : `player.fenetre_meteo/girouette/anemometre`, `lettre_action {id}`, `courrier`
`action {id, libelle}`, op debug `instruments_meteo`). Commit du ③ à faire par l'orchestrateur.
Décision ouverte pour Nico : palier 1 `météo` automatique à la 1ʳᵉ stagnation froid (voir §③ ⚠).
