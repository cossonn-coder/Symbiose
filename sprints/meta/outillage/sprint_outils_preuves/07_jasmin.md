# 07 — Le jasmin rejoint de nouveau l'arbre (D226 a ; EX-6)
Lire `00_etat.md`, « Défauts du jeu trouvés » n° 1. **Accord de Nico : « a », le réparer (ntfy, 2027-01-01 22:20).** C'est le seul tronçon du sprint qui touche au moteur.

## Pourquoi
Voulu au sprint Houppier ② : un jasmin palissé monte sur son treillis, puis passe sur un arbre voisin plus haut. Depuis `58c4c632` (2026-11-19), la sève se répartit autrement : il fait plus de rameaux, atteint son plafond de segments à 174 cm, et l'élagage rogne ensuite chaque semaine ce qui pousse. Un treillis fait 180 cm : aucune pointe ne le dépasse, `relais_appui` (`sim/grimpe.py`) ne cherche donc jamais.

## Essayé le 2027-01-01 [banc `liane_relais`, 3 ans, une partie par graine]
Jasmin (275, 475), semaine où il passe sur le pommier :
| `max_segments` | 42 | 7 | 3 | 4 | 2026 |
|---|---|---|---|---|---|
| 80, aujourd'hui | jamais | jamais | jamais | jamais | 57 |
| 110 | 57 | 57 | 57 | 57 | 57 |

Hauteur à trois ans : 174 à 191 cm avec 80, 210 à 291 cm avec 110.

## À faire
1. `Jasmine.max_segments` (`plants/species/grimpantes.py`) : 80 → 110, et ses commentaires, qui parlent quatre fois du « cap 80 ». Le lierre garde le sien. Dire en commentaire pourquoi, avec la mesure.
2. Contrôler sur des graines qui n'ont servi à rien : 101 à 108. Attendu : il passe partout. S'il manque deux graines ou plus, ne pas monter le plafond au hasard : essayer plutôt d'élaguer d'abord les rameaux qui ne grimpent pas, et dire ce que ça donne.
3. Le jasmin sans appui reste une plante qui s'étale : les vérifications de hauteur de `test_liane_relais` ne se touchent pas.

## Critères
- `bancs.test_liane_relais` vert, sans une ligne changée dans le test.
- `python3 -B tools/verif/suites.py` en entier : 0 rouge, 0 muette, sortie 0 (EX-6).
- Golden `5c8dec87…` inchangé : s'il bouge, s'arrêter et le dire. La seconde référence peut bouger s'il y a un jasmin dans `full` : dire pourquoi, puis la re-figer.
- Coût : temps d'une semaine de `full`, avant et après, sur les mêmes graines, en parties alternées. EX-2 n'admet que 5 %.
- Une image avant et une après du jasmin au banc, à la même graine et à la même semaine, avec `tools/capture_vm.sh` : les regarder. Il sera un peu plus fourni.

## À dire à Nico à la recette
Le jasmin est plus fourni, d'un tiers au plus, et passe du treillis à l'arbre pendant sa deuxième année.
