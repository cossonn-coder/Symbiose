# 01 — Quatre réseaux qui avancent (golden INCHANGÉ)
**But** : les réseaux vivent et s'étendent ; personne ne les lit encore. Conception, points 1 à 3 et 6.
## À faire
1. `fields/sous_sol/fiches_reseaux.py` : la fiche (dataclass figée) et le registre des quatre. Constantes dans `epic_sous_sol/mesures/proto_sol.py` lignes 316-317, avancée dans `pousser_reseaux` (319), ouverture dans `installer` (373) : racines 0,3,
   humus 0,2, parasite 0,02 sur une parcelle sur 37, sur les parcelles des tuiles seulement ; hors tuile, tout part de 0, sauf la forêt.
2. `fields/sous_sol/reseaux.py` : une avancée par semaine sur l'état figé de la semaine d'avant. Les formules du proto : eau `min(1, humidite / 0,8)`, chaleur `(T_sol − 2) / 10` bornée à 0-1, humus `om_active / 2`, bois `bois_fresh_at / 1`.
   `fields/` n'importe pas `sim` : sucres versés et hôtes affaiblis lui sont passés en paramètre. À ce tronçon, les sucres sont ceux d'aujourd'hui, lus sans rien retirer à personne.
3. **Où ranger l'état** : comme `eco.mineraux` (`fields/ecofields/container.py` 95 et 397). Par tuile sur `eco` ; hors tuile dans le dict de la cellule (`game_state["sous_sol"]["hors"]`). **Jamais par numéro de cellule** : l'index se reconstruit et les
   numéros dépendent de l'ordre de création. Pas un `GridField` : `cmd_fields` les découvre seul et les montrerait dans F6 dès maintenant.
4. **Les voisines** se cherchent par place dans le monde (`Fenetre.parcelle`, `SousSol.cellule`). Une tuile `isolee` (bancs et tests qui se chevauchent) ne voit que les siennes. Sous la maison, `cellule()` rend None : le réseau n'y passe pas.
5. **Hors tuile** : une cellule n'existe que si une racine y va. Le réseau n'avance que dans celles-là ; il n'en crée pas, sauf la forêt. Elles n'ont pas de température : prendre la moyenne des tuiles, sinon le réseau y pousserait tout l'hiver
   (le proto avait mis 0,6 d'eau et une chaleur pleine, fixes). Leur eau est dans `h["eau"]`.
6. **La forêt** : chaque semaine, créer si besoin les cellules du bord des côtés `type_hors(cote) == "foret"` et y remettre le parasite à 0,3. Chaque semaine et pas à l'ouverture : la ceinture peut être posée après le moteur.
   Créer ces cellules ne doit rien changer aux autres lectures : le golden le dira.
7. **La mémoire d'un hôte affaibli** (× 0,93 par semaine, + 4 × poids de racine × faiblesse, plafond 1) est un état de plus par cellule. Elle s'écrit ICI, pas dans `pression_parasite` : cette fonction doit rester une pure lecture,
   `croissance.py` 382-384 et les tests l'appellent hors de l'ordre de la semaine.
8. **Bois** : `eco.mycelium` RESTE ce réseau, avec sa formule et tous ses effets. Son avancée depuis les voisines vient au 02 : elle fait bouger le golden.
9. **Quand** : une fois par semaine, dans `boucle.py`, juste après `_exsuder` et avant `_figer_racines`. Pots (`eco.en_pot`) : pas de réseau, ils gardent leur `mycelium`.
10. Un seul balayage pour tout le jardin ; ne traiter que les cellules où il y a un réseau, de la nourriture ou une voisine vivante.
## Golden
Il ne doit PAS bouger : l'empreinte suit une liste fixe de champs, et rien ne lit les réseaux. S'il bouge, chercher.
## Preuve
Tests neufs : une parcelle vidée se regagne depuis le bord et pas d'un coup ; rien sous la maison ; le résultat ne dépend ni de l'ordre des tuiles ni de celui des cellules ; la forêt garde le parasite, un jardin sans forêt peut le perdre ;
deux tuiles `isolee` superposées ne se parlent pas. Coût mesuré sur `full`, trois graines, à cinq ans ; au-delà de 6 % de tick, voir la conception (« Coût »).
