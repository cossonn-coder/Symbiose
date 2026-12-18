# sprint_lames_bornees — D165 sprint A (bornes des lames, scie, coupe-branches)

**Conception** : `docs/joueur/outils/conception_bornes_outils.md` (figée 2026-12-18).
**Suite** : sprint B `sprints/joueur/gestes/sprint_gestes_de_main/` (la main).
**Golden** : INTACT à chaque tronçon (le golden tourne sans joueur).

## Où on en est
Conçu, prêt pour `/sprint-auto`. Aucun tronçon exécuté.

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

## Tronçons
- ① `01_moteur_lames.md` — registre, bornes, `couper` multi-lames, nommage, coût, déblocage, tests.
- ② `02_pont_lames.md` — protocole : lames multiples, bornes, code de refus, version.
- ③ `03_vue_lames.md` — splats scie/coupe-branches, palette, clignotement rouge, F5.

## §REPRISE
Lancer `/sprint-auto sprint_lames_bornees` (tronçon ① d'abord).
