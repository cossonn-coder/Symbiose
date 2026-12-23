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

## Les options : le rythme
- **A. Réel** : l'herbe a soif 11 semaines par an, l'arbre 6 [année médiane, terre, essai].
- **B. Moitié** : 6 semaines et 0 [idem] ; le jardinier a plus de temps. Revers : sous les arbres, le fond ne se remplit pas toujours l'hiver [essai, graine 7].
- **C. Quart** : l'été ne se sent presque plus, et le fond reste presque vide sous les arbres [essai, graine 7].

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
- Garder la pluie du jeu : elle vaut celle de Caen et change déjà d'une année à l'autre.
- Le rythme moitié : l'été se sent, l'arbre tient, et le jardinier a le temps d'agir. La pire année, l'herbe a soif 12 semaines et l'arbre 5 [60 années simulées, terre].
- Une vraie dose d'arrosoir.

## Choix techniques pris
- L'étage du haut garde l'échelle actuelle : la vie du sol, les champignons et la faune continuent de le lire sans changement.
- L'argile a un peu moins d'eau utile que la terre, à l'inverse de la première conception.
- La mare reste pleine sur toute la profondeur, nourrie par sa source.
- Pots et bacs gardent leur calcul actuel.

## Sources
- Pluie : [Infoclimat](https://www.infoclimat.fr/climatologie/normales-records/1991-2020/caen-carpiquet/valeurs/07027.html), confirmée par
  [Météo Nord-Pas-de-Calais](https://meteo-npdc.fr/normales-et-records/14137001) ; la page de Météo-France affiche 1174 mm, écarté.
- Années 2001 à 2007 : [prevision-meteo.ch](https://prevision-meteo.ch/climat/annuel/caen-carpiquet), lu par extrait.
- Demande de l'air : [fiche Météo-France](https://object.files.data.gouv.fr/meteofrance/data/synchro_ftp/REF_STATION/FICHECLIM_14137001.pdf), lue par extrait.
- Séchage et gêne des plantes : [FAO 56, chapitre 7](https://www.fao.org/4/x0490e/x0490e0c.htm), lu ; [chapitre 8](https://www.fao.org/4/X0490e/x0490e0e.htm), lu par extrait.
- Arbres et herbes : étude du sous-sol §2, d'après [Canadell 1996](https://doi.org/10.1007/BF00329030), lu par extrait.

## Décisions
### DEC-8 — La pluie change-t-elle assez d'une année à l'autre ?
- **État** : à prendre
- **Pourquoi** : Nico veut une pluie variable. Elle l'est déjà : 546 à 1008 mm selon l'année, 732 en moyenne [60 années simulées, converties en mm].
- **Options** : A, garder cette pluie ; B, des années plus marquées, 473 à 1105 mm [idem], toute l'année sèche ou mouillée
- **Conseil** : A ; elle varie déjà plus que la vraie pluie de Caen [7 années, 2001 à 2007], et B rend les pires années très dures.

### DEC-9 — À quel rythme la terre sèche-t-elle et se remplit-elle ?
- **État** : à prendre
- **Pourquoi** : c'est ce qui fait sentir l'été, et ce qui presse ou non le jardinier.
- **Options** : A, réel ; B, deux fois plus lent ; C, quatre fois plus lent
- **Conseil** : B ; un seul réglage, facile à changer après la recette.

### DEC-10 — Que fait un arrosoir de 10 litres sur une parcelle ?
- **État** : à prendre
- **Pourquoi** : 10 litres sur un quart de mètre carré font 40 mm ; le jeu n'en compte qu'environ 9 [converti, terre].
- **Options** : A, la vraie dose : elle remplit le haut, le reste descend, 3 semaines sans soif [plein été sec, rythme moitié, essai] ; B, la dose actuelle, 1 semaine [idem]
- **Conseil** : A, pour que « peu souvent mais beaucoup » soit payant.

### DEC-11 — La rivière ne prend que l'eau en trop, les plantes ne vident plus le sol, la sphaigne et le rossolis sont réglés pour vivre à la mare
- **État** : prise le 2026-12-22
- **Pourquoi** : accordé lors de la première conception de l'eau, repris ici.
