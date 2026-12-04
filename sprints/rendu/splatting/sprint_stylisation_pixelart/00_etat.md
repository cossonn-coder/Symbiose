# Sprint STYLISATION PIXEL-ART « style tomate » (suite D145) — état partagé

**État** : conception **FIGÉE le 2026-12-04** → prêt pour `/sprint-auto sprint_stylisation_pixelart`.
Conception : `docs/rendu/splatting/conception_stylisation_pixelart.md`. Golden attendu : **`bce813af…` INTACT
partout** (vue + outillage de cuisson ; `data/code/` et pont jamais touchés). Clôt `sprint_passe_pixelart` à ③.

## Décisions clés (détail : conception §2)
S1 style tomate pour toutes les familles splats · S2 pas de contour, filtre majoritaire retiré · S3 soleil cuit
FIXE AU MONDE (sud ~45°), 4 orientations de vue cuites · S4 ombres au sol fixes en silhouette · S5 ×16/×32 =
agrandissement pur · S6 pixel 2 px écran (×0,5, ×1) puis 4 px (×2→×8) ; densité de cuisson max ×4 · S7 petits
objets taille nature.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_cuiseur_style_tomate.md` — cuiseur + famille témoin feuilles + mesure → PORTE DE DÉCISION | à faire |
| ② | `02_vue_densite_orientations.md` — table densité, atlas par orientation, shaders ton → palette | à faire |
| ③ | `03_recuisson_plantes.md` — toutes les pièces de plantes, purge ×8 | à faire |
| ④ | `04_recuisson_decor_faune.md` — maison, structures, lisière, sol, faune, carpophores | à faire |
| ⑤ | `05_ombres_silhouette.md` — ombres portées en silhouette, soleil fixe | à faire |
| ⑥ | `06_vue_cloture.md` — planche jeu vs maquette, F5, docs, dette, clôture passe_pixelart | à faire |

## §REPRISE
Lire `CLAUDE.md` + ce fichier + la conception, puis le kickoff du premier tronçon « à faire ». Après chaque
tronçon : journal ci-dessous, golden, commit. Porte de décision au ① (temps de cuisson).

## Journal des tronçons
(vide)

---
# Historique de la conception (phase A, 2026-12-04)

## Matière de départ
- Planche D147 : `sprints/meta/outillage/sprint_rapport_perf/planche/` (ancien | splats, ×1→×32).
- Planche ③ : `sprints/rendu/splatting/sprint_passe_pixelart/planche/`.
- Grilles faites main (référence de beauté) : `visuals/icones/Icones*.cs` (16×16, alphabet `Palette16.Maitre`,
  contour K, 2-3 tons par matière). Anciens carpophores : `visuals/CarpophoreStyles.cs` (silhouette + 3 couleurs).
- Échelle : 0,39 px de dessin/cm × zoom de densité (`WorldView.Projection.cs`), affiché ×2 à l'écran.

## Diagnostic (agent, à confirmer par Nico)
- Ancien amanite à ×4 ≈ 11 px de dessin de large ; splats ≈ 60 [lecture à l'œil de la planche, n=1].
  Le pixel-art se lit quand un objet a PEU de pixels de dessin et que chacun est décidé.
- Deux causes : (1) trop de pixels par objet (densité = zoom jusqu'à ×8) ; (2) pixels non décidés
  (modelé continu quantifié → moucheté, bords mous, détails trop petits et trop nombreux).
- ③ n'a traité que (2) en surface (filtre) ; le contour 1 px à densité ×8 est trop fin pour se voir.

## Décisions Nico (2026-12-04)
- **Pas d'ASCII** : toute maquette se montre en image (PNG dans `maquettes/`, générées par un script de
  scratchpad, non versionné ; à re-coder dans `tools/` si on le garde).
- **But** : des formes reconnaissables avec PEU de pixels, pas la plus haute résolution possible.
- **Modèle « Paint »** : zoomer grossit le pixel à l'écran et montre moins de monde ; chaque palier ajoute
  SES détails ; ×32 ne pèse pas plus (moins à l'écran, moins en RAM).
- **Contour NOIR retenu** (K = `MaitreSombre` 2e3038). ⚠️ contredit le brief `etude_brief_da_16bits.md`
  (règle 7 + interdits « jamais noir ») : Nico tranche, le brief sera amendé en phase B. Cohérent avec son
  F5 du 2026-10-26 (« modèle de DA = palier ×1 avec contour noir »).

## Proposition en discussion (2026-12-04, 2ᵉ tour)
- Taille du pixel de dessin par palier (px internes, ×2 à l'écran) : ×1 1 · ×2 2 · ×4 2 · ×8 2 · ×16 3 · ×32 4.
  → densité de dessin 1 · 1 · 2 · 4 · 5,3 · 8 ; ×32 = la densité ×8 d'aujourd'hui, ×4/×8 = 4× moins
  [calcul, non mesuré]. Seul palier sans détail ajouté : ×2 (= ×1 agrandi). Une seule taille de pixel par
  palier pour tout l'écran (pas de mélange de tailles).
- Détails par palier montrés : amanite (verrues 1→8, lamelles ≥×8, anneau+volve ≥×8, stries ≥×32) ;
  rameau d'aulne (nervure ≥×8, secondaires ≥×16, dents ≥×32, vert nuit entre feuilles, noir autour) ;
  mur (fissure ≥×8, chanfrein+éclat ≥×16, lichen ≥×32). Aplats, 3 tons + éclat, jamais de grain aléatoire.
- Maquettes : `maquettes/1_amanite_paliers.png`, `2_feuilles_paliers.png`, `3_mur_paliers.png`,
  `4_actuel_vs_cible_x8.png` (gauche = splats actuels ×8, droite = cible ×8 à taille nature).
- Constat : les champignons du jeu sont dessinés ~3× plus grands que nature (ancien comme splats).

## Maquette du jardin full (3ᵉ tour, 2026-12-04, demande Nico « je ne peux pas décider en l'état »)
- `maquettes/jardin_x0_5.png` … `jardin_x32.png` : VRAI monde full (snapshot pont, été an 1, sem. 24,
  183 plantes), centré (1000,1500) cm devant la porte sud, rendu par `maquettes/outil/jardin.py` (Python pur,
  hors moteur, ~1,5 min les 7 paliers). Pixel = 2·f px écran, f = 1,1,2,2,2,3,4 (×0,5→×32).
- Règle de détail démontrée : un détail de taille-monde fixe n'apparaît que s'il fait ≥ 2 px de dessin
  (mottes ×1+, cailloux ×4+, grains ×16+, fissures/lichen des moellons) → chaque palier ajoute les siens.
- Contour noir sur chaque objet (plantes, maison, champignons) ; vert nuit entre feuilles ; sol sans contour.
- Synthétique : 3 amanites (×3 nature) au pied du pommier. Limites de l'OUTIL (pas du style) : houppiers
  clairsemés (feuilles posées en bout de rameaux seulement), formes d'herbacées génériques, pas de faune,
  d'ombre ni de paillis.

## Verdict Nico sur la maquette jardin v1 (2026-12-04)
- ✅ ×0,5, ×1, ×2 bien ; ✅ sol bien ; ✅ liserés noirs aimés.
- ❌ dès ×4 « dessin d'enfant pas très doué » (champignons, tronc, tournesols) ; ×8 « carrément moche » :
  têtes de tournesol pas attachées aux tiges, champignons ultra laids.
- ❌ RÈGLE : **jamais de grande zone de couleur unie sur un être vivant ou un ensemble géologique** (tolérée
  pour un ciel sans nuages) → textures PARTOUT (tronc, porte, pierre…).
- ❌ Images trop aplaties : **le volume des splats était bien**, à garder.
- ❌ ×16/×32 = « juste un zoom du ×8 » → ils doivent apporter de vrais détails (pixel qui ne grossit plus).
- Bug outil : pan nord du toit non dessiné.
→ v2 LIVRÉE (`maquettes/jardin_v2_x*.png`, outil `maquettes/outil/jardin2.py`, v1 gardée pour comparaison) : f = 1,1,2,2,2,2,2 (pixel 4 px écran dès ×2), modelé 5 tons + tramage ordonné sur les seules
  transitions, écorce/grain du bois/grain de pierre/ardoises/graines du tournesol, champignon modelé (verrues en bosses, lames, anneau, volve), tête de tournesol au bout de la tige
  (pétales séparés + graines en spirale), pan nord du toit, sol marbré dès ×8. Limite connue : le tramage
  ordonné fait des hachures verticales dans les ombres à ×32 (volve). En attente du verdict Nico.

## Questions ouvertes (posées 2026-12-04, 2ᵉ tour — en attente du verdict sur la maquette jardin)
1. Les maquettes sont-elles la bonne cible ?
2. Table de taille du pixel par palier ci-dessus OK (×2 = ×1 agrandi) ?
3. Petits objets (champignons, bêtes) : garder l'exagération de taille, ou taille nature ?
Ensuite : fabrication (splats contraints / grilles / hybride) famille par famille ; sort de ④-⑥.

## Verdict Nico sur v2 (2026-12-04)
- ❌ dès ×4 toujours moche. ✅ murs mieux, ✅ tronc mieux, terre passable ; feuilles bof ; fleurs NON ;
  champignons « horribles, ça marche pas ».
- Regret : pas d'animaux, ni d'événements au sol, ni de météo sur la maquette.
- Demande : splats et v2 côte à côte → `maquettes/splats_vs_v2_x*.png` (gauche = jeu actuel capturé VM
  `capture_vm.sh -b full -c 1000,1500 -w 14 -v 0 -l 4 -n 320`, droite = v2). ⚠️ cadrage non identique : la
  planche `-l` du jeu vise le houppier du pommier (en hauteur), la maquette le sol devant la porte ; et le
  jeu est en semaine 11, la maquette en semaine 24.
- Lecture agent : les paliers ≥ ×4 sont là où le pixel-art « dessiné par règles » échoue ; les splats y
  gardent volume et forme. Piste à proposer : pixel-art jusqu'à ×2, splats (avec contour noir + rampes)
  dès ×4 — à faire trancher par Nico.

## Décisions Nico (2026-12-04, 2ᵉ session)
- **Stratégie par palier retenue (sous réserve de la planche à cadrage identique)** : pixel-art dessiné (style v2)
  de ×0,5 à ×2 ; **splats dès ×4**, avec contour noir + couleurs ramenées à la palette 16-bits + texture sur les
  grands aplats (règle « jamais de grande zone unie »). Rationale : au-delà de ~10 px de dessin par objet, le
  dessin par règles fait du « dessin d'enfant » ; les splats tirent le volume de la vraie géométrie.
- **Petits objets à taille NATURE** (champignons, bêtes) : fin de l'exagération ×3 ; on les découvre en zoomant.
- Demande : refaire la planche splats | v2 **au même cadrage** (même lieu, même semaine) avant de graver.

## Nouvelle cible Nico (2026-12-04, 2ᵉ session) : « le style de la toute première tomate »
- Nico : la 1ʳᵉ image splats (`docs/rendu/splatting/prototype/tomate_final.png`, ink-studio, 2026-11-20) était
  « magnifique » → **toutes les images doivent être dans ce style**. Prend le pas sur le choix « splats dès ×4 »
  ci-dessus (à reformuler en conséquence).
- Mesures sur le prototype [lecture des PNG, n=1 plant] : rendu interne 225×155 px agrandi ×4 à l'écran
  (`tomate_final`) ; `tomate_zoom` = la MÊME image interne agrandie ×10 → zoom « Paint » pur. Le plant fait
  ~134 px internes de haut ≈ la densité du palier ×4 du jeu, mais pixel affiché 4 px écran (jeu : 2).
  Réglages ink-studio : `dither 0.25`, `detail 20`, soleil `sunK 0.6` ; fond sombre ; pas de contour noir.
  (⚠️ corrigé : `radius 4` est le rayon de la SCÈNE, pas la taille des splats.)
  La cuisson du jeu (`tools/splat/cuire.js:126`) est en `dither 0`, à la densité du palier.
- Lecture agent : la beauté tient à (1) peu de pixels mais chacun gros, (2) soleil réel cuit → amas de
  couleur nets, ombres propres, (3) modelé 3D vrai, (4) léger tramage. Tensions à trancher : contour noir (absent du
  prototype) ; « ×16/×32 = vrai détail » (le zoom du prototype est un agrandissement pur).

- Nico tranche : contour noir oui/non et ×16/×32 (agrandissement pur vs recuisson plus fine) **à voir sur
  maquette** (les deux variantes) ; livrable = **coin de jardin refait dans ink-studio** comme le prototype
  (mur, pommier, tournesols, amanites taille nature, sol), paliers ×1→×32, sans toucher au jeu.

## Maquette « style tomate » LIVRÉE (2026-12-04, 2ᵉ session) — en attente du verdict Nico
- `maquettes/tomate_x*.png` : coin de jardin refait en splats ink-studio (scène `maquettes/outil/coin_tomate.js`,
  lanceur `rendre_coin.js` : scène préparée 1 fois ~4 min, ~1 min par vue [VM, n=1]). Mêmes réglages que le
  prototype (soleil réel `sunK 0.6`, `dither 0.25`, `radius 4`) ; échelle du jeu vérifiée (mur 4,8 m = 380 px à ×1).
  Pixel écran par palier : ×0,5/×1 = 2, ×2→×8 = 4. ×16/×32 en 2 variantes : `_agrandi` (pixel 8/16, zoom Paint
  pur) et `_recuit` (pixel 4, recalculé plus fin). Gros plans ×8 : `_tournesol`, `_mur`. ×4→×32 visent les amanites
  (taille nature) au pied du pommier.
- ⚠️ Variante contour noir RATÉE : `world.outline` n'a eu aucun effet (images identiques) → à refaire.
- Limites de la SCÈNE (pas du style) : tronc et pierres sans texture (écorce/grain non modélisés), houppier
  clairsemé, pas de faune ni météo.
- Constat technique : la cuisson du jeu éclaire SANS soleil (`tools/splat/cuire.js` `sunK = 0`, `dither 0`,
  ambiant seul) ; le prototype a un vrai soleil → piste n°1 de l'écart de beauté.
- Planche annexe : `maquettes/meme_cadrage_x*.png` (gauche jeu actuel capturé VM `-z N -c 1000,1500 -w 14`,
  droite maquette v2, centre 960×540 natif des deux).

## Verdict Nico sur la maquette « style tomate » (2026-12-04)
- ✅ **Style tomate retenu** (« beaucoup mieux »), pour tous les paliers.
- ✅ **×16/×32 = agrandissement pur** (zoom Paint de l'image ×8, quitte à être plus pixelisé et moins lourd).
  **Recuisson plus fine ÉLIMINÉE.**
- ✅ **Pas de contour noir** tant que le rendu est homogène (annule la décision « contour noir retenu » ; le
  brief `etude_brief_da_16bits.md` n'a donc plus à être amendé sur ce point).
- ❌ Bug maquette : `tomate_x8_mur.png`, capitule de tournesol en partie effacé devant la porte. Vérifié : la
  porte n'y est pour rien (rendu `SYM_SANS_PORTE=1` : mêmes pétales manquants) ; défaut de la scène ink-studio
  de ce seul tournesol, cause non trouvée. Le jeu cuit chaque organe seul → ce type de défaut n'y passe pas.
- ❓ Nico : les **ombres** de la maquette sont bien plus belles que celles du jeu — peut-on les obtenir en jeu ?

## Ombres (question Nico, analyse agent 2026-12-04) — en attente d'arbitrage
- Jeu : ombre au sol = 1 capsule translucide par plante (`visuals/PlantShadow.cs`) ; modelé = 8 orientations
  ÉCRAN, ±1/2 ton (`visuals/palette_indexee.gdshader`) ; cuisson sans soleil (`cuire.js` `sunK = 0`).
- Maquette : silhouettes projetées, modelé par normale 3D, ombre feuille sur feuille.
- Proposé : (1) ombre au sol en silhouette (chaque organe redessiné sombre, aplati et décalé selon sa hauteur ;
  couche mémorisée recalculée par pas de soleil de 2°) ; (2) modelé sur normale 3D (recuisson ~3 h) ;
  (3) ombre feuille sur feuille : (a) soleil FIXE cuit (reco) ou (b) soleil mobile, sans cette ombre.
  Question posée à Nico : (a) ou (b).
- ✅ **Nico : (a) soleil FIXE cuit dans les pièces** (« déjà un gros boulot »). Soleil mobile + ombres recalculées
  = besoin d'une carte graphique → reporté (nouveau PC), à verser en dette/backlog en phase B.
- Conséquence agent : avec le soleil cuit, le modelé du shader par 8 orientations devient superflu (le ton cuit
  porte déjà la lumière) → le point (2) « normale 3D » tombe ; le shader ne garde que ton → palette.

## Décisions Nico (2026-12-04, suite) — cadre du sprint
- **Soleil cuit FIXE AU MONDE (sud)**, pas à l'écran → chaque pièce cuite pour les **4 orientations de vue** (D35) ;
  vue de dos = contre-jour assumé. Hauteur ~45° à caler sur planche [choix agent].
- **Ombres au sol FIXES**, du même soleil que le modelé. Le moteur calcule toujours les vraies ombres (LightField,
  simulation intacte) ; ombres visuelles mobiles = **évolution ultérieure avec carte graphique** (dette/backlog).
- Défauts agent (annoncés, non contestés) : shader réduit à ton → palette (fin du modelé par 8 orientations) ;
  densité de cuisson c(z) = z pour z ≤ 1, z/2 pour 2 ≤ z ≤ 8 (pixel 4 px écran dès ×2), ×16/×32 = cuisson ×4
  agrandie ; `passe_pixelart` close à ③ (contour + filtre majoritaire retirés ; ④⑤ en dette, stash conservé) ;
  toutes les familles splats passent au style (icônes de gestes faites main exclues).

