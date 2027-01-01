# Conception — le journal des plantes
Figée le 2027-01-01 avec l'[epic Outils](../../../sprints/meta/outillage/epic_outils/00_epic.md) (DEC-11, 29). Sprint : `sprints/meta/outillage/sprint_outils_journal/`.

Manger un psilocybe ouvre un journal : tout le jardin cette semaine, une ligne par plante, les plus mal en point d'abord. Chaque ligne dit le nom, la place, le ressenti, et depuis quand. Un bouton copie, un autre envoie la page à Claude. Sans vision, pas de journal.

## Il ne doit pas mentir
| Défaut vu | Règle |
|---|---|
| Des plantes flétries ne disent pas « soif » : 13 sur 13, 19 sur 19, 4 sur 4 [graines 42, 7, 2026, semaine 17, une partie chacune] | la voix lit le même signe que le port de la plante ; une plante qui se montre flétrie le dit toujours |
| Une bête « nourriture rare » dit se plaire | elle lit la même nourriture que son info-bulle |
| « Chêne me prend la lumière » | chaque nom a son article |

Ces trois règles changent aussi les phrases du survol.

## Depuis quand
Une plante ne garde pas de dates. On note chaque semaine, hors du moteur, quel besoin a commencé. Faire parler les 157 à 160 plantes coûte 31 à 41 ms pour une semaine de 505 à 525 ms [VM, mêmes parties] : trop cher chaque semaine. On note donc les besoins sans chercher qui en est la cause ; les noms des voisins ne se calculent qu'à l'ouverture (DEC-29).
