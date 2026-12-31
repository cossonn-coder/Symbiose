# Le trou de bêche
Conçu avec Nico le 2026-12-31 (`sprints/meta/sprint_petits_correctifs/`). Sa demande : « quand on fait un trou à la bêche il doit rester visible et les plantes dessus doivent disparaître, la terre extraite doit être mise sur un plot à côté. Un trou trop longtemps ouvert finit par s'effondrer à cause de l'eau et se remplir tout seul avec la matière des plots environnants. »

## Avant
`creuser` baisse l'altitude de 15 cm et la terre disparaît. Les plantes restent. Le trou ne se rebouche jamais, et n'est dessiné que bêche en main.

## 1. Le coup de bêche
- La terre retirée est la baisse RÉELLE d'altitude (`avant − après` : l'altitude s'arrête à 0). Elle monte d'autant l'altitude d'une parcelle voisine : rien ne se perd.
- **Place de la terre** : une des 4 voisines, sinon la parcelle libre la plus proche de la tuile (tranché par Nico, tronçon 04 b). Ni trou, ni sous un bâtiment, ni dans l'eau (flaque, marais, ou fond de la mare d'ouverture même à sec). À même distance : d'abord sans plante vivante, puis la plus basse, puis l'ordre nord, sud, ouest, est. Aucune place dans la tuile : le geste est refusé, sans Vigueur dépensée.
- **Les plantes de la parcelle disparaissent** : vivantes et mortes, dont le pied est dans la parcelle. Leur matière part en litière sur la voisine, avec la terre ; aucun squelette ne reste dans le trou. Les graines en attente suivent la terre.
- **Exception, choix de conception à confirmer au F5** : un ligneux au collet plus gros que ce que le coupe-branches peut couper arrête la bêche. Refus en clair, sans Vigueur. Sinon un coup de bêche ferait disparaître un chêne.
- La voisine garde ses plantes.

## 1 bis. Déplacer un tas (04 c, demande de Nico)
« Cliquer le tas de terre avec la bêche met la terre dans la bêche et permet de la déplacer. »
- Le jeu retient **où il reste de la terre rejetée, et combien** (`sim/tas_de_terre.py`). Une parcelle est un trou, un tas, ou aucun des deux.
- Une pelletée prend 15 cm au plus et se pose sur une autre parcelle de la même tuile. Un seul geste, `porter_terre`, payé à la pose, moins cher que creuser.
- Versée dans un trou, elle le rebouche ; le surplus au-dessus du sol d'origine fait un tas. Versée ailleurs : un tas. Le joueur peut la verser dans l'eau, le tas automatique de `creuser` n'y va toujours pas.
- Ce qui pousse sur le tas est déterré comme sous un coup de bêche (un gros tronc refuse), les graines en attente suivent ; ce qui pousse à l'arrivée reste.
- Creuser sur un tas enlève d'abord le tas : il n'y a trou que sous le sol d'origine.
- Un trou voisin use le tas en s'effondrant. Loin de tout trou, un tas ne bouge plus.
- **Combler la mare** : remonté à hauteur de berge (12 cm), le fond ne reçoit plus que le suintement d'une berge, sinon la nappe jaillirait au sommet du tas. Recreusé, il la retrouve. Un trou gagné remonté au-dessus de l'eau quitte la mare et peut de nouveau s'effondrer.

## 1 ter. La brouette (04 d, demande de Nico)
« Une brouette a dix places », « on peut la charger comme on veut », « sable et terre dans la brouette deviendront un mélange ».
- **Le même geste**, avec une source et une arrivée de plus : du tas à la brouette, de la brouette à une parcelle. Chacun coûte une pelletée. C'est par elle que la terre change de tuile : le total se conserve sur le jardin entier, brouette comprise.
- **Dix places**, une par pelletée, même entamée ; un outil en prend une, le broyeur deux. Une machine ne va que dans la caisse, un outil peut rester sur soi. Plus de place : refus en clair, sans Vigueur, dans les deux sens.
- **Un mélange** : des cm par sorte de sol, celle de la tuile où on a puisé. Chaque pelletée reprise emporte chaque sorte à sa part.
- Elle garde sa terre laissée, rangée, ou des semaines plus tard. Laissée, on la charge et on la vide à moins de 4 m. Brancards cassés : elle ne se charge plus et ne bouge plus tant qu'elle a de la terre ; on la vide sur place.
- La plante du tas est déterrée et sa litière reste là, les graines en attente aussi.
- **Limite** : la sorte de sol vaut pour une tuile entière. Versé, le mélange monte le relief et rien d'autre ; repris, il est de la sorte de sa nouvelle tuile. Son effet sur l'eau, le pH et les minéraux est à concevoir.

## 2. L'effondrement
- Un trou garde sa **profondeur ouverte**, en cm. Chaque semaine où il est mouillé (lame d'eau au-dessus de `SEUIL_FLAQUE`, ou événement de pluie), il perd un peu de profondeur. Une semaine sèche ne fait rien : c'est l'eau qui l'abat.
- La matière vient des 4 voisines plus hautes que lui, au prorata du dénivelé : elles baissent, il monte, la somme des altitudes de la tuile ne change pas. Le tas de terre, le plus haut, rend donc le plus.
- Une voisine couverte de plantes (`couverture_sol`) tient sa berge et donne moins. Aucune voisine plus haute : rien ne tombe.
- Sous 1 cm ouvert, le trou est refermé : il sort du registre. Recreuser rouvre et entretient.
- Conséquences voulues : un trou seul se referme avant de devenir marais ; une vraie mare, large et aux berges plantées, tient ; une mare se cure.
- Les creux naturels et la mare d'ouverture ne sont pas des trous : ils ne bougent pas.

## 2 bis. La mare s'agrandit (04 b, demande de Nico)
« La mare doit remplir le trou à côté de la mare et la mare est ainsi agrandie. »
- **L'eau vient par la pente** : la berge creusée tombe plus bas que le fond de la mare, le ruissellement suffit. Aucune lame posée.
- **Elle se met de niveau** (`partager`) : le ruissellement ne compare que les fonds, donc rien ne coulait d'un trou plein vers un trou aussi profond. Entre la mare et ses trous, une part de l'écart de niveau passe chaque semaine, seulement vers un fond aussi haut ou plus haut. Ni eau créée, ni eau perdue.
- **Gagné** : un trou en eau, contre la mare, au fond plus bas que la surface de cette mare, en fait partie pour toujours et ne s'effondre plus. De proche en proche : un trou contre un trou gagné peut l'être aussi. Curer le fond de la mare tient de la même façon.
- Un trou resté plus haut que l'eau de la mare n'a que de la pluie : il s'effondre comme les autres.

## 3. Ce qui se voit
Le trou est dessiné tant qu'il est ouvert, sans rien en main, moins profond à mesure qu'il se comble, avec son eau dedans, et son tas à côté. Racines et fils restent réservés à la bêche en main (`conception_lire_sous_terre.md`).

Trous et tas font partie du maillage du sol (`world/WorldView.TerreRemuee.cs`) : la terre haute de devant les cache, et le clic tombe sur ce qu'on voit. Le tas est à sa vraie hauteur, le reste du relief à moitié. Un trou gagné par la mare est dessiné avec elle.

## 4. Eau
Rien d'ajouté : la pluie remplit le trou sur l'argile, la terre et le sable la boivent (accepté par Nico). Mesuré avant ce sprint, parcelles en eau au moins une semaine dans l'année après un coup : argile 17 sur 18, terre 3 sur 18, sable 0 sur 12 [graines 42 et 7, une partie chacune].

## Limites
Seule l'altitude bouge : les minéraux, le pH et la vie du sol ne voyagent pas avec la terre. Coût : quelques parcelles par semaine, rien sans trou.

## Codé (moteur, 2026-12-31)
Points 1, 1 bis et 2 dans `sim/coup_de_beche.py`, `sim/tas_de_terre.py` et `sim/trous.py` ; point 1 ter dans `sim/terre_brouette.py` et `sim/brouette.py`. Deux refus ajoutés, sans Vigueur : moins d'1 cm à retirer, et voisines déjà au plafond du relief. Une berge qui est un trou se creuse de ce qu'elle donne. Un trou sur une bosse ne se referme pas (« aucune voisine plus haute »). Point 2 bis dans `sim/mare_agrandie.py`. Mesures : `sprints/meta/sprint_petits_correctifs/00_etat.md`, tronçons 04 et 04 b.
