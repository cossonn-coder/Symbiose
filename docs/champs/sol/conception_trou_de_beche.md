# Le trou de bêche
Conçu avec Nico le 2026-12-31 (`sprints/meta/sprint_petits_correctifs/`). Sa demande : « quand on fait un trou à la bêche il doit rester visible et les plantes dessus doivent disparaître, la terre extraite doit être mise sur un plot à côté. Un trou trop longtemps ouvert finit par s'effondrer à cause de l'eau et se remplir tout seul avec la matière des plots environnants. »

## Avant
`creuser` baisse l'altitude de 15 cm et la terre disparaît. Les plantes restent. Le trou ne se rebouche jamais, et n'est dessiné que bêche en main.

## 1. Le coup de bêche
- La terre retirée est la baisse RÉELLE d'altitude (`avant − après` : l'altitude s'arrête à 0). Elle monte d'autant l'altitude d'une parcelle voisine : rien ne se perd.
- **Voisine choisie** parmi les 4 côtés, dans la tuile, ni trou, ni sous un bâtiment : d'abord sans plante vivante, puis la plus basse, puis l'ordre nord, sud, ouest, est. Aucune voisine possible : le geste est refusé, sans Vigueur dépensée.
- **Les plantes de la parcelle disparaissent** : vivantes et mortes, dont le pied est dans la parcelle. Leur matière part en litière sur la voisine, avec la terre ; aucun squelette ne reste dans le trou. Les graines en attente suivent la terre.
- **Exception, choix de conception à confirmer au F5** : un ligneux au collet plus gros que ce que le coupe-branches peut couper arrête la bêche. Refus en clair, sans Vigueur. Sinon un coup de bêche ferait disparaître un chêne.
- La voisine garde ses plantes.

## 2. L'effondrement
- Un trou garde sa **profondeur ouverte**, en cm. Chaque semaine où il est mouillé (lame d'eau au-dessus de `SEUIL_FLAQUE`, ou événement de pluie), il perd un peu de profondeur. Une semaine sèche ne fait rien : c'est l'eau qui l'abat.
- La matière vient des 4 voisines plus hautes que lui, au prorata du dénivelé : elles baissent, il monte, la somme des altitudes de la tuile ne change pas. Le tas de terre, le plus haut, rend donc le plus.
- Une voisine couverte de plantes (`couverture_sol`) tient sa berge et donne moins. Aucune voisine plus haute : rien ne tombe.
- Sous 1 cm ouvert, le trou est refermé : il sort du registre. Recreuser rouvre et entretient.
- Conséquences voulues : un trou seul se referme avant de devenir marais ; une vraie mare, large et aux berges plantées, tient ; une mare se cure.
- Les creux naturels et la mare d'ouverture ne sont pas des trous : ils ne bougent pas.

## 3. Ce qui se voit
Le trou est dessiné tant qu'il est ouvert, sans rien en main, moins profond à mesure qu'il se comble, avec son eau dedans, et son tas à côté. Racines et fils restent réservés à la bêche en main (`conception_lire_sous_terre.md`).

## 4. Eau
Rien d'ajouté : la pluie remplit le trou sur l'argile, la terre et le sable la boivent (accepté par Nico). Mesuré avant ce sprint, parcelles en eau au moins une semaine dans l'année après un coup : argile 17 sur 18, terre 3 sur 18, sable 0 sur 12 [graines 42 et 7, une partie chacune].

## Limites
Seule l'altitude bouge : les minéraux, le pH et la vie du sol ne voyagent pas avec la terre. Coût : quelques parcelles par semaine, rien sans trou.

## Codé (moteur, 2026-12-31)
Points 1 et 2 dans `sim/coup_de_beche.py` et `sim/trous.py`. Deux refus ajoutés, sans Vigueur : moins d'1 cm à retirer, et voisines déjà au plafond du relief. Une berge qui est un trou se creuse de ce qu'elle donne. Un trou sur une bosse ne se referme pas (« aucune voisine plus haute »). Mesures et questions ouvertes : `sprints/meta/sprint_petits_correctifs/00_etat.md`, tronçon 04.
