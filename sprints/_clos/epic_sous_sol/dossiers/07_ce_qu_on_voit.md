# Ce qu'on en voit, ce qu'on en apprend
La vie sous la terre se lit d'abord en surface.

## La nature
- **Une terre mouillée est plus sombre.** Elle s'éclaircit en séchant.
- **La surface ment** : l'air assèche 10 à 15 cm de terre nue, pas le fond. Le jardinier gratte, ou regarde ses plantes.
- **Le manque de phosphore rougit les feuilles** : vert sombre et reflets pourpres, d'abord sur les vieilles. Une terre froide, sous 13 °C environ, donne la même couleur : les racines poussent à peine et n'en trouvent plus.
- **Le réseau des racines des herbes ne se voit jamais** : il ne fait pas de champignon. Celui des arbres en fait, comme le cèpe.

## Le jeu aujourd'hui
- La terre très sèche se craquelle ; la flaque et le marais se voient. Entre les deux, rien ne change de couleur.
- L'info-bulle dit la soif et la faim d'une plante, en deux niveaux selon la maîtrise.
- Aucun signe sur la plante ne dit le manque de phosphore. Les feuilles jaunes disent une terre trop calcaire.
- Une terre froide ne gêne en rien la prise du phosphore.
- Creuser fait un creux, sans rien montrer dessous.

## Ce qui change, déjà accordé
- **La couleur de la terre suit l'eau du premier étage** : sombre, claire, puis craquelée.
- **La soif parle des étages** : l'herbe flétrit d'abord, l'arbre tient. S'il flétrit aussi, c'est que le fond est vide.
- **Chaque champignon visible dit quel réseau vit dessous**, une fois appris.
- **Le carnet note** la première fois ; au bon palier de maîtrise, il explique.
- **La vue dans le trou** vient en dernier.

## Les options : le manque de phosphore
- **A. Des feuilles pourpres** : un nouveau signe, sur les vieilles feuilles, comme dehors. Il dit aussi où le réseau manque, après la moutarde ou la bêche.
- **B. L'info-bulle seulement** : « elle a faim de phosphore », sans rien sur la plante.

## Les options : le réseau des herbes, qui ne se voit pas
- **A. Rien ne le montre** : on le devine à la santé des plantes, et le carnet l'explique une fois compris.
- **B. Des fils blancs quand on bêche** : la motte retournée les montre un instant, là où on vient de les casser.

## Effets sur les autres thèmes
- **Champignons** : l'essai de la moutarde demande un signe ; la taille seule du plantain ne suffit pas.
- **Eau** : la couleur de la terre dit quand arroser, et quand attendre.
- **Terre** : l'argile humide et l'ombre se réchauffent plus tard ; leurs plantes restent pourpres plus longtemps au printemps.
- **Relève** : une touffe qui s'étend se voit seule, aucun signe à ajouter.

## Le coût
- La couleur de la terre passe par la carte du sol déjà envoyée à l'écran : presque rien [estimé].
- Les feuilles pourpres suivent le même chemin que les feuilles jaunes : une teinte de plus, non mesurée.

## Le conseil
- Les feuilles pourpres, et les fils blancs sous la bêche : deux signes vrais, qui apprennent quelque chose au bon moment.

## Choix techniques pris
- Un seul seuil par étage de sécheresse, avec une marge, pour que la terre ne clignote pas d'une semaine à l'autre.
- La prise du phosphore ralentit quand la terre est sous 13 °C environ, dans l'étage du haut, le seul dont le jeu connaît la température ; le signe se calcule sur ce que la plante a vraiment reçu, il a donc deux causes.
- Première lecture, tout le monde voit « feuilles pourpres » ; une fois le signe appris, l'info-bulle dit laquelle : terre froide, ou terre pauvre et réseau faible.

## Sources
- Terre mouillée : [Scientific American](https://www.scientificamerican.com/article/soil-science-how-moist-is-that-mud/), lu par extrait. Séchage de la surface : dossier de l'eau.
- Phosphore : [université de Californie](https://ipm.ucanr.edu/home-and-landscape/phosphorus-deficiency/), [université du Maryland](https://extension.umd.edu/node/1179)
  et [université du Montana](https://www.montana.edu/extension/lila_extn/lila_summer_21/PlantNutrientDeficiencySymptoms.html), lues par extraits.
- Froid et phosphore : [université du Michigan](https://www.canr.msu.edu/news/are_phosphorus_applications_under_plastic_mulch_really_necessary), seuil de 13 °C pour les jeunes plants ;
  [maïs, 1984](https://agris.fao.org/search/es/records/65e0069f0f3e94b9e5de9ac4) et [pin, 1970](https://publish.csiro.au/sr/SR9700031), c'est la racine qui ne pousse plus. Lus par extraits.
- Réseau sans champignon visible : [cours de botanique de Geneseo](https://milnepublishing.geneseo.edu/botany/chapter/glomeromycota/), lu par extrait.

## Décisions
### DEC-28 — Des feuilles pourpres disent que la plante n'a pas son phosphore, parce que la terre en manque ou parce qu'elle est froide
- **État** : prise le 2026-12-23
- **Pourquoi** : le froid est ajouté par Nico, et confirmé par les sources. Au printemps, le pourpre qui s'en va tout seul dit le froid ; celui qui reste dit la faim.

### DEC-29 — Quand on bêche, des fils blancs se montrent un instant dans la motte retournée
- **État** : prise le 2026-12-23
- **Pourquoi** : on apprend ce qu'on casse au moment où on le casse.

### DEC-61 — Le premier pourpre se voit trop tard pour les 40 semaines d'EX-41 : on allonge l'observation ?
- **État** : prise le 2026-12-31
- **Pourquoi** : EX-41 regarde le carnet pendant 40 semaines. L'écran n'y montre qu'un seul pourpre, une phacélie semaine 33, presque invisible et à un millième d'être cachée. Il se voit nettement au printemps suivant : dès la semaine 43, sur 17, 7 et 12 plantes à la fois [`full`, graines 42, 7, 2026, une partie chacune, règle de la vue rejouée en Python]. L'exigence regarde donc juste avant que l'événement arrive.
- **Options** : A, garder 40 semaines, et juger sur un pourpre que personne ne verrait ; B, 52 semaines, une année entière ; C, comme B, et le carnet ne note que le pourpre bien visible
- **Conseil** : B. Le seuil ne bouge pas, le jeu non plus. Ce que ça coûte : le carnet peut noter un premier pourpre très pâle quelques semaines avant qu'on le remarque. C reste possible après la recette, si cela gêne.
- **Réponse de Nico** : pas encore vue ; conseil B suivi pendant la nuit d'autonomie qu'il a donnée (règle « mesure mal posée »), **à confirmer à la recette**.

### DEC-62 — En jouant, le joueur ne peut jamais comprendre le pourpre : comment le gagne-t-il ?
- **État** : prise le 2026-12-31
- **Pourquoi** : le carnet explique une première fois quand le sujet est compris (EX-41). Il faut six preuves, et le phosphore n'en reçoit qu'une, le premier pourpre. Sans réglage d'aide, la cause ne serait jamais dite, comme pour les sujets de D95.
- **Options** : A, chaque espèce DIFFÉRENTE que l'écran montre pourpre pour la première fois compte pour une preuve : on comprend en reconnaissant le même signe sur plusieurs plantes ; B, laisser ainsi, et attendre D95 ; C, expliquer le pourpre tout de suite, sans palier
- **Conseil** : A. C'est la méthode du jeu, observer puis recouper ; les seuils ne bougent pas, ni le jardin. Ce que ça coûte : un détecteur de plus, regardé chaque semaine tant que le sujet n'est pas compris.
- **Réponse de Nico** : pas encore vue ; conseil A suivi pendant la nuit d'autonomie qu'il a donnée, **à confirmer à la recette**.

### DEC-65 — La terre craquelée ne se voit pas, et le sol a l'air paillé : comment le montrer ?
- **État** : prise le 2026-12-31
- **Pourquoi** : à la recette, Nico n'a vu aucune terre craquelée pendant l'été, et trouve au sol des traînées jaunes qui ressemblent à de la paille. La litière et le paillis sont dessinés par-dessus les fentes.
- **Options** : A, une litière plus discrète, qui laisse voir les fentes ; B, des fentes dessinées par-dessus la litière
- **Conseil** : A
- **Réponse de Nico** : 2026-12-31, ni l'une ni l'autre telle quelle : « il faut refaire le splat d'une tuile de terre pour qu'il n'y ait pas ces traînées jaunes qui ressemblent à de la paille par défaut. De la terre c'est de la terre, à la limite il peut y avoir de l'herbe dessus ou du chiendent, mais sinon c'est de la terre marron ». Donc : terre brune par défaut, sans traînées jaunes ; seul un vrai paillis posé garde l'air paillé.

### DEC-66 — Le sable sec : comment le distinguer ?
- **État** : prise le 2026-12-31
- **Pourquoi** : à la recette, une fois la terre brune, Nico trouve que le sable ne se distingue pas bien des autres terres. Le jeu lui dessine les mêmes fentes qu'à l'argile, dans un brun voisin.
- **Options** : A, le sable ne se fend jamais : sec, il est pâle et meuble, mouillé, nettement plus sombre ; B, garder les fentes et n'éclaircir que la couleur
- **Conseil** : A, c'est la nature : des grains sans argile ne se collent pas, donc ne se fendent pas
- **Réponse de Nico** : 2026-12-31, A : « du sable sec n'est pas craquelé, il est juste plus volatile et moins agrégé, et pas de la même couleur que du sable humide ». La terre craquelée des autres sols est « satisfaisante », leur couleur est bien.

### DEC-67 — EX-15 : où mesurer que la terre mouillée est plus sombre ?
- **État** : prise le 2026-12-31
- **Pourquoi** : la mesure se fait pendant qu'il pleut, à travers le voile gris de la pluie. Depuis que la terre sèche est brune (DEC-65), ce voile cache presque tout l'écart : 14,8 et 3,7 % ; sans lui, 46,8 et 37,6 % [2 zones, graine 42].
- **Options** : A, mesurer sans la couche de pluie, seuil inchangé ; B, alléger la brume de pluie ; C, foncer encore la terre mouillée, presque noire quand la pluie s'arrête
- **Conseil** : A, le sol fait bien ce qu'on veut, et on ne change rien de ce que Nico a trouvé bien ; B reste possible s'il trouve que la pluie cache trop le sol
- **Réponse de Nico** : prise par défaut le 2026-12-31 (A), confirmée le même jour : « on la laisse »

### DEC-68 — Comment voir qu'une plante a soif ?
- **État** : prise le 2026-12-31
- **Pourquoi** : le signe était porté par la feuille, quelques pixels à ×4 : « impossible de voir la soif sur les feuilles, la résolution est trop faible »
- **Options** : A, tout le pied change de port et pâlit, lisible à la silhouette dès ×2 ; B, garder le signe sur la feuille, à ×8 ; C, un repère dessiné au-dessus de la plante
- **Conseil** : A
- **Réponse de Nico** : 2026-12-31, A, et mieux : « la feuille doit aussi se refermer et se redresser, avoir moins de surface d'évaporation. chaque plante a sa stratégie, après il y a aussi les plantes grasses, les épineux ». Donc un port de soif par famille, sur tout le pied, détaillé ci-dessous

Le port de soif par famille (DEC-68). Soif légère : la plante se protège. Soif forte : elle cède, tout s'affaisse et pâlit.

- Herbes à feuilles larges et tendres (tomate, courgette, basilic, consoude, ortie, menthe, violette) : les feuilles pendent, la tige se courbe.
- Graminées et bambou : la feuille se roule en aiguille et se dresse, la touffe devient grêle.
- Légumineuses (trèfle, minette, haricot) : les folioles se replient l'une contre l'autre et se dressent, le tapis se creuse.
- Gris de garrigue (lavande, thym, armoise) : presque rien, le coussin se resserre et grisonne, en dernier.
- Arbres feuillus : feuilles enroulées, houppier plus maigre et plus pâle ; le sapin ternit.
- Sphaigne et rossolis : la sphaigne blanchit et se rétracte.
- Aucune plante grasse ni épineuse au catalogue : D217.

