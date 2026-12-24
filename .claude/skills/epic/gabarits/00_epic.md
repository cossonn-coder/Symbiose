# EPIC <NOM> — état
<!-- Gabarit. Seul fichier d'état de l'epic. Exemple rempli : à remplacer. -->
**Étape** : 3. Dérouler (1 Cadrer · 2 Concevoir · 3 Dérouler · 4 Recette)
**Accords de Nico** : cadre le 2026-01-05 ; conception figée le 2026-01-07 ; recette : en attente.
**Page** : pas encore publiée
**Départ** : pas encore codé
<!-- Au premier codeur : `commit` du jeu d'avant l'epic, lu par `tools/verif/releve_epic.py`. Ne change plus ensuite. -->
<!-- Après la première publication : `slug` et adresse. Page privée, faite par `tools/verif/page_epic.py` (voir /epic, « La page »).
     Ligne facultative, affichée en petit sur la page : « **Note de page** : … ». -->

## Dettes liées
<!-- Rempli au tout début du cadrage : toutes les dettes ouvertes qui touchent le sujet, quel que soit leur thème. -->
| Dette | Dans l'epic ? | Pourquoi |
|---|---|---|
| D00 terre qui sèche trop vite | dans | c'est le but ; se ferme à la recette |
| D01 flaques invisibles | en partie | la couleur de la terre seulement ; le reste demeure en dette |
| D02 crue de la rivière | dehors | autre système |

## Sprints, dans l'ordre
<!-- Lu par script : première cellule = nom du dossier de sprint, entre accents graves.
     État : à faire | en cours | à vérifier[, n] | correction n | à trier | conforme | bloqué (<état d'avant>) ; n = corrections faites. -->
| Sprint | Dossier | État | Commit de départ |
|---|---|---|---|
| `sprint_exemple_reserve` | `sprints/champs/sol/sprint_exemple_reserve/` | en cours | `abc1234` |
| `sprint_exemple_vue` | `sprints/rendu/sol/sprint_exemple_vue/` | à faire | |

## Découvertes triées
| Découverte | Où va-t-elle |
|---|---|
| Le paillis ne freine pas l'évaporation sous un arbre | dans l'epic : sert EX-2, `sprint_exemple_reserve` |
| Le puits est mal éclairé la nuit | dette |
| (décision figée contredite) | arrêt, question à Nico |

## À regarder à la recette
<!-- Rempli par /sprint-auto. Première cellule : UC-n ou « hors use case », jamais un nom de sprint. -->
| Use case | À regarder | Vient de |
|---|---|---|
| UC-1 | la terre arrosée ne doit pas paraître boueuse | `sprint_exemple_reserve` |

## Quota mesuré
<!-- Lu par tools/verif/quota.sh : pourcentages utilisés, avant et après chaque codeur. `remise` si une remise à zéro tombe entre les deux.
     Première cellule sans accents graves : ce n'est pas la liste des sprints. -->
| Tronçon | 5 h avant | 5 h après | 7 j avant | 7 j après |
|---|---|---|---|---|
| sprint_exemple_reserve ① | 12 | 21 | 30 | 31 |

## §REPRISE
Ligne de base faite. `sprint_exemple_reserve` en cours : lancer `/sprint-auto` pour ses tronçons restants.
