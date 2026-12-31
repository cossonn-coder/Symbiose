# Recette, premiers retours de Nico, 2026-12-31
Commit joué : `178a3d10`, monde complet, graine 42, jusqu'à l'automne de l'an 21, presque toujours avec l'automate (1056 semaines sur 1072).

| Exigence | Verdict | Ce qu'il a vu |
|---|---|---|
| EX-26, les fils blancs | passe | « les coups de bêche fonctionnent, le mycélium se rétracte au premier coup et après il n'y en a plus, la terre noircit » |
| EX-44, l'été sec se lit à l'œil | **échoue** | « l'été sans arroser ne montre aucune terre craquelée » |
| EX-43, le trou creusé | pas encore jouée | rien dit |

**Cause trouvée pour EX-44, mesurée** : la terre craquelle bien, mais le dessin pose la litière et le paillis PAR-DESSUS (`visuals/tapis_sol.gdshader` : terre, craquelé, puis herbe, litière, paillis), et la moindre trace de litière est montée à 25 % (`PlancherLitiere`, `visuals/TapisSol.cs`). Premier été, sans jardiner : 842 parcelles craquelées sur 1117 ont de la litière ou du paillis en semaine 19, 635 sur 735 en semaine 23 [graine 42, une partie] ; toutes ne sont pas forcément cachées en entier. Script : une lecture de `sol_sec`, `litiere`, `paillage` du snapshot.
**Même endroit, autre plainte** : « la terre a toujours cet effet paillé pas beau, qui ne disparaît en ×1 que pour la tuile ouest ». Probablement cette litière ; pas encore vu en capture, et le cas de la tuile ouest n'est pas expliqué.
**À savoir** : le rapport dit 16 semaines seulement sans automate, et « automate BRANCHÉ » à l'automne de l'an 21, alors que Nico dit l'avoir éteint à l'an 19. À éclaircir avec lui.

## Moutarde puis plantain (point 4), joué à 10:12, commit `e0bc8388`
**Nico a vu** : « c'est pourpre des deux côtés, un peu moins côté blé ». La leçon n'est donc pas passée à l'écran.
**Son rapport** : aucune plante à la fin de l'an 2, dix-huit plantains à la fin de l'an 3, 100 % de pourpres l'hiver de l'an 5. Il a donc planté au moins un an plus tard que l'épreuve (semaine 52).
**Rejoué** (`audit/scripts/moutarde_plantee_tard.py`, plantains pourpres sur neuf, moutarde contre blé, une partie par cas) :
- plantés à temps, semaine 52, graine 42 : 9 contre 0 pendant onze semaines ; réseau 0,08 contre 0,59 ;
- plantés à la semaine 104 : réseau 0,02 contre 0,16 à 0,18 ; aucun pourpre des deux côtés de la 4e à la 26e semaine [graines 7 et 2026], 4 à 9 contre 0 à 4 pendant sept semaines [graine 42] ;
- plus tard dans l'année (semaines 65 et 117), le froid commence à rougir les deux côtés en fin de relevé [graine 42].
**Lecture** : terre nue un an, le réseau du blé meurt aussi, et l'hiver rougit tout le monde. Le jeu est cohérent, EX-29 reste tenue, mais l'essai est trop facile à rater : la fenêtre ne dure qu'onze semaines, et rien ne dit au joueur qu'il est en retard. On ne sait pas à quelle semaine Nico a regardé.

## Terre et trou, reçus vers 10:24
- **Terre (DEC-65, EX-44)** : « la terre est jaune partout ». Version jouée, saison et zoom inconnus, demandés. Sur la VM à jour, terre brune au zoom ×1, printemps semaine 13 et automne semaine 3 de l'an 1 [graine 42, une partie] ; jardin plus vieux en cours de capture. EX-44 reste à rejuger.
- **Trou (EX-43)** : « ya pas de parois dans un trou creusé à la bêche, juste le mycélium qui se rétracte et la terre qui noircit ». C'est ce que fait `bêcher`. Les parois viennent de `creuser`, l'autre geste de la même bêche : probablement pas joué, à confirmer. EX-43 reste à jouer. La confusion compte : un outil, deux gestes, et rien à l'écran n'a dit au joueur lequel ouvre le trou.
- **Suite, vers 10:30.** Trou : « j'avais effectivement fait bêcher », puis « wow ok creuser c'est cool ». Les parois se voient ; le seuil d'EX-43 (dire sans aide quelle terre est sèche, laquelle a un fond de roche, où sont les racines) reste à lui demander.
- Terre : Nico est à `e0bc8388`, DONC avec la terre brune. L'hypothèse d'une vieille version tombe, la plainte est réelle. Vu brun sur la VM aussi à l'été de l'an 1 et de l'an 3, zoom ×0,5, par temps gris [graine 42, une partie] ; au soleil d'été, à ×4, la terre SÈCHE est ocre clair (`terre_apres_O_ete_x4.png`, rampe `terre_seche`) : premier suspect, pas prouvé. Attendre sa photo (touche S).
- **Terre jaune : cause trouvée et corrigée vers 10:40.** Trois photos de Nico (touche S) : le dessin du PAILLIS couvre tout le jardin. Ce n'est ni la couleur de la terre ni la litière. Le shader du sol prenait 13 prises de texture ; Godot réserve les dernières ; sur une carte à 16 prises, la carte des champs est lue blanche, donc « paillis partout, à fond ». La VM a 32 prises : aucun de nos contrôles ne pouvait le voir. Reproduit à l'identique en imposant 16 prises (`tools/seize_prises.c`), corrigé en empilant les matériaux dans une seule texture (6 prises). Captures `sprint_lire_sous_terre/captures/terre_16_prises_*.png`. Vue seule.
- **Conséquence** : tout ce que Nico a jugé sur le sol avant ce correctif est à revoir avec lui, EX-44 d'abord (les fentes étaient sous la paille), et sans doute les plaintes plus anciennes de « terre paillée ». Le nombre de prises de son PC n'a pas été lu, il est déduit de l'image.
- **Trou (EX-43), ses réponses** : « l'argile à l'ouest a un fond de roche, le sable est plus sec ». Le fond de roche à l'ouest est juste [graine 42] ; la terre du dessus y est de la terre franche, pas de l'argile (l'argile est à l'est). Il manque : où sont les racines.
- **Trois photos de plus, 10:40 à 10:42**, encore sur `201db895`, donc AVANT le correctif de la terre : la paille couvre tout, l'hiver de l'an 4 et de l'an 5. Le trou creusé, à ×16, se lit bien sous Windows : trois terres, filet d'eau, racines épaisses jusqu'au fond, fils blancs dans le haut. Images lues puis effacées, comme il l'a demandé.
- **Correctif de la terre CONFIRMÉ sur le PC de Nico** par deux photos (10:43 et 10:44, commit `1a5879e2`) : terre brune sur les tuiles, allées de gravier, paillis au seul potager sud. À ×4, l'été de l'an 1, semaine 11, la tuile sud est couverte de terre craquelée, bien lisible sur l'image. EX-44 attend encore son mot à lui.
- **Arbres** : « ça ressemble pas à ça un arbre » → D216, envie neuve, hors epic.
- **Réponses de Nico sur la terre corrigée** : « oui la terre craquelée est satisfaisante ! » ; la couleur est bien, SAUF le sable, « qui ne se distingue pas bien » ; du sable sec ne craquelle pas, il est plus volatil, moins agrégé, d'une autre couleur que le sable humide (DEC-66). EX-44 : la moitié « terre » est acquise hors sable ; reste le sable, et l'autre moitié du seuil, quelle plante a soif, sans info-bulle.
