# sprint_lames_bornees — D165 sprint A (bornes des lames, scie, coupe-branches)

**Conception** : `docs/joueur/outils/conception_bornes_outils.md` (figée 2026-12-18).
**Suite** : sprint B `sprints/joueur/gestes/sprint_gestes_de_main/` (la main).
**Golden** : INTACT à chaque tronçon (le golden tourne sans joueur).

## Où on en est
- ① moteur FAIT (2026-12-18, non commité par le sous-agent) — golden `bce813af…` INTACT,
  `tests/test_lames_bornees.py` 26/26 ; suites adaptées : `test_deblocage`,
  `test_acquisition_outils`, `bancs/test_acces_gestes`.
- ② pont, ③ vue : à faire.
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

## Tronçons
- ① `01_moteur_lames.md` — registre, bornes, `couper` multi-lames, nommage, coût, déblocage, tests.
- ② `02_pont_lames.md` — protocole : lames multiples, bornes, code de refus, version.
- ③ `03_vue_lames.md` — splats scie/coupe-branches, palette, clignotement rouge, F5.

## §REPRISE
① fait (à commiter par l'orchestrateur). Suite : `02_pont_lames.md`, en tenant compte
de « Écarts / à faire au ② » ci-dessus.
