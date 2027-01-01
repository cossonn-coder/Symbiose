# Sprint OUTILS, LE TEMPS
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_temps_commande.md`](../../../../docs/champs/climat/conception_temps_commande.md). Exigences : EX-18 à EX-21, EX-29, EX-30, EX-35. Dettes : D138 (a), D45, D80 (a), D81 (a)(b) et l'automate qui joue caché, D201 (i)(l), D219 (d), D36 (b) en mesure seule.

| Tronçon | Quoi | Golden | État |
|---|---|---|---|
| `01_la_porte.md` | valeurs commandées, tous les lecteurs (EX-18, 19, 29) | inchangé | à faire |
| `02_le_pont.md` | commande, note, rejeu, mode d'essai (EX-20, 30) | inchangé | à faire |
| `03_panneau_f12.md` | boutons, curseurs, ciel immédiat (EX-21) | inchangé | à faire |
| `04_cartes_du_sol.md` | cartes et info-bulle technique (EX-35) | inchangé | à faire |
| `05_petits_restes.md` | automate, debug, captures, mesure de D36 (b) (EX-35) | inchangé | à faire |

Aucun re-figeage prévu : sans commande, rien ne change. Ni le golden, ni la seconde référence ne doivent bouger.

## Règles communes
- Interfaces : « Interfaces des outils » de `epic_outils/02_exigences.md`. Options, clés et refus ne changent pas.
- Chaque nouveauté a son patch dans `epic_outils/coupures/`.
- Vue : build C# vert, captures par `tools/capture_vm.sh`, regardées. Un fichier au-dessus de 400 lignes de code se scinde.
- Ce qu'une future sauvegarde devra garder (la liste des commandes) : une ligne ici, versée à `/direction`.

## §REPRISE
Rien n'est codé. Prochain geste : tronçon 01.
