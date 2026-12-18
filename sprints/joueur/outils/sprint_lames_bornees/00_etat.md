# sprint_lames_bornees — D165 sprint A (bornes des lames, scie, coupe-branches)

**Conception** : `docs/joueur/outils/conception_bornes_outils.md` (figée 2026-12-18).
**Suite** : sprint B `sprints/joueur/gestes/sprint_gestes_de_main/` (la main).
**Golden** : INTACT à chaque tronçon (le golden tourne sans joueur).

## Où on en est
- ① moteur FAIT (2026-12-18, non commité par le sous-agent) — golden `bce813af…` INTACT,
  `tests/test_lames_bornees.py` 26/26 ; suites adaptées : `test_deblocage`,
  `test_acquisition_outils`, `bancs/test_acces_gestes`.
- ② pont FAIT (2026-12-18, non commité) — protocole **0.6.39**, golden `bce813af…` INTACT,
  snapshot JSON comparé avant/après (full s42) : seuls diffs = `gestes_outils`, `bornes_outils`
  ajoutés, `tailler` retiré des listes joueur. `test_sim_server` 396/396 (section 29
  `tests/simserver/lames.py`, 16 checks), `bancs/test_acces_gestes` 65/65 (adapté).
- ③ vue : à faire.
- Échecs ANTÉRIEURS (rouges aussi sur HEAD `41f6b43d`, sans lien) : `bancs/test_bancs_grimpe`,
  `bancs/test_liane_relais`, `bancs/test_nucleation`, `bancs/test_verger_mur`, `test_infobulle_vivant`.

## Décisions clés
- Le joueur arme une LAME et clique un segment : geste unique `couper` ; le moteur
  borne (diamètre), applique, NOMME « taillé » (≤ 2 cm) / « coupé » (> 2 cm).
- Bornes : sécateur ≤ 2 cm, coupe-branches ≤ 4,5 cm, scie sans plafond (placeholders F5).
- Coût ∝ travail (diam / capacité de l'outil), entre FAIBLE et TRÈS ÉLEVÉ.
- Scie + coupe-branches commandés au CATALOGUE (colis). Sécateur garde `bouturer`.
- Hors borne : refus sans dépense ; vue = geste + cible clignotent une fois en rouge.
- Gestes de main (pincer/arracher/deraciner) INCHANGÉS ici → sprint B.

## Constat au code (2026-12-18)
- `OUTIL_DU_GESTE` (`sim/outils.py:201`) = verbe → UN outil ; lu par `outils_objets`
  (armer/refus/ramasser_pour/noter_usage), `outils_usure._objet_du_geste`, et exposé
  au pont (`serialize.py:617`, `player.gestes_outil`) → lu par `world/WorldView.Outils.cs:70`.
- `couper` brut : `tools/simserver/plante_route.py:101` ; `tailler` : même fichier l.143+.
- Chaîne : `sim/actions/deblocage.py:91-92`. Coûts : `sim/actions/couts.py:58-59,123-124`.

## Livré au ① (ce que ② doit savoir)
- Registre `sim/outils.py` : `coupe_branches` (40, ≤ 4,5 cm) et `scie` (45, sans plafond,
  `diam_ref_cm` 15) au catalogue, clé générique `bornes` ; sécateur `gestes =
  ("couper","bouturer")`, borne 2 cm. Clé `fiche` → fiches `coupe-branches`/`scie`
  (`sim/outil_corpus.py`, classées outil via `encyclopedie_types.LAMES`).
- Index : `OUTILS_DU_GESTE` (verbe → tuple d'outils) + `outil_servant(objs, verbe)`
  (en main > porté > possédé hors colis). `ALIAS_GESTE = {"tailler": "couper"}` : la
  façade interne `tailler` reste servie par les lames (automate : ramassage + usure).
  `OUTIL_DU_GESTE` GARDÉ = verbe → 1ᵉʳ outil, pour `serialize.py:617` (② : exposer les listes).
- Façade joueur `sim/actions/coupe.couper(gs, player, plant, eco, *, segment_id, cible,
  garder_bois) -> dict {fait, nom, refus, outil, cout, diam_cm, message}` ; `refus` ∈
  {`borne` (0 dépense), `vigueur`} ; `nom` ∈ {`tailler`,`couper`} déjà consigné par
  `marquer_action` dans la façade. Effet partagé avec `tailler` (`gestes.appliquer_coupe`,
  `gestes.segment_vise`).
- Déblocage : `couper` ET `tailler` ← l'une des 3 lames (`couper` n'est plus déclencheur).

## Écarts / à faire au ② (constat ①)
- `plante_route.py:101` (`couper`) appelle encore `A.tailler(cible="apex")` : à router vers
  `A.couper` (+ `target.segment`, code `borne`, coût = `bilan["cout"]`).
- Verbe pont `tailler` encore routé (exige une lame via l'alias) : à retirer des choix
  joueur (palette/familles `sim/actions/familles.py:32`) au ②/③.
- Maîtrise : `OBJETS_TOUCHES["couper"] = ("taille","sécateur")` statique → une coupe à
  la scie crédite « sécateur » au pont (`maitrise_pont._objets_du_geste`). Le crédit
  « taille » est juste ; créditer la vraie lame = au ② si voulu.
- Message de refus pont « pas l'outil sur toi (secateur) » nomme l'identifiant.

## Protocole livré au ② (forme exacte pour ③)
- `action couper {target: {tile, x_cm, y_cm, segment?}, params: {garder_bois?}}` → `result` =
  `{applied, cost, gain, vigueur, vigueur_max, message, refus, outil, nom, segment}` :
  `refus` ∈ {null, `"borne"` (0 Vigueur, cost 0), `"vigueur"`} ; `outil` = lame qui sert/refuse
  (`secateur`|`coupe_branches`|`scie`, null hors outils incarnés) ; `nom` ∈ {`"tailler"`,`"couper"`,
  null} ; `message` = nom dit par le moteur (« taillé au sécateur : Chêne », « coupé à la scie :
  Chêne », « trop gros pour le sécateur »). Refus de DÉSIGNATION (collet, hors structure, non
  entier) : `applied:false` SANS clé `refus`. Sans `segment` → apex (repli ①).
  Refus amont inchangés : `refus:"outil_absent"`/`"outil_casse"` + `outil_requis`.
- `player.gestes_outils` = {verbe: [outils…]} (ex. `couper: [secateur, coupe_branches, scie]`) ;
  `player.bornes_outils` = {outil: {diam_max_cm (null = sans plafond), diam_ref_cm?}} — statiques.
  `player.gestes_outil` GARDÉ (verbe → 1ᵉʳ outil, string) : la vue actuelle le lit ;
  ③ peut basculer sur `gestes_outils`.
- `tailler` absent de `gestes_debloques`/`debloques_recents`/`gestes_pressentis`/`familles`
  (`tools/simserver/lames_pont.GESTES_INTERNES`, dérivé d'`ALIAS_GESTE`) ; route gardée.
- Maîtrise : `couper` crédite la lame réelle (`fiche_de_lame` → « scie »/« coupe-branches »,
  sinon « sécateur »), via `maitrise_pont._objets_du_geste(verb, lame)`.
- **Pour ③** : la vue envoie AUJOURD'HUI `couper` sans segment (→ apex) et `tailler` au segment :
  ③ doit envoyer `couper` + `target.segment` (clic souris) et clignoter sur `refus == "borne"`.
- Reste ouvert (hors kickoff ②) : message amont « pas l'outil sur toi (secateur) » nomme encore
  l'identifiant (`outils_pont.refus_sans_outil`).

## Tronçons
- ① `01_moteur_lames.md` — registre, bornes, `couper` multi-lames, nommage, coût, déblocage, tests.
- ② `02_pont_lames.md` — protocole : lames multiples, bornes, code de refus, version.
- ③ `03_vue_lames.md` — splats scie/coupe-branches, palette, clignotement rouge, F5.

## §REPRISE
① commité (`fa50ef0c`), ② fait (à commiter par l'orchestrateur). Suite : `03_vue_lames.md`,
en s'appuyant sur « Protocole livré au ② » ci-dessus.
