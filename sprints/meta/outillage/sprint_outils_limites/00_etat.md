# Sprint OUTILS, LES LIMITES
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_memoire_bornee.md`](../../../../docs/perf/run_eternel/conception_memoire_bornee.md). Exigences : EX-1, EX-13 à EX-17, EX-34. Dettes : D206, D170 (désherbage seul), D219 (c), D81 (c).

| Tronçon | Quoi | Golden | État |
|---|---|---|---|
| `01_conflits_et_journal.md` | conflits réglés retirés, journal de l'automate résumé (EX-14, EX-34) | inchangé | à faire |
| `02_graines_qui_vieillissent.md` | âge, force, perte, carnet (EX-16, EX-17) | inchangé : le golden n'a pas de banque de graines | à faire |
| `03_automate.md` | arbres épargnés, Vigueur sans fin en LIBRE (EX-15) | inchangé | à faire |
| `04_mesures_et_vue.md` | pic de mémoire juste, parties gardées, vue, vingt ans (EX-1, EX-13) | inchangé | à faire |

Aucun re-figeage prévu. La seconde référence (`test_golden_jardin`, sprint des preuves 05) ne doit pas bouger non plus au 01. Au 02 et au 03 elle joue un an sans automate : elle ne devrait pas bouger ; si elle bouge, trouver pourquoi avant de la re-figer.

## Règles communes
- Interfaces : « Interfaces des outils » de `epic_outils/02_exigences.md`.
- Chaque nouveauté a son patch dans `epic_outils/coupures/`.
- **Conflits réglés et graines retirés, la mémoire suit le nombre de plantes** : 78 Mo à l'an 1, 88 à l'an 5, 93 à l'an 10, pour 139, 388 et 439 plantes [graine 42, sans automate, une partie]. Entre l'an 5 et l'an 8, 2,7 Mo de plus, épars, surtout les segments des plantes envoyés à la vue : aucune autre liste qui grossit sans fin n'apparaît (`epic_outils/mesures/memoire_ce_qui_reste.txt`). Soit encore environ 1 Mo par an [même partie], au-dessus des 0,5 d'EX-13 : voir comment le test d'EX-13 compte les plantes avant de conclure.
- Une partie de vingt ans dure 25 minutes [VM, six à la fois] : la lancer en arrière-plan, mesurer à l'an 2 pendant le travail. Script d'essai : `epic_outils/mesures/essai_limites.py`.
- Ce qu'une future sauvegarde devra garder (âge des graines, résumé du journal, espèces posées) : une ligne ici, versée à `/direction`.

## §REPRISE
Rien n'est codé. Prochain geste : tronçon 01.
