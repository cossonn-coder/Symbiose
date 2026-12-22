# ② Point de flétrissement : les plantes ne vident plus le sol (moteur)

**Lire** : `CLAUDE.md`, `00_etat.md`, conception §3 point 4. Dépend de ①.

**Objectif** : aucune plante ne tire l'eau d'un plot sous `FLETRISSEMENT = 0.10`.

**Fichiers** :
- `data/code/fields/ecofields/constants.py` : `FLETRISSEMENT`, commenté (pourquoi 0,10 et pas par texture).
- `fields/ecofields/uptake.py` (`plant_uptake`) : pour `humidite` SEULEMENT, prélèvement ≤
  `max(0, h − FLETRISSEMENT)`. Aujourd'hui `UPTAKE` ne contient que l'eau ; écrire la condition quand même.
- `sim/effects/resolution.py` (`inject_field`, cible `local`) : une part NÉGATIVE sur `humidite` est bornée
  de même, plot par plot ; part nulle → pas de mutation. C'est l'effet des Poacées
  (`plants/base/familles.py`, `amount −0.06`, redéclaré par le seigle dans `mulch_sources.py`) : ne pas
  changer sa valeur. `sim` importe `fields` : sens autorisé.

**Point ouvert à trancher au code** : les pots appellent aussi `plant_uptake` (`world/container.py`). Vérifier
que `test_conteneur` et l'effet nain restent verts ; sinon, exempter les pots et le consigner.

**Ce que ça ne fait pas** : l'évaporation peut encore descendre sous 0,10. La soif existe toujours
(stress sous 0,15, embolie) : le chêne tolérant/sensible du banc `test_banc_stress_au_bilan` doit garder
ses verdicts.

**Golden : RE-FIGEAGE AUTORISÉ, ANNONCÉ** seulement si un plot du smoke passe sous 0,10 ou porte une Poacée
sur sol sec ; sinon il reste celui de ①. Consigner lequel des deux.

**Tests** : `tests/test_reserve_sol.py` (suite) : absorption bornée ; plusieurs graminées sur un même plot
sec s'arrêtent à 0,10 ; un sol humide est bu comme avant.
Attention : plusieurs mutations calculées dans le même tick sur le même plot peuvent chacune voir le même
stock. Borner à l'APPLICATION si c'est le cas, pas seulement au calcul (le prototype ne bornait qu'au calcul).

**Mesure d'effet** (obligatoire) : `full`, seed 7, 78 semaines : part de plots < 0,15 de la tuile NO, avant/après
(prototype complet : 55 % → 0 % à l'été de l'an 2 [seed 7, n=1]).
