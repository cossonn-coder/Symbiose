# L'eau du sol
La pluie entre par le haut, descend, et chaque étage garde ce qu'il peut.

## La nature
- **La pluie de Caen** : 740 mm par an en moyenne [normale 1991-2020] ; de 657 à 835 mm selon l'année [2001 à 2007].
- **L'air reprend autant** : 773 mm par an [Caen, moyenne 2001-2020], presque rien en janvier, 132 mm en juillet. L'été vide le sol, l'hiver le remplit.
- **L'air n'assèche une terre nue que sur 10 à 15 cm.** Plus bas, ce sont les racines qui tirent l'eau.
- **Une plante souffre avant que la terre soit vide**, en général vers la moitié de l'eau utile [valeur moyenne, varie selon l'espèce].
- **Arbres et herbes ne boivent pas au même étage** : les arbres puisent plus profond.

## Le jeu aujourd'hui
- Une seule humidité par parcelle, sans profondeur.
- **L'eau bouge trop peu** : la pluie d'un an apporte environ 2 unités [moyenne de 60 années simulées, avant ruissellement], pour une réserve de 3. Une tuile se gorge, une
  autre se vide, et cela dure des années.
- Il pleut 11 à 15 semaines par an en moyenne selon la graine, 7 à 23 selon l'année [60 années simulées]. L'année change donc déjà.
- La rivière en creux vide ses rives sans limite ; les plantes boivent jusqu'à la dernière goutte.

## L'essai
- Une colonne de terre à trois étages, hors du jeu, avec la météo du jeu et de vrais mm.
- **Sans pluie en juillet, rythme réel** : le haut est sec en 2 semaines, l'herbe a soif au bout de 5 [terre, essai].
- **Deux fois plus lent** : 3 semaines, puis 8 [terre, essai].
- **L'argile reste gorgée** 6 à 9 semaines par an, le sable jamais [herbe, essai, rythmes réel et moitié].
- L'essai ne dit pas si les plantes meurent : seul le moteur le dira, avant de figer.

## L'essai dans le moteur
- **Un été sans une goutte**, de mi-juin à début septembre : le haut tombe au quart en 4 à 5 semaines, le milieu à moitié en 8 à 14, le fond presque pas [n=3 graines].
- **Dans le bon ordre** : la moitié des herbes à racines courtes a soif après 5 à 7 semaines, des autres herbes après 6 à 9, des arbres après 8 à 13 ; la consoude après 10, ou jamais [n=3 graines].
- **Aujourd'hui, le même été ne donne soif à personne** [graine 42].
- **Sable et argile font deux histoires** : pendant un printemps noyé, le plantain gagne 1,3 à 1,7 fois plus sur sable ; pendant l'été sec, 1,2 à 1,3 fois plus sur argile [n=3 graines].
- **Le signe de soif arrive trop tard** : 4 à 7 semaines après la soif, et il reste après la pluie [n=3 graines]. Il lit une mémoire lente.

## Les options : le rythme
- **A. Réel** : l'herbe a soif 11 semaines par an, l'arbre 6 [année médiane, terre, essai].
- **B. Moitié** : 6 semaines et 0 [idem] ; le jardinier a plus de temps. Revers : sous les arbres, le fond ne se remplit pas toujours l'hiver [essai, graine 7].
- **C. Quart** : l'été ne se sent presque plus, et le fond reste presque vide sous les arbres [essai, graine 7].

## Le fond draine
- Chaque étage a sa nature ; l'eau en trop passe à la vitesse du plus lent, s'il reste de la place dessous. Sinon elle remonte.
- **Terre partout** : le haut n'est jamais gorgé [essai, 60 années simulées].
- **Terre sur argile** : le haut est gorgé 4 semaines par an, 11 au pire [idem, argile dès 20 cm].
- **Sable sur roche** : 9 semaines gorgé et 3 de soif, 19 et 16 au pire [idem, herbe] : trempé l'hiver, brûlé l'été.
- **Terre mince sur roche** : 16 semaines gorgé et 13 de soif [idem, herbe] : un coin pour les plantes de rocaille.

## Effets sur les autres thèmes
- **Racines** : un étage sec n'offre rien ; les racines profondes prennent enfin leur sens.
- **Champignons** : ils ralentissent quand le haut sèche, donc chaque été.
- **Terre** : l'eau en trop emporte l'azote et le potassium vers l'étage du dessous.
- **Relève** : une graine lève dans le haut, l'étage qui sèche le premier.
- **Paillis** : il protège l'étage qui perd le plus.

## Le coût
- Faire descendre l'eau entre trois étages : 0,6 ms par semaine [serveur, n=200 passages, hors moteur].
- Le prélèvement des racines sur trois étages sera la plus grosse part : non mesuré, à faire dans le moteur avant de figer.

## Le conseil
- Garder la pluie du jeu et réparer le drainage, par le fond.
- Le rythme moitié : l'été se sent, l'arbre tient, et le jardinier a le temps d'agir. La pire année, l'herbe a soif 12 semaines et l'arbre 5 [60 années simulées, terre].
- Une vraie dose d'arrosoir.

## Choix techniques pris
- L'étage du haut garde l'échelle actuelle : la vie du sol, les champignons et la faune continuent de le lire sans changement.
- L'argile a un peu moins d'eau utile que la terre, à l'inverse de la première conception.
- La mare reste pleine sur toute la profondeur, nourrie par sa source.
- Pots et bacs gardent leur calcul actuel.
- La roche est fendue : elle garde très peu d'eau mais laisse passer la moitié de l'excès par semaine [valeur supposée, aucune source trouvée]. Avec une roche fermée, la terre au-dessus
  restait gorgée 20 à 35 semaines par an [dix ans, n=3 graines] ; fendue, 14 au pire, toutes tuiles comprises [cinq ans, n=3 graines].

- Le flétrissement se lit sur l'eau reçue dans la semaine : il vient avec la soif et part avec la pluie. La mémoire lente reste, pour l'adaptation de la plante.

## Sources
- Pluie : [Infoclimat](https://www.infoclimat.fr/climatologie/normales-records/1991-2020/caen-carpiquet/valeurs/07027.html), confirmée par
  [Météo Nord-Pas-de-Calais](https://meteo-npdc.fr/normales-et-records/14137001) ; la page de Météo-France affiche 1174 mm, écarté.
- Années 2001 à 2007 : [prevision-meteo.ch](https://prevision-meteo.ch/climat/annuel/caen-carpiquet), lu par extrait.
- Demande de l'air : [fiche Météo-France](https://object.files.data.gouv.fr/meteofrance/data/synchro_ftp/REF_STATION/FICHECLIM_14137001.pdf), lue par extrait.
- Séchage et gêne des plantes : [FAO 56, chapitre 7](https://www.fao.org/4/x0490e/x0490e0c.htm), lu ; [chapitre 8](https://www.fao.org/4/X0490e/x0490e0e.htm), lu par extrait.
- Arbres et herbes : étude du sous-sol §2, d'après [Canadell 1996](https://doi.org/10.1007/BF00329030), lu par extrait.

## Décisions
### DEC-8 — La pluie du jeu ne change pas
- **État** : prise le 2026-12-23
- **Pourquoi** : elle varie déjà d'une année à l'autre, 546 à 1008 mm [60 années simulées, converties en mm]. Pour Nico, c'est le drainage qui ne marche pas.

### DEC-9 — L'eau bouge deux fois moins vite que dehors, à l'essai
- **État** : prise le 2026-12-23
- **Pourquoi** : « essayons ». L'été se sent et le jardinier a le temps d'agir ; un seul réglage, à revoir à la recette.

### DEC-10 — Un arrosoir de 10 litres donne sa vraie dose, 40 mm : le haut se remplit, le reste descend
- **État** : prise le 2026-12-23
- **Pourquoi** : arroser peu souvent mais beaucoup devient payant.

### DEC-11 — La rivière ne prend que l'eau en trop, les plantes ne vident plus le sol, la sphaigne et le rossolis sont réglés pour vivre à la mare
- **État** : prise le 2026-12-22
- **Pourquoi** : accordé lors de la première conception de l'eau, repris ici.

### DEC-12 — Ce sont les couches profondes qui drainent : l'eau en trop descend d'étage en étage et sort par le fond
- **État** : prise le 2026-12-23
- **Pourquoi** : demandé par Nico. Le fond de chaque profil décide donc si une tuile s'égoutte ou se gorge.
