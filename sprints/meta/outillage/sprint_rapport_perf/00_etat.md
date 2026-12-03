# sprint_rapport_perf — D147 outillage du rapport perf F5

**État** : conception FIGÉE le 2026-12-03 (`/conception D147`, accord Nico) — prêt pour `/sprint-auto`.
Conception : `docs/meta/outillage/conception_rapport_perf.md` (décisions R1-R9, forme cible du rapport §3).
Golden attendu : **`bce813af…` INTACT partout** (rien dans le tick moteur ; pont touché au ① seulement).

## Décisions clés (détail : conception §2)
- **Contaminé** = attente (mur − CPU) > 25 % OU charge ≥ 85 % [seuils non calibrés]. 3 pires PROPRES
  détaillés + 3 pires contaminés en une ligne (le top-5 par durée seule laissait les contaminés éjecter les
  propres) ; médiane + p95 sur 52 semaines.
- Espèces : total par tuile + 3 dominantes. **Chronique sur Maj+C**, sortie du rapport C.
- Rendu par palier visité (on ignore ~2 s après un changement de palier) + précuisson par famille.
- Planche ancien ↔ splats sur la VM : ×1→×32, plantes / maison-structures / sol / faune-champignons,
  icônes exclues ; ancien cassé = noté, pas réparé.

## Tronçons
| # | Kickoff | Contenu | État |
|---|---|---|---|
| ① | `01_serveur_ticks.md` | Python : classification, 2 classements, fenêtre, espèces compressées, pont +1 | **fait** (2026-12-03, non commité) |
| ② | `02_vue_rapport.md` | C# : rapport C recentré, Maj+C, rendu par palier, précuisson par famille | **fait** (2026-12-03, non commité, F5 différé) |
| ③ | `03_planche_comparaison.md` | banc capture VM, 24 PNG composés dans Godot + constats ; clôture | à faire |

## Notes d'exécution
(à remplir par chaque tronçon : clés du pont réellement livrées, écarts, mesures)

**① (2026-12-03)** — pont **0.6.27**, golden `bce813af…` intact, snapshot inchangé (seul `perf_report` bouge).
- Module neuf `tools/simserver/perf_fenetre.py` (46 LDC) : `contamine(ms_tick, mesure)`, `ATTENTE_MAX=0.25`,
  `CHARGE_MAX_PCT=85`, `p95()` (rang `ceil(0,95·n)`), `SuiviTicks` (2 `WorstTicks` K=3 + deque 52).
  `perf.WorstTicks` gagne `persister=` (False pour les contaminés). `commands.py` : `self._ticks` remplace `self._worst`.
- Clés `perf_report` livrées : `fenetre` = `{taille: 52, toutes: {n, mediane_ms, p95_ms}, propres: {n, mediane_ms,
  p95_ms}, contamines: <int>}` (valeurs None si n=0) ; `propres`, `contamines` (listes de dumps complets, K=3) ;
  `worst` (= `propres`, compat — au ② de juger) ; `annees`, `chronique`, `current` inchangés hors compression.
- Chaque dump + `current` : `par_espece` **retiré** → `dominantes` `[[nom, n]]` ×≤3 + `n_especes`.
  ⚠️ `WorldView.PerfReport.cs:127` lit encore `d["par_espece"]` : **la touche C casse tant que le ② n'est pas fait**
  (pas de F5 entre ① et ②). Autre lecteur trouvé : `tests/simserver/noms.py` (test du pont) → **adapté** à
  `dominantes` plutôt que de garder la clé (le garder annulait R4 ; c'était un test, pas une vue).
- `tests/test_perf_sonde.py::test_rapport_serveur` lisait `worst[0]` : sur VM chargée tous les ticks peuvent être
  contaminés → lit désormais `(propres + contamines)[0]`. Son `test_calcul_et_phase` (CPU > 300 ms sur une boucle de
  400 ms) échoue sur VM chargée [charge ~6, mesuré 230 ms] : fragilité préexistante, sans lien avec ①.
- Versions figées 0.6.26 → 0.6.27 dans `tests/simserver/{conteneurs,delta,structures,voix}.py`.
- Test neuf `tests/test_perf_rapport.py` (bornes 24/26 %, 84/85 %, machine None, 5 contaminés + 2 propres, p95, serveur).

**② (2026-12-03)** — vue seule, golden `bce813af…` intact, `dotnet build` 0 avertissement.
- `WorldView.PerfReport.cs` (215 LDC) : lit `fenetre` / `propres` / `contamines` / `dominantes`+`n_especes` (plus
  `par_espece` ni `worst` ; clé absente → bloc omis). Ordre §3 : en-tête → ticks 52 sem. → PROPRES (détail,
  « tuiles … · dominantes : A×n … (N espèces) ») → CONTAMINÉS (1 ligne : durée, attente %, charge %, coupable =
  max(Godot, autres)) → rendu par palier → précuisson par famille → état courant → bilan par an. Chronique SORTIE.
  `CopierChronique()` (Maj+C, `Controls.cs`) ; `CopierRapport(texte, message)` gagne un message HUD optionnel ;
  aide F1 (`Hud.cs`) mentionne Maj+C.
- `WorldView.PerfPaliers.cs` (neuf, 56 LDC) : accumulateur par index de `ZoomSteps`, changement détecté en comparant
  `_zoomIndex` à l'image précédente, `PalierIgnoreSec = 2.0` [non calibré] (fenêtre ouverte avant la fin du délai
  jetée), p95 sur les moyennes des fenêtres ~1 s (≤ 3600/palier, anneau). Branché dans `MesurerPerfRendu`.
- `visuals/PrecuissonFamilles.cs` (neuf, 34 LDC). **Prémisse du kickoff corrigée** : `SplatPlanches` et
  `AtlasPages` sont 100 % plantes (seuls PlantRenderer.Splats*/PlantBaker y touchent) — seul `PiecesSol.Octets`
  mélange ; sous-total par famille tenu aux 2 points +/− de `PiecesSol.JeuDe`, famille par NOM de jeu
  (`maison*`/`structures_*`, `faune_*`/`carpo_*`/`planche_*`, `litiere_*`/`traces_sol`/`bois_mort`/`eclaboussures`,
  reste = « autres » = météo). Ligne de contrôle « somme des familles = total » (sinon ÉCART affiché).
- **Trou de mesure vu, non corrigé** (interdit de toucher le budget) : `StructuresSplats._bois` et `_paves`
  (voile, filet) créent leurs `ImageTexture` hors `PiecesSol.JeuDe` → **non comptés dans `BudgetCuisson.Courant`**.
- Banc : `tools/capture_vm.sh -e SEC` → `--capture-rapport=SEC` imprime le rapport C entre `[RapportC]`…`[/RapportC]`.
- Banc VM fait (`-b full -l 3 -e 25 -n 280`, charge ~7,5) : 7 paliers listés ×0,5→×32, « somme des familles =
  total » (179 Mo : plantes 32 · maison/structures 34 · sol 87 · faune/champignons 26), aucun bloc chronique, 0 contaminé
  sur 12 ticks. Vu en passant : précuisson relevée à ×32 = 1436 Mo > budget 1024 [VM, n=1] (dépassement par les
  planches, déjà documenté dans BudgetCuisson) — donnée pour D145.
- `worst` reste servi par le pont (plus lu par la vue) : à retirer au prochain passage dans `commands.py`.

## §REPRISE
Lire `CLAUDE.md` + ce fichier + le kickoff du premier tronçon « à faire » (①② faits → **③**
`03_planche_comparaison.md`). Lancer : `/sprint-auto sprint_rapport_perf`.
