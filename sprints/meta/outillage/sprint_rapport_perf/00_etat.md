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
| ② | `02_vue_rapport.md` | C# : rapport C recentré, Maj+C, rendu par palier, précuisson par famille | à faire |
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

## §REPRISE
Lire `CLAUDE.md` + ce fichier + le kickoff du premier tronçon « à faire » (① fait → **②** `02_vue_rapport.md`, qui doit
lire `dominantes`/`n_especes` au lieu de `par_espece`). Lancer : `/sprint-auto sprint_rapport_perf`.
