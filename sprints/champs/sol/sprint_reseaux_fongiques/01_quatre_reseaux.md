# 01 — Quatre réseaux qui avancent (golden INCHANGÉ)
**But** : les réseaux vivent et s'étendent ; personne ne les lit encore. Conception, points 1 à 3 et 6.
## À faire
1. `fields/sous_sol/fiches_reseaux.py` : la fiche (dataclass figée) et le registre des quatre. Vitesses et valeurs de départ dans `proto_sol.py` (ligne 316 pour les constantes, `installer` pour l'ouverture : racines 0,3 partout,
   humus 0,2, parasite 0,02 sur une cellule sur 37, plus la forêt à 0,3).
2. `fields/sous_sol/reseaux.py` : l'état par cellule du monde, et une avancée par semaine, sur l'état figé de la semaine d'avant (l'ordre des cellules ne compte pas). `fields/` n'importe pas `sim` : la nourriture lui est passée
   en paramètre (sucres versés, hôtes affaiblis, bois mort, humus).
3. **Bois** : `eco.mycelium` RESTE ce réseau, avec sa formule et tous ses effets. Son avancée depuis les voisines vient au tronçon 02 : elle fait bouger le golden.
4. Appel une fois par semaine, après la boucle des tuiles. Pots : pas de réseau, ils gardent leur `mycelium` propre.
5. Un seul balayage pour tout le jardin ; ne traiter que les cellules où il y a un réseau, de la nourriture ou une voisine vivante.
## Preuve
Golden inchangé. Tests neufs : une parcelle vidée se regagne depuis le bord et pas d'un coup ; rien sous la maison ; le résultat ne dépend pas de l'ordre ; la forêt garde le parasite, un jardin sans forêt peut le perdre.
Coût mesuré sur `full`, trois graines, à cinq ans.
