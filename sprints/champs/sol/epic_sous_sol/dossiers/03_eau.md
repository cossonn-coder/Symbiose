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
- **L'argile reste gorgée** 10 à 14 semaines par an, le sable profond jamais [dans le moteur, dix ans, n=3 graines].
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
- **Terre profonde sur roche fendue** : 1 à 2 semaines gorgée par an [dans le moteur, dix ans, graines 42 et 7]. Avec une roche fermée, écartée, c'était 25 à 35 semaines [mêmes conditions].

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

### DEC-37 — Les rives : à quoi les comparer pour dire que la rivière ne les vide plus ?
- **État** : prise le 2026-12-24
- **Pourquoi** : EX-16 veut une rive à 90 % au moins du reste de sa tuile. Deux bords sur huit n'y sont pas, 60 et 84 %. Mais même en coupant la rivière ils n'y seraient pas, 62 et 88 % : l'un a la mare dans le reste de sa tuile, l'autre a des plantes qui boivent au bord. La rivière ne prend presque plus rien, chaque rive garde 95 à 100 % de l'eau qu'elle aurait sans elle [an 2, graines 7 et 2026, une partie chacune].
- **Options** : A, on compare la rive à elle-même sans la rivière, avec le même seuil de 90 % ; B, on garde la comparaison au reste de la tuile et on baisse le seuil vers 55 % ; C, on garde tout, et il faut ajouter de l'eau sur les bords
- **Conseil** : A. C'est la question de départ, « la rivière ne vide plus ses rives ». B laisserait passer une rive à moitié vidée ; C serait une béquille.
- **Réponse de Nico** : A. On compare chaque rive à elle-même dans le même jardin sans l'effet de la rivière, seuil gardé à 90 %.

### DEC-38 — Le sable s'éclaircit d'abord : à partir de quand dit-on qu'une terre a séché ?
- **État** : prise le 2026-12-24
- **Pourquoi** : EX-14 compte les semaines pour repasser sous la réserve pleine. Le sable y est déjà juste dessous quand la pluie s'arrête (0,99) : selon la façon de lire, il gagne d'une semaine ou finit à égalité. À l'écran, la terre s'éclaircit à 0,7 de la réserve : le sable en 1 semaine, la terre et l'argile en 2 [banc deux_terres, graines 42, 7, 2026].
- **Options** : A, on compte jusqu'au moment où la terre s'éclaircit à l'écran, 0,7 de la réserve ; B, on garde la réserve pleine, lue en moyenne sur la tuile, comme le premier test
- **Conseil** : A. C'est ce que Nico voit, et les deux façons de lire donnent alors le même résultat. Proposé après avoir vu les chiffres.
- **Réponse de Nico** : A. On compte jusqu'au moment où la terre s'éclaircit à l'écran, 0,7 de la réserve.

### DEC-39 — La terre doit-elle sécher selon le temps qu'il fait, et pas seulement selon la saison ?
- **État** : prise le 2026-12-24
- **Pourquoi** : depuis l'eau sur trois étages, ce que l'air boit suit une moyenne par semaine de l'année. La chaleur, le ciel et le vent n'y changent plus rien, alors que Nico l'avait accordé en juin (D37). Perte écrite dans une consigne de codeur, sans lui être dite. Avec l'ancienne formule, une semaine de canicule tirerait 1,30 fois l'eau d'une semaine d'été moyenne, une semaine d'orage 0,80 fois ; un coin tout à fait à l'abri 0,85 fois celle d'un coin en plein vent, par vent fort [calcul hors jeu, dix ans, graines 42, 7, 2026 ; 14 semaines de canicule seulement].
- **Options** : A, le remettre maintenant, avant le sprint de la nourriture ; B, après l'epic
- **Conseil** : A. L'orchestrateur avait d'abord conseillé B, à tort : les quatre sprints qui restent se règlent sur cette eau, il faudrait les revérifier.
- **Réponse de Nico** : « l'eau devrait sécher en fonction du temps, chaleur et vent, je ne comprends pas pourquoi ça n'est plus le cas ». Donc A : la chaleur, le ciel et le vent de la semaine pèsent de nouveau, à l'abri d'une haie la terre sèche moins.

### DEC-40 — « Le sable pardonne la pluie » : l'eau seule, ou le jardin entier ?
- **État** : prise le 2026-12-24
- **Pourquoi** : EX-18 est tenue sur un banc où les deux terres ont autant d'azote, bien plus que dans le jardin. Avec la nourriture du jardin, la plante du sable gagne la moitié de celle de l'argile sous un printemps pluvieux, 0,51 fois [banc, une seule mesure].
- **Options** : A, EX-18 dit « à nourriture égale », et on remesure avec la nourriture du jardin au sprint de la nourriture ; B, le sable doit gagner aussi dans le jardin, quitte à l'enrichir ; C, on retire la phrase
- **Conseil** : A. Dans la nature aussi, un sable lavé par la pluie perd son azote : c'est une bonne leçon, à condition de la dire.
- **Réponse de Nico** : absent jusqu'au matin (« sois autonome d'ici là », 2026-12-24) : conseil suivi, **à confirmer à la recette**. Le même soir, prévenu que le banc n'avait plus la même nourriture sur les deux terres, il écrit : « c'est normal je pense que la terre ou l'argile n'ait pas la même nourriture ». Cela va dans le sens de A : au jardin l'écart de nourriture reste, seul le banc de mesure le neutralise. Ce n'est pas encore une confirmation de A. **Confirmée à la recette, 2026-12-31 (« oui »).**

### DEC-41 — « Dériver » quand la rivière est déjà plus basse que le jardin : que fait le geste ?
- **État** : prise le 2026-12-24
- **Pourquoi** : depuis DEC-11 la rivière ne prend que l'eau en trop. En creux, le geste ne change rien : 1,360 sans, 1,358 avec trois gestes [rive ouest, graine 7, un an]. C'est le cas de 123 bords sur 192 [200 graines]. La fiche et le carnet disent encore que les premiers rangs s'assèchent.
- **Options** : A, le geste reste permis, le jeu répond que l'eau coule déjà plus bas que la terre, et les textes disent « ressuie une rive gorgée » ; B, le geste est refusé ; C, seulement corriger les textes
- **Conseil** : A. On peut tout essayer, le milieu répond (règle de Nico, 2026-11-16) ; un refus serait une béquille.
- **Réponse de Nico** : absent jusqu'au matin (« sois autonome d'ici là », 2026-12-24) : conseil suivi, **à confirmer à la recette**.

### DEC-42 — Sur l'argile, les plantes étouffent : à partir de quand une terre manque-t-elle d'air ?
- **État** : prise le 2026-12-24
- **Pourquoi** : UC-4 promet « plus de plantes noyées sur une tuile ordinaire ». Sur l'argile, 57 à 85 % des herbes et 58 à 85 % des arbres portent le signe « étouffe » aux ans 2 à 4, contre 0 à 10 % des herbes avant l'epic [graine 2026, une partie, hors bambou ; confirmé sur trois graines par l'auditeur]. Le jeu compte l'excès d'eau à partir du même niveau pour toutes les terres, et l'argile juste pleine y touche déjà.
- **Options** : A, une terre manque d'air quand ses gros trous sont remplis, chacune selon la sienne, et les racines ont besoin de moins d'air quand il fait froid ; B, seulement le premier point ; C, on laisse, l'argile est une terre dure
- **Conseil** : A. Une racine respire bien moins au froid ; un arbre au repos supporte l'eau de l'hiver, pas celle du printemps (Kozlowski, 1997, à relire à la source). Une argile sous une longue pluie doit rester une punition : l'exigence le vérifie.
- **Réponse de Nico** : absent jusqu'au matin (« sois autonome d'ici là », 2026-12-24) : conseil suivi, **à confirmer à la recette**.

### DEC-58 — Thym, menthe et violette restent frais plus longtemps que les arbres : on les sort de la comparaison ?
- **État** : prise le 2026-12-30
- **Pourquoi** : EX-10 veut que les petites plantes à racines courtes flétrissent deux semaines avant les arbres. Graine 42, l'avance est tombée à zéro depuis que l'ouverture compte plus de pieds. Mesuré pied par pied, printemps sans pluie : achillée, fraisier et pissenlit ont soif semaines 13 à 18, 14 à 17 et 14 à 20 ; le thym presque jamais (1 pied sur 10) ; la menthe tard ou jamais, et la violette jamais, dans l'ombre des tuiles N et O (les trois violettes au soleil ont soif semaines 14 à 16) [graines 42, 7, 2026, une partie chacune]. C'est ce que fait la nature : le thym est une plante de sécheresse, et à l'ombre on boit moins. Les plantes d'avant ont soif la même semaine qu'avant ; ce sont les pieds ajoutés de ces trois espèces qui déplacent la moitié du groupe.
- **Options** : A, comparer aux arbres les trois espèces de plein jour qui craignent le sec, achillée, fraisier et pissenlit ; le seuil ne bouge pas ; B, déplacer les pieds ajoutés vers des places plus sèches, ce qui change le jardin de départ pour un test ; C, assoiffer thym, menthe et violette plus tôt, contre la nature
- **Conseil** : A. Avance mesurée : 3, 3 et 5 semaines pour 2 demandées [mêmes parties]. Ce que ça coûte : plus aucune exigence ne regarde la soif de la menthe et de la violette au soleil.
- **Réponse de Nico** : pas encore vue ; prise par défaut le 2026-12-30 (règle « mesure mal posée »), **à confirmer à la recette**.
