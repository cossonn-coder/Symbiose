# Sprint OUTILS, LES LIMITES
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_memoire_bornee.md`](../../../../docs/perf/run_eternel/conception_memoire_bornee.md). Exigences : EX-1, EX-13 à EX-17, EX-34. Dettes : D206, D170 (désherbage seul), D219 (c), D81 (c).

| Tronçon | Quoi | Golden | État |
|---|---|---|---|
| `01_conflits_et_journal.md` | conflits réglés retirés, journal de l'automate résumé (EX-14, EX-34) | inchangé | à faire |
| `02_graines_qui_vieillissent.md` | âge, force, perte, carnet (EX-16, EX-17) | inchangé : le golden n'a pas de banque de graines | à faire |
| `03_automate.md` | arbres épargnés, Vigueur sans fin en LIBRE (EX-15) | inchangé | à faire |
| `04_mesures_et_vue.md` | pic de mémoire juste, parties gardées, vue, vingt ans (EX-1, EX-13) | inchangé | à faire |

Relu contre le code le 2027-01-02 (scrummaster).

Aucun re-figeage prévu, ni du golden (`5c8dec87…`), ni de la seconde référence (`79a8238d…`), à aucun tronçon : elle joue un an au pont, sans automate et sans semer. Si elle bouge, trouver pourquoi avant de la re-figer. Les deux d'un coup, 40 s [VM, une fois] : `python3 -B tools/verif/references.py`.

## Règles communes
- Interfaces : « Interfaces des outils » de `epic_outils/02_exigences.md`.
- Chaque nouveauté a son patch dans `epic_outils/coupures/`.
- **Conflits réglés et graines retirés, la mémoire suit le nombre de plantes** : 78 Mo à l'an 1, 88 à l'an 5, 93 à l'an 10, pour 139, 388 et 439 plantes [graine 42, sans automate, une partie]. Entre l'an 5 et l'an 8, 2,7 Mo de plus, épars, surtout les segments des plantes envoyés à la vue : aucune autre liste qui grossit sans fin n'apparaît (`epic_outils/mesures/memoire_ce_qui_reste.txt`). Soit encore environ 1 Mo par an [même partie], au-dessus des 0,5 d'EX-13 : voir comment le test d'EX-13 compte les plantes avant de conclure.
- **Calculs longs** : voir « Lancer un calcul long ». Pendant le travail, mesurer à l'an 2 (environ 1 minute [VM, deux à la fois]).
- Numéro du pont : `ENGINE_VERSION`, `tools/simserver/version.py`, 0.6.71 au 2027-01-02 ; un numéro au 01 et un au 02, chacun avec sa note.
- Ce que le joueur gagne ou perd est écrit en tête de chaque kickoff. Une perte qui n'y est pas se dit dans le rapport.
- Ce qu'une future sauvegarde devra garder (âge des graines, résumé du journal, espèces posées) : une ligne ici, versée à `/direction`.

## Lancer un calcul long
Une commande au premier plan est coupée à dix minutes. Un agent qui rend la main pour attendre sa tâche de fond passe pour fini, et n'est plus surveillé (D203 p). Donc : détacher le calcul, puis l'attendre au premier plan par tranches de neuf minutes, sans rendre la main. Essayé le 2027-01-02 sur deux parties de deux ans.

Une partie (ici graine 42, vingt ans), depuis `data/code` ; en lancer une par graine, six au plus à la fois :
```
mkdir -p /tmp/symbiose_limites
setsid nohup sh -c 'echo $$ > /tmp/symbiose_limites/g42.pid; exec python3 -B ../../sprints/meta/outillage/epic_outils/mesures/essai_limites.py 0 42 20' > /tmp/symbiose_limites/g42.txt 2>&1 < /dev/null &
```
Attendre, autant de fois qu'il faut, avec `timeout` de l'outil à 600000 ; sortie 124 = pas fini, 0 = fini :
```
timeout 540 tail --pid=$(cat /tmp/symbiose_limites/g42.pid) -f /dev/null
```
- Une ligne tous les deux ans dans le `.txt` : un calcul qui n'écrit plus se voit. Fini sans la ligne de l'an 20 = planté, lire la fin du fichier.
- Le calcul survit à l'agent : noter ici les fichiers et l'heure dès le lancement. Un agent neuf les relit, il ne relance pas.
- Premier argument toujours `0`, « le jeu tel quel ». `1` imite les limites par-dessus le code : sans objet dès qu'elles sont codées.
- Ne pas changer le moteur pendant qu'une partie démarre, et ne pas mesurer de temps en même temps.
- `suites.py` en entier dure environ 610 s [VM, une fois] : même méthode, son bilan est la dernière ligne et sa sortie se lit dans le fichier.

## §REPRISE
Rien n'est codé. Prochain geste : tronçon 01.
