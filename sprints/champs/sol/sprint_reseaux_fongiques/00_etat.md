# Sprint RÉSEAUX FONGIQUES — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 5 sur 7, après `sprint_nourriture_racines`). Conception : `docs/champs/sol/conception_reseaux_fongiques.md`.
**Exigences** : EX-23 à EX-31, EX-45 ; EX-20 à rejouer (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Correction 1 (2026-12-25, après la vérification) : EX-23 et EX-29 tenues
**Golden `b15789df…` (avant `4babb180…`), population `cd64e005…` (avant `3540e405…`)**, re-figés à la seconde moitié et à elle seule (DEC-53). Vigueur 137/137 inchangée. Pont `0.6.56` inchangé, aucun C#.

### Seconde moitié : le réseau ne livre que le phosphore qui manque (DEC-53, option A)
**Le changement** : prise du haut × (1 + 1,5 × réseau × part de phosphore que la plante n'a pas trouvée la semaine d'avant), au lieu de × (1 + 1,5 × réseau). Trois lignes dans `sim/engine/prelevement.py` (`demander`), aucun chiffre nouveau. C'est l'essai de la première moitié, gardé tel quel après l'avoir comparé à quatre autres règles.

**Vérifié avant de le garder**
- *Quand la mesure est prise* : `nutrition_sentie` est écrite à la fin de l'étape 8, après que la terre a servi ; la demande de la semaine suivante la lit. Une semaine de retard, sans effet d'ordre entre plantes.
- *Plante qui vient de naître ou qui quitte son pot* : jamais mesurée, elle reçoit toute l'aide une semaine. *En pot* : elle ne passe pas par ce calcul. *Sans besoin* : sa demande est nulle, rien à livrer.
- **La paie (DEC-20) et la livraison ne se règlent PAS sur le même nombre, et c'est voulu.** La paie lit la terre SEULE : si elle comptait l'aide, la plante cesserait de payer dès qu'on la sert et perdrait son réseau. La livraison lit ce qui manque une fois l'aide comptée. Elles s'accordent : tant qu'il manque du phosphore, la plante offre au moins 0,4 de la paie pleine ; au-dessus de l'équilibre, elle ne reçoit plus rien.
- ⚠ **« Une plante affamée en reçoit autant qu'avant » n'est vrai que pour celle qui ne trouve rien.** À demi servie, elle ne reçoit plus que la moitié de l'aide.

| Règle essayée [banc, 12 graines, une partie chacune] | dix-huit serrés, à −10 % ou mieux | pire |
|---|---|---|
| avant | 8 sur 12 | +3 % |
| réglée sur la paie (terre seule, 0,6 à 1,2) | 8 sur 12 | +3 % |
| juste de quoi combler le manque | 8 sur 12 | +3 % |
| ce qui manque à la terre seule | 10 sur 12 | −6 % |
| pleine sous 0,6, puis en pente | 11 sur 12 | −6 % |
| **ce qui manque encore, aide comptée (gardée)** | **12 sur 12** | **−12,5 %** |

**D'où vient la dérive du golden** : la même copie, avec ce seul facteur remis à 1, rend `4babb180…` et `3540e405…`. La semaine 1 est identique ; la première différence est en semaine 2, la première où une mesure existe. Dans le petit monde du golden, la terre du nord garde 0,92 de phosphore contre 0,87 en semaine 26, 0,75 contre 0,66 en semaine 52 ; en semaine 104, 93 plantes contre 80, toutes du trèfle (86 contre 73), et 0,09 de phosphore contre 0,10 : ce qu'elles n'ont plus gaspillé, elles sont plus nombreuses à le manger [une graine].

**EX-29** [une partie par case ; dix graines jamais vues : 19, 55, 202, 505, 1618, 2718, 5150, 8080, 60606, 90210]
| Sucres du plantain après moutarde, avant → après | 42 | 7 | 2026 | dix graines jamais vues |
|---|---|---|---|---|
| neuf pieds | −22 → −22 % | −33 → −33 % | −21 → −21 % | 10 → 10 sur 10, pire −16 → −16 % |
| dix-huit en damier | −20 → −25 % | −34 → −34 % | −20 → −24 % | 10 → 10 sur 10, pire −11 → −17 % |
| dix-huit serrés | −11 → −24 % | −36 → −36 % | −11 → −23 % | 4 → 10 sur 10, pire −2 → −17 % |

- Avec les neuf graines du réglage en plus, 66 parties sur 66 tiennent ; la pire est la 11 en semis serré, −12,5 %, où des plantains d'après blé meurent (350 pieds × semaines contre 411).
- **Pourpres** : plus après la moutarde dans les 66. À neuf pieds, 112 / 101 / 112 pieds × semaines contre 0 / 0 / 0 après le blé (avant : 165 / 128 / 191 contre 35 / 38 / 39) ; serrés, 408 / 411 / 409 contre 70 / 89 / 53 (avant, après blé : 248 / 260 / 244) [42, 7, 2026].
- **La leçon se voit mieux** : les neuf d'après moutarde sont pourpres de la semaine 58 à la 66, et plus aucun à partir de la 68 ou de la 69 ; ceux d'après blé ne le sont plus jamais après la 55 [42, 7, 2026].
- D'où viennent les sucres, remesuré : azote rendu égal en semaine 29, −20 / −35 / −20 % ; même paille aussi, −8 / −14 / −4 %. Le pourpre vient maintenant du seul réseau : rendu égal au printemps, il passe de 112 / 101 / 112 à 21 / 2 / 29 [mêmes graines].

**Les autres exigences : toutes tenues**, rejouées par le pont avec mes propres mesures, avant et après [42 / 7 / 2026, une partie chacune]. « = » : même résultat qu'avant, à un arrondi près.
| | Après | |
|---|---|---|
| EX-5 | +14,2 / +14,5 / +15,0 % d'azote (5 exigés) | = |
| EX-7, EX-8 | levées 94 / 110 / 85 % (60) ; survie sous l'arbre 70 / 48 / 71 % contre 98 / 100 / 100 (au moins 25, et moins qu'en terre libre) | = |
| EX-10 | courtes semaine 15 / 16 / 17, arbres 18 / 19 / 22, consoude jamais / 21 / jamais | = |
| EX-18 | printemps, sable 1,58 / 1,67 / 1,46 fois l'argile ; été, argile 1,31 / 1,56 / 1,41 fois le sable (1,1) | = |
| EX-19 | la courte gagne 11,5 / 12,2 / 11,2 % de plus en terre arrosée (5) ; la profonde tient mieux le sable sec | 11,1 / 11,8 / 10,8 avant |
| EX-20 | terre riche verte dès la semaine 4 ; pauvre, 9 pourpres sur 9 en semaine 20 | = |
| EX-22 | 0,346 contre 0,320, +8 % (5) [une seule mesure] | = |
| EX-23 | 0 champignon de l'humus sur les moitiés bêchées, au moins un sur une moitié intacte, 12 essais sur 12 [deux moitiés, bêche au premier mars ou au suivant] | = |
| EX-24 | 0,38 / 0,38 / 0,37 (0,5 au plus) | = |
| EX-25 | 0,00 juste après ; retour du bord sur 91 tuiles sur 96 [mêmes 12 essais], NE toujours | 92 avant |
| EX-27 | aucune baisse, 1000 parcelles | = |
| EX-28 | 0,12 à 0,15 de ce qu'il est après blé (0,5) [66 parties] | = |
| EX-30 | −47 / −47 / −48 % (−20) | = |
| EX-31 | 3 / 3 / 4 tuiles au plus (4) ; un calendrier par réseau | = |
| EX-45 | affaibli 0,63 → 0,27, 0,63 → 0,11, 0,60 → 0,24 ; sain, aucun écart | = |

**Le jardin à trois ans** [`full`, sans jardinier, une partie par graine]
| Troisième été (semaine 26), avant → après | 42 | 7 | 2026 |
|---|---|---|---|
| phosphore du haut, part de l'ouverture | 0,73 → 0,83 | 0,71 → 0,79 | 0,77 → 0,83 |
| plantes pourpres au printemps | 76 → 69 % | 83 → 77 % | 80 → 77 % |
| plantes pourpres l'été | 48 → 39 % | 70 → 60 % | 59 → 49 % |
| l'été, sans trèfle ni bambou | 25 → 20 % | 30 → 20 % | 27 → 18 % |
| plantes | 468 → 526 | 473 → 576 | 299 → 380 |
| … bambou | 93 → 130 | 138 → 220 | 130 → 195 |
| … trèfle | 258 → 282 | 211 → 232 | 87 → 108 |
| … toutes les autres | 117 → 114 | 124 → 124 | 82 → 77 |
| espèces | 33 → 32 | 34 → 34 | 33 → 32 |
| réseau des racines, moyenne des tuiles | 0,81 → 0,81 | 0,84 → 0,82 | 0,75 → 0,75 |
| nourriture des pommiers (ce qui manque le plus), moyenne de l'année jusque-là | 0,48 → 0,57 | 0,40 → 0,47 | 0,49 → 0,57 |
| vie du sol, fin de l'an 3 | 0,271 → 0,265 | 0,271 → 0,264 | 0,262 → 0,254 |
| temps d'une semaine, moyenne de l'an 3 [six parties ensemble] | 1,71 → 1,83 s | 1,81 → 2,00 s | 1,42 → 1,61 s |

- **Le phosphore épargné va au bambou et au trèfle, pas aux autres.** Pareil sur trois graines de plus (99, 314, 1234) : bambou 91 → 105, 137 → 171, 51 → 53 ; les autres 100 → 95, 150 → 155, 101 → 103.
- **Le plantain disparaît du troisième été dans 2 parties sur 6** (3 → 0 en 2026, où il en revient 2 à la fin de l'an 3 ; 1 → 0 en 1234), l'achillée dans une (1 → 0 en 42). Si peu de pieds qu'un hasard suffit.
- Le temps suit le nombre de plantes : par plante, il baisse dans les six parties.
- Pommier le plus mal nourri de l'an 3 : 0,19 → 0,18, 0,21 → 0,16, 0,29 → 0,26 en 42, 7, 2026, mais mieux dans les trois autres. Sans doute l'azote, partagé avec plus de monde [pas vérifié].
- **Le premier automne rougit deux à trois semaines plus tard** : fin novembre, 18 plantes pourpres contre 48, 10 contre 31, 34 contre 78 [42, 7, 2026].

**Contrôles** : `test_echange` 42/42, cinq neufs (rassasiée par la terre ou grâce au réseau, rien de plus ; affamée, autant qu'avant ; entre les deux, une pente ; dans le tick aussi). Sur l'ancien moteur, quatre échouent, celui de la plante affamée passe, comme il se doit. `test_moutarde_ble` 46/46, avec la graine 11 en semis serré.
**Contrôle adapté, aucun seuil déplacé** : au pont, `cause_pourpre` (section 35) se compte fin décembre et non fin novembre, 47 pourpres sur 166 [graine 7].
**Suites** : toutes jouées sauf `test_epaisseur_500ans`. Pont, 34 sections, 496/496. Les sept rouges connues, mêmes messages qu'avant. Une rouge neuve, `test_trefle_cycle`, reprise à la relecture (ci-dessous).
**Tailles** (code pur) : `prelevement.py` 109, `test_echange.py` 278, `test_moutarde_ble.py` 149, `bancs/reseaux.py` 93.

**Tranché à la relecture : `test_trefle_cycle` (DEC-54).** Il voulait un pied de trèfle vivant six ans après, dans un seul monde sans levée de graines : il n'en restait qu'un, il n'en reste plus. À six ans, la colonie tient 8 fois sur 12 avant, 7 sur 12 après ; à quatre ans, 12 sur 12 des deux côtés [une partie par graine]. Il regarde maintenant à quatre ans, graines 42, 7 et 2026, et passe sur les deux moteurs.

**Chiffres devenus faux plus bas dans ce fichier** (mesurés avec l'ancienne livraison) : le tableau d'EX-29 de la première moitié ; aux points « À DIRE À NICO », tronçon 05 point 2 (la semaine 69), tronçon 04 point 1 (les pourpres), tronçon 02 points 1, 2 et 4 (trèfle et bambou à cinq ans, pourpre, pommier de S) ; aux « Mesures du 02 », pommier, plantes et vie du sol ; « le phosphore du haut baisse d'année en année ». Le sens reste, sauf pour le pourpre de juillet. Rien n'a été remesuré à cinq ans.

**Découvertes de la seconde moitié, à placer**
- **UC-6 dans `00_epic.md`** dit qu'en juillet le signe est encore là mais que l'œil ne le voit presque plus : faux maintenant, le plantain d'après moutarde n'est plus pourpre à partir de la semaine 68 ou 69. Les semaines à regarder, 59 à 64, restent bonnes.
- **Un bac dont les racines sont descendues dans la terre reçoit encore toute l'aide**, faim ou pas : il puise par `plant_uptake`, qui ne connaît pas ce que la plante trouve. Pas touché.
- **La mesure de la semaine doit être sauvée avec la plante** quand la sauvegarde existera, comme la mémoire du phosphore : sinon une partie rechargée livre une semaine de trop. Noté dans `plants/base/instance.py`.
- **Pour `sprint_releve_vivaces`** : le bambou part de plus haut, 105 à 220 pieds au troisième été dans cinq parties sur six.

### Première moitié : la bêche vide la réserve, et la scène de la moutarde
Golden `4babb180…` et population `3540e405…` inchangés à cette moitié.

**EX-23, la cause** : la bêche coupait les fils mais laissait leur réserve pleine. Sur une terre riche en humus, le réseau revient à 0,08 à 0,7 dès l'automne, et il montrait aussitôt des champignons. **Le changement** : la bêche vide aussi la réserve de la parcelle qu'elle coupe (`eco.coupes`), qui la refait au même rythme qu'après une sortie. Aucun chiffre nouveau.
- Champignons de l'humus sur les moitiés bêchées, au premier automne : 0 dans 20 cas sur 20 [graines 42, 7, 2026, 1, 99 × 4 moitiés, les 8 tuiles bêchées ensemble en mars de l'an 2, une partie chacune], contre 8 cas sur 12 en montrant avant [42, 7, 2026]. Aucune tuile qui en montrait sur sa moitié intacte ne les perd.
- **Sans bêche, le jardin est le même, au champignon près** : 442 / 633 / 646 / 764 champignons × semaines, mêmes places, avant et après [graines 42, 7, 2026, 314, ouverture normale, 145 semaines]. Avec la bêche, réseaux et réserves des plantes sont identiques aussi [42, 7, 2026, 40 semaines] : EX-20, 24, 25, 27, 31 et 45 ne pouvaient pas bouger.
- **Vu en passant, pas corrigé** : en graine 314, aucun champignon de l'humus dans tout le jardin au deuxième automne, même sans bêcher et déjà avant cette correction. Ils étaient sortis au printemps. « Au moins un sur la moitié intacte » n'y est donc pas tenu.

**EX-29, la cause, en deux couches.**
1. *La scène* : partie avec tout son azote, la terre ouvrait l'an 2 juste au seuil où un plantain commence à en manquer. Et une gelée de mars tuait toute la moutarde à 4 graines sur 12. Corrigé dans `bancs/reseaux.py` : terre usée (ni azote, ni phosphore dans le dessus, trois quarts du phosphore dessous), pas de gelée tardive.
2. *Le moteur* (corrigé à la seconde moitié) : un réseau plein multiplie la prise de phosphore par 2,5 même pour une plante qui n'en manque pas. Dix-huit plantains serrés vident ainsi le dessus dans l'été, et ceux d'après blé manquent de phosphore à leur tour.

⚠ Tableau d'avant la seconde moitié :
| Sucres du plantain après moutarde | 42 | 7 | 2026 | graines jamais vues pendant le réglage |
|---|---|---|---|---|
| neuf pieds | −22 % | −33 % | −21 % | 9 sur 9 à −10 % ou mieux, pire −16 % |
| dix-huit en damier | −20 % | −34 % | −21 % | 16 sur 17, pire −7 % |
| dix-huit au hasard | −15 % | −33 % | −18 % | 7 sur 9, pire −4 % |
| dix-huit groupés au centre | −11 % | −33 % | −13 % | 3 sur 9, pire −1 % |
| dix-huit coude à coude | −11 % | −36 % | −11 % | **7 sur 17, pire +3 %** |

[une partie par case ; avant, en damier : −3 / −23 / −8 %]. Les pourpres sont plus nombreux après la moutarde dans les 70 parties, sans exception. Le réglage a été choisi parmi quinze terres sur dix graines, où 118 semis sur 120 tenaient : ce compte était flatté, d'où la dernière colonne.
**Aucune des quinze terres ne tient les deux moitiés d'EX-29 en semis serré** : plus de phosphore sauve les sucres et efface le pourpre, moins fait l'inverse.

**La piste du moteur, posée à Nico puis suivie (DEC-53)** : que le réseau n'apporte que le phosphore qui manque encore. Essayée ici dans une copie, 34 parties sur 34 tenues ; faite et mesurée à la seconde moitié. Avec l'ancienne scène, la graine 9999 échouait encore : il fallait les deux.

**D'où viennent les sucres perdus : la phrase du tronçon 04 est à corriger.** Ce n'est pas surtout l'azote que la moutarde a pris. Azote rendu égal à la fin des deux cultures (semaine 29), l'écart reste à −20 / −35 / −20 %. Même litière et même matière à demi digérée des deux côtés à cette date : il tombe à −9 / −11 / −5 %. C'est la **paille du blé**, trois à quatre fois plus abondante, qui rend son azote tout l'automne [neuf pieds, graines 42, 7, 2026]. Dans l'ancienne scène aussi : −9 / −20 / −15 % et −8 / −7 / −6 %. À dire dans DEC-50 et dans l'encyclopédie.

**Contrôles ajoutés** : `test_sorties` (4, 47/47) et `test_moutarde_ble` (semis serré à chaque graine, graine 5 qui gèle, ciel de 40 graines ; 42/42). Joués sur l'ancien code, 3 et 5 échouent. ⚠ Le semis serré y passait de peu ; plus depuis la seconde moitié.
**Suites** : vigueur, réseaux 38/38, échange 37/37, mycélium 33/33, parasite 26/26, fongique 28/28, vision 38/38, souches 20/20, pont 34 sections 496/496.

**Ce que le joueur perd** : une parcelle bêchée ne montre plus de champignons de l'humus pendant 90 semaines, ni ceux des arbres (cèpes, amanites) pendant 104, au lieu de quelques mois. Bêchée en mars, elle n'en remontre donc que dans la troisième année, à partir des semaines 112 à 130 [graines 42, 7, 2026, deux moitiés chacune] ; avant, dès la semaine 82 à 84 pour l'humus. Le banc de la moutarde n'est plus une bonne terre, et le pourpre y est un peu plus pâle qu'aux captures du 05, pas refaites. Pour la seconde moitié : points 4 et 8 de « Ce que le joueur perdrait ».

## À DIRE À NICO (tronçon 05)
1. **Les fils blancs se voient bien** quand on bêche, dès le palier ×2, et la différence entre une terre ordinaire et une terre pleine de réseau saute aux yeux. Une terre déjà bêchée n'en montre aucun. À toi de dire si deux secondes suffisent.
2. **Après la moutarde, regarde tôt : de la mi-mai à la mi-juin** (semaines 59 à 64 depuis l'ouverture), pas jusqu'à la mi-juillet. ⚠ Depuis la correction 1, le jeu lui-même n'en compte plus aucun en semaine 69. En semaine 69 le jeu compte encore 9 plantains pourpres sur 9 et l'info-bulle le dit, mais à l'écran la plupart sont redevenus presque tout verts [graine 42, une partie].
3. **Les amanites sortent en rang, comme plantées au cordeau** : douze en ligne au bord de la tuile SO [graine 7, semaine 35]. Le réseau y est plein sur quatre parcelles de suite, et chacune en montre trois. Est-ce que ça te gêne ?
4. **L'armillaire et les champignons du bois se cachent** : leur info-bulle sort, mais l'œil ne trouve pas le champignon sous les feuilles d'automne [quatre endroits, graine 7]. C'était déjà vrai avant.

## À DIRE À NICO (tronçon 04)
1. **Après la moutarde, ce n'est pas l'absence de champignons qui fait perdre des sucres au plantain, c'est l'azote que la moutarde a pris.** Le plantain gagne bien 12 / 25 / 18 % de sucres en moins qu'après le blé (EX-29 tenue). Mais si on rend le réseau égal des deux côtés au printemps, l'écart ne bouge pas : 12 / 24 / 18 %.
   Si on rend l'azote égal, il tombe à 5 / 5 / 4 % [banc, graines 42, 7, 2026, une partie chacune]. Le test du 02 (terre tenue) dit la même chose. Ce que les champignons changent, c'est la **couleur** : 207 / 203 / 199 plantains pourpres × semaines après la moutarde contre 71 / 70 / 73 après le blé.
   Raison : une plante sans réseau reçoit moins de phosphore, mais ne lui paie rien non plus. La leçon « la moutarde affame la culture d'après » est donc vraie, pour une autre cause que celle qu'UC-6 raconte. **Rien n'a été réglé.** L'encyclopédie devra dire les deux (sprint « lire sous terre »).
   ⚠ Chiffres et cause revus à la correction 1 (en haut) : l'azote en plus vient surtout de la paille du blé, et il n'y a plus de pourpre après le blé.
2. **La souche déjà prise ne se défend bien que si elle l'est à fond.** Occupée à 1, le parasite y prend 0,37 à 0,38 de ce qu'il prend sur l'autre (EX-24 tenue) ; à 0,8, 0,45 ou 0,46 ; à 0,6, 0,55 ou 0,56, et l'exigence ne tiendrait plus [104 semaines, graines 42, 7, 2026, une partie chacune].
   Or au jardin les champignons du bois ne dépassent pas 0,45 / 0,44 / 0,53 la première année [mêmes graines, bois à 1 ou plus]. La protection y sera donc plus faible qu'au banc.

## À DIRE À NICO (tronçon 03)
1. **Bien plus de cèpes et d'amanites.** Champignons des arbres : 900 contre 85 avant ; dedans, 273 amanites phalloïdes (mortelles) contre 26, et 327 tue-mouches (vision) contre 16 [champignons × semaines, neuf graines, deux ans, une partie chacune].
   Leur réseau est plein presque partout, donc trois champignons par parcelle au lieu d'un. Chaque coin de 3 m n'en montre pourtant qu'une fois tous les deux ans. Pour en voir moins : allonger `repos` dans la fiche `RACINES`.
2. **L'armillaire se fait rare et petit** : 140 contre 262, et 0,5 de Vigueur par champignon contre 2,6 [mêmes parties]. Il ne sort plus sur tout bois mort, seulement là où vit le parasite. Sans forêt (graine 42) : aucun en deux ans, contre 1 avant.
3. **Les champignons sortent par côté du jardin**, un côté par semaine. C'est ce qui empêche tout de sortir ensemble. À regarder en jeu : est-ce que ça paraît naturel ?

## À DIRE À NICO (tronçon 02)
⚠ Points 1, 2 et 4 : chiffres d'avant la correction 1. Le bambou et le trèfle ont repris une part de ce recul, et la terre rougit moins.
1. **Moins de trèfle et de bambou.** À cinq ans, 192 / 128 / 222 pieds des deux contre 412 / 267 / 439 avant ; les autres espèces, elles, gagnent : 221 / 205 / 159 pieds contre 182 / 188 / 139 [graines 42, 7, 2026, une partie chacune].
   Un réseau plein multiplie par 2,5 la prise de phosphore de tout le monde, et le haut du sol se vide : 0,67 / 0,68 / 0,69 à cinq ans contre 0,92 / 0,86 / 0,90. Avec l'ancien bonus (0,4), près des deux tiers du recul du trèfle disparaissent [semaine 104, mêmes graines].
   Va dans le sens de `sprint_releve_vivaces`, qui doit freiner ces deux tapis. Rien réglé.
2. **Le pourpre : moins au printemps, pas moins l'été.** Part des plantes qui le MONTRENT, semaines 1 à 8 : 37 / 32 / 62 % l'an 2 contre 63 / 55 / 82, puis 69 / 78 / 81 % l'an 3 contre 90 / 86 / 92. Mais au 2e été, la part pourpre ne baisse pas : 48 / 48 / 65 % contre 50 / 43 / 58
   (sans trèfle ni bambou, 10 / 8 / 11 % contre 8 / 7 / 12). Et l'été elle se VOIT davantage : 9 / 11 / 19 % l'an 3 contre 4 / 5 / 6 [semaines 14 à 26, graines 42, 7, 2026, une partie chacune]. DEC-45 dit de ne rien régler.
3. **Après la bêche de mars, le réseau ne revient pas en 40 semaines sur les tuiles S et SE**, aux trois graines, alors qu'elles sont plantées. S : 2 à 4 des 11 parcelles du bord n'ont pas de plante, et le rang n'offre au réseau que 0,45 de ce qu'il lui faut ; SE : presque tout est planté, mais le rang offre 0,6 sur une terre assez
   sèche [moyennes de 26 semaines, trois graines]. Exigence EX-25 laissée telle quelle : la tuile bêchée décide du résultat.
   **Corrigé au 03** : ces mesures bêchaient semaine 11, fin mai. Bêchées en vrai mars (semaine 1), S revient 6 fois sur 6 et SE 5 sur 6 [42, 7, 2026, deux moitiés, vraie bêche]. Rien à trancher.
4. **Le pommier de la tuile S reste juste sous 0,6 de nourriture à la graine 42** (0,585), malgré le réseau et l'allée enrichie. Aux deux autres : 0,608 et 0,618.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_quatre_reseaux.md` | INCHANGÉ `895fbf92…` | fait |
| 02 | `02_echange_et_parasite.md` | re-figé `4babb180…`, le SEUL des cinq tronçons (puis `b15789df…` à la correction 1) | fait |
| 03 | `03_beche_et_sorties.md` | INCHANGÉ `4babb180…` | fait |
| 04 | `04_pont_et_bancs.md` | INCHANGÉ `4babb180…`, pont `0.6.56` | fait |
| 05 | `05_vue_godot.md` | INCHANGÉ `4babb180…`, pont `0.6.56` (une clé de légende ajoutée) | fait |

Strictement en série. L'empreinte de `test_population` bougera sans doute avec le golden au 02 : la re-figer avec sa raison, et la donner ici.

## Valeurs après le 01
**Golden `895fbf92…`, population `143a9e17…`, vigueur 137/137 : inchangés.** Pont `0.6.55` inchangé, aucun fichier C# touché.
Le jardin est le même qu'avant, trimestre par trimestre, pendant cinq ans, et les snapshots du pont aussi pendant 40 semaines [`full`, graines 42, 7, 2026, une partie chacune].

## Ce que le 01 a posé (à lire avant le 02)
- `fields/sous_sol/fiches_reseaux.py` : la fiche et les quatre réseaux. `reseaux.py` : ouverture et avancée. `voisinage.py` : quelles cellules se touchent. `sim/engine/reseaux.py` : sucres versés et hôtes affaiblis, puis l'appel, étape 8c du tick.
- **État** : `eco.reseaux[nom][r][c]`, de 0 à 1, pour `racines`, `humus`, `parasite` et `hotes` (mémoire des hôtes affaiblis) ; hors tuile, `h["reseaux"][nom]`. Le bois reste `eco.mycelium` : sa fiche porte `champ="mycelium"`, et l'avancée la saute.
- **Pour le 02** : retirer `champ` ne suffit pas à faire avancer le bois, qui a sa propre formule. `sucres_verses` lit tout `plant.part_racinaire` : à remplacer par la seule part du réseau. Les non-hôtes sont dans `RACINES.non_hotes`.
- `eco.bois_semaine[r][c]` : le bois mort de la semaine, relevé par `tick_mycelium` et relu par le parasite. Rien n'en dépose entre les deux [vérifié 234 semaines, graines 42 et 7].

## Écarts au kickoff 01
- **La forêt ne crée pas de cellules** (point 6). Une cellule de plus se verrait au pont comme une terre où va une racine (`bloc_sous_sol`). La lisière compte donc comme une voisine à 0,3 pour les parcelles qui la touchent, et une cellule déjà née dans sa première rangée est tenue à 0,3.
- **Un réseau s'éteint sous 0,000001, pas sous 0,001 comme à l'essai.** Les spores posent au mieux 0,000125 par semaine : avec l'ancien seuil, elles ne ramenaient jamais rien, contre ce que disent la conception et le dossier.
  **Effet : sans forêt, le parasite ne s'éteint plus.** Graine 42, semaine 234 : 0,38 au plus fort, contre 0,005 avec l'ancien seuil [une graine, une partie de chaque].
- **Les champignons du bois ne disputent au parasite que le bois mort.** L'essai leur faisait aussi réduire ce qu'il prend à l'arbre vivant ; DEC-22 ne parle que de ce que les deux mangent.
- Les foyers du parasite sont tirés tuile par tuile, avec la graine du monde.

## Mesures du 01 [`full`, automate éteint, aucun geste, graines 42 / 7 / 2026, une partie chacune]
| Parcelles à plus de 0,2, sur 1188 | ouverture | semaine 39 | an 2 | an 5 |
|---|---|---|---|---|
| racines | 1188 partout | 995 / 972 / 954 | 1040 / 1061 / 995 | 1109 / 1138 / 1029 |
| humus | 0 (tout est à 0,2) | 11 / 5 / 2 | 144 / 155 / 189 | 433 / 443 / 405 |
| parasite | 0 | 0 / 0 / 0 | 0 / 5 / 2 | 2 / 62 / 27 |
| bois (`mycelium`, inchangé) | 0 | 3 / 6 / 2 | 15 / 31 / 33 | 146 / 174 / 168 |

- **Hors tuile**, le réseau des racines part de 0 et gagne l'allée et la ceinture : 0,64 / 0,50 / 0,41 de moyenne à cinq ans, dans 472 / 451 / 412 cellules.
- **Une moitié de chaque tuile vidée en semaine 3** (racines et humus, plantes laissées en place) : le rang du bord repasse la moitié du côté intact en 12 à 23 semaines sur 4 tuiles (graine 42), 17 à 21 sur 3 (graine 7), 11 à 19 sur 5 (graine 2026). Sur les autres, pas en 40 semaines.
  - Le rang du bord y a de quoi manger sur 64 à 100 % de ses parcelles ; **c'est la terre sèche du printemps et de l'été qui retient le réseau** : sur ces tuiles, l'eau le laisse avancer à 0,3 à 0,5 de sa vitesse [moyenne des 18 premières semaines, parcelles nourries]. Le dossier le voulait (« un haut sec l'endort »).
  - Soixante-dix-huit semaines après, le rang du bord est à la moitié ou plus sur 24 tuiles sur 24, le troisième rang sur 11 [trois graines, une partie chacune].
- **Au mieux** (banc, eau, chaleur et sucres au maximum) : première parcelle à la moitié en 9 semaines, pleine en 18 ; troisième rang à la moitié en 21. Les spores seules : 30 semaines.

**Temps d'une semaine** : 721 / 734 / 787 ms l'an 1 contre 714 / 705 / 759 avant, 1158 / 1270 / 1248 ms l'an 2 contre 1152 / 1263 / 1198 [moyennes, une partie par graine, les six lancées ensemble], soit 0,5 à 4 % de plus. Les réseaux seuls : 1,1 à 1,7 % du tick, de l'an 1 à l'an 5 [mêmes graines]. Sous les 6 % de la conception.
**Suites** : toutes lancées sauf `test_epaisseur_500ans`. Huit rouges, avec les mêmes messages que sur une copie du départ : `test_infobulle_vivant`, `test_peripherie`, et dans `bancs` `test_biotique`, `test_liane_relais`, `test_verger_mur`, `test_bancs_grimpe`, `test_acces_gestes`, `test_nucleation`.
Aucune neuve. `test_sim_server` 484/484. Suite neuve : `test_reseaux` 38/38 ; cinq fautes mises exprès dans une copie l'ont toutes fait échouer.
**Tailles** : `reseaux.py` 106, `voisinage.py` 50, `sim/engine/reseaux.py` 38, `fiches_reseaux.py` 21, `cellules.py` 252, `test_reseaux.py` 300 (à la norme : la suite du 02 ira ailleurs). `container.py` **342** (338 avant) : le branchement seul.

## Valeurs après le 02
**Golden `4babb180…`** (avant `895fbf92…`), **population `3540e405…`** (avant `143a9e17…`), vigueur 137/137 inchangée (`e63b9d7f…`). Pont `0.6.55` inchangé, aucun fichier C# touché.
**Raison** : la moitié des sucres racinaires ne part plus que selon le besoin de phosphore, et le réseau des racines, présent partout à 0,3 dès l'ouverture, multiplie la prise de phosphore du haut. Dès la semaine 1 du petit monde, 1,1044 de phosphore contre 1,1049 ; à deux ans 0,63 contre 0,69,
microbiome 0,138 contre 0,113, 80 plantes contre 108 [monde du golden, une graine]. Le champ des champignons du bois n'y bouge pas, à 0,0001 près. La population suit la terre et les plantes.

## Ce que le 02 a posé (à lire avant le 03)
- **La plante OFFRE, le réseau PREND** (`sim/bilan.sucres_sous_terre`). Une moitié s'écoule quoi qu'il arrive et va à la vie du sol. L'autre est offerte au réseau selon le besoin de phosphore ; il en prend `densité / 0,2`, plafonné à tout, et elle ne paie que ça. `plant.sucres_reseau` = (offert, pris).
  Le réseau se nourrit de ce qu'on lui OFFRE : s'il ne trouvait que ce qu'il prend déjà, une terre vidée ne le reverrait jamais.
- **Une seule porte par question** : `eco.reseau_au_plot(r, c, nom)` choisit entre réseau des racines et `mycelium` (pots) ; `SousSol.reseau(cellule, nom)` ajoute l'allée et la ceinture ; `reseau_sous_racines(plante, eco, nom)` fait la moyenne ; `gene_du_reseau(plante)` rend 0 pour la moutarde ; `eco.bonus_phosphore` 1,5 ou 0,4 (pots).
- `plant.echange` = (phosphore de la terre seule, sans plafond, froid compris ; réseau vu, 0 à 1). `None` en pot : l'ancienne paie.
- Le parasite se lit dans SON réseau. Le bois gagne la parcelle voisine (`reseaux._gagner_du_bord`), en plus de `tick_mycelium`.

**Réglages** : `EXSUD_REGIME_REF` 0,65 → 0,36 ; `EAU_PLEINE` 0,8 → 0,3 ; `BORD` 0,15 → 0,10 ; allée 0,4 → 0,6 en minéraux. Banc `allee` : +12,4 % d'azote avec l'apport d'en face, pour 5 % demandés [EX-5, graine 42].

## Écarts au kickoff 02
- **Le gène du réseau est devenu muet chez la moutarde, donc gratuit** (règle de D140 : un gène que rien ne lit ne coûte rien). La liste des familles sans réseau est dans `plants/caracteres.py` (`FAMILLES_SANS_MYCORHIZE`), comme celle des anthères à vibrer, et la fiche du réseau la lit : `plants` n'importe pas `fields`.
- **Un bac plein de racines boit dans la terre sous lui** (`world/container.py`) : il y lit donc le réseau des racines et le bonus 1,5. Le kickoff disait que `plant_uptake` ne servait plus qu'aux pots.
- **L'essai n'étalait pas le bois** : sa formule de contagion est neuve, celle des autres réseaux sans leur déclin, que `tick_mycelium` fait déjà.

## Mesures du 02 [`full`, automate éteint, aucun geste, graines 42 / 7 / 2026, une partie chacune]
⚠ D'avant la correction 1 (livraison du phosphore changée).
| | avant | après |
|---|---|---|
| Vie du sol (`microbiome`), semaine 52 de l'an 2 | 0,330 / 0,338 / 0,317 | 0,333 / 0,336 / 0,315 |
| La même, an 5 | 0,166 / 0,212 / 0,180 | 0,183 / 0,204 / 0,192 |
| Pommier de S, nourriture au plus bas en 5 ans | 0,557 / 0,551 / 0,549 | 0,585 / 0,608 / 0,618 |
| Le même, allée restée à 0,4 | | 0,569 / 0,581 / 0,599 |
| Le même, `growth_factor` moyen de l'an 5 | 0,72 / 0,70 / 0,71 | 0,82 / 0,84 / 0,87 |
| Plantes, fin d'an 2 | 455 / 545 / 521 | 404 / 461 / 393 |
| Plantes, fin d'an 5 | 594 / 455 / 578 | 413 / 333 / 381 |
| Parcelles à plus de 0,2 de parasite, sur 1188, semaine 260 | 2 / 59 / 27 (personne ne le lisait) | 4 / 61 / 32 |
| Arbres attaqués, arbres × semaines en 5 ans | 9 / 41 / 57 (par le bois) | 6 / 27 / 62 |

- **Sans forêt (graine 42), le parasite ne disparaît pas** : 4 parcelles à plus de 0,2 après cinq ans, 0,67 au plus fort ; aucune attaque après l'an 2 [une partie].
- **Retour après la bêche** (racines et humus vidés sur la moitié de chaque tuile, plantes en place, 40 semaines suivies) : rang du bord à la moitié du côté intact sur **18 tuiles sur 24**, en 12 à 26 semaines [bêche semaine 11] ; 15 sur 24, en 12 à 23 semaines [semaine 13].
  Avec les anciens réglages : 11 sur 24, en 12 à 20 semaines [semaine 11]. Le troisième rang ne revient sur aucune. Nourriture × eau, sur le rang du bord : 0,31 à 0,34 en S et 0,40 à 0,49 en SE, contre 0,46 à 0,78 ailleurs [moyenne de 26 semaines]. Au plus sec du jeu (0,1), le réseau garde un tiers de sa vitesse.
- **Moutarde contre blé, puis plantain** [terre tenue à 0,5 de phosphore, tests, trois graines] : réseau 0,07 / 0,07 / 0,08 contre 0,18 / 0,19 / 0,20 en semaine 56 (EX-28) ; plantain −13 / −18 / −15 % de sucres, pourpre sur 5,4 / 5,1 / 5,1 pieds sur 9 contre 2,0 / 0,8 / 1,2 (EX-29).
- **Parasite et pommier affaibli** [tests, trois graines] : réserves 0,016 / 0,000 / 0,069 contre 0,615 / 0,631 / 0,603 ; arbre sain : aucun écart (EX-45).
- **EX-20 tient** au banc `phosphore` : terre riche verte dès la semaine 4, terre pauvre pourpre sur 9 pieds sur 9 en semaine 20 [trois graines, à peu près une seule mesure].
- **EX-24, pré-mesuré** : le parasite prend, sur la souche déjà occupée, 0,35 à 0,44 de ce qu'il prend sur la libre après 104 semaines [deux souches de 9 parcelles, bois 1 à 8, trois graines]. Le bois colonise bien la souche libre, mais trop tard pour effacer l'écart.
- **Temps d'une semaine** : 905 / 891 / 978 ms l'an 1 contre 934 / 884 / 999 avant ; 1091 / 1046 / 1100 ms au printemps et à l'été de l'an 2 contre 1107 / 1062 / 1143 [semaines 10 à 61, puis 62 à 80 ; graines 42, 7, 2026, une partie chacune, les six lancées ensemble].
  La paie et la porte des réseaux ne coûtent rien de mesurable ; à surveiller avec les plantes moins nombreuses, qui en cachent peut-être un peu.
- **Suites** : toutes jouées sauf `test_epaisseur_500ans`. Sept rouges, déjà rouges au départ, mêmes messages que sur la copie de départ : `test_infobulle_vivant`, `test_peripherie`, et dans `bancs` `test_biotique`, `test_liane_relais`, `test_verger_mur`, `test_acces_gestes`, `test_nucleation`.
  `test_bancs_grimpe`, rouge avant, passe : 9 grimpantes vivantes sur 9 au lieu de 8 [un banc, une graine]. `test_sim_server` 484/484. Neuve : `test_echange` 37/37 ; huit fautes mises exprès dans une copie l'ont toutes fait échouer, une neuvième a fait échouer `test_genes_muets`.
- **Tailles** (code pur) : `test_reseaux.py` **302**, deux lignes au-dessus de la norme ; `cellules.py` 258, `test_echange.py` 240, `bilan.py` 123, `reseaux.py` 120. Déjà en vigilance avant : `constants.py` 336, `test_sous_sol.py` 315, `instance.py` 310.
- **Contrôles adaptés, aucun seuil déplacé** : ceux qui imposaient `mycelium` aux racines ou au parasite imposent le bon réseau (`test_parasite`, `test_caracteres_sol`, `test_campagnol_uptake`, `test_racines_donnent`, `test_mineraux`, `test_sous_sol`, `test_mycelium` en pot). `test_pourpre` C part sans réseau, comme avant lui.
  Au pont, `cause_pourpre` se compte fin novembre et non mi-novembre : au premier automne, 22 / 19 / 30 % de plantes pourpres au lieu de 37 / 35 / 48 [graines 42, 7, 2026, une partie chacune]. L'allée dans `test_mineraux` : 0,6 au lieu de 0,4, sa nouvelle valeur.

## Valeurs après le 03
**Golden `4babb180…`, population `3540e405…`, vigueur 137/137 : inchangés.** Pont `0.6.55` inchangé, aucun fichier C# touché.
Champignons mis à part, le pont envoie exactement la même chose qu'avant pendant 80 semaines [`full`, graines 42, 7, 2026, une partie chacune, `perf` écarté].

## Ce que le 03 a posé (à lire avant le 04)
- **Bêche** : `fields/sous_sol/reseaux.couper` met les quatre réseaux de la parcelle à 0 ; le bois mort, la souche et l'humus restent. **`part_coupee(eco, r, c)`**, de 0 à 1, se lit AVANT `becher` : c'est ce que le 04 envoie. Le parasite n'y compte pas, ses cordons sont noirs.
- **Sorties** : `fields/sous_sol/sorties.py` décide, étape 8d du tick ; `eco.sorties` = `[[r, c, espèce]]`, `eco.reserves[réseau]` = semaines de repos par coin de 3 m. La perception ne fait que lire. Les conditions de chaque réseau sont dans sa fiche (`Sortie`).
- **Trois côtés** : le jardin est coupé en trois, vu de son centre ; chacun sort une semaine sur trois, s'il a plu depuis la dernière fois, soit 0 à 2 semaines après la pluie. Un côté ne touche jamais plus de 4 tuiles sur 8 [100 graines, test].
- **Pour le 04** : le réseau d'un champignon = `REGISTRE_FONGIQUE[espèce].reseau`. Le 6ᵉ champ a un quatrième code, `p` « ronge les arbres affaiblis » ; la légende l'envoie déjà, la vue le lit sans changement. `reseau_au_plot(r, c, "bois")` marche maintenant en pleine terre.

| Fiche | densité | terre, °C | eau | repos | à l'ouverture |
|---|---|---|---|---|---|
| racines | 0,9 | 8 à 18 | 0,5 | 104 semaines | au hasard |
| bois | 0,12 | −5 à 7 | 0,5 | 4 | au hasard |
| humus | 0,08 | 4 à 18 | 0,4 | 90 | pleine |
| parasite | 0,03 | 3 à 18 | 0,4 | 13 | au hasard |

## Écarts au kickoff 03
- **Le délai n'est pas tiré au sort par coin de 3 m, et n'est pas dans la fiche : il vient du côté du jardin.** Tiré au sort, il ne tenait pas EX-31 : après trois semaines de pluie, tous les délais tombent. Un premier réglage, bon sur les trois graines hors moteur, tenait par chance : 5, 3 et 5 tuiles au vrai moteur, et trop de tuiles dans 21 parties
  sur 36 avec d'autres tirages. Le meilleur réglage cherché sur six tirages en ratait encore 25 sur 108 sur des tirages neufs. Avec les trois côtés : 0 sur 108 [hors moteur, neuf graines, 12 tirages neufs].
- Un quatrième rôle, `p` : aucun des trois ne disait vrai pour l'armillaire. Il a son texte et ses deux phrases sous vision.
- Une parcelle qui sort montre au moins un champignon : avec l'ancien calcul, un réseau à moins de 0,23 en montrait zéro.
- Retirés, leur travail étant passé au tick : `pluie_semaine_precedente` et l'ancien `role_carpophore` (ce qu'on trouve sous le champignon). `CARPO_MYCEL_MIN`, `CARPO_HUMIDE_MIN` et `BECHAGE_MYCELIUM_MALUS` restent pour mémoire. `carpophores_tuile` rend une liste, plus un couple.

## Mesures du 03 [`full`, automate éteint, une partie par graine]
| Champignons × semaines, semaines 27 à 39 (humus / bois / racines / parasite) | 42 | 7 | 2026 |
|---|---|---|---|
| An 1, avant (jeu du 02, ancienne règle) | 0 / 1 / 1 / 1 | 1 / 3 / 0 / 1 | 0 / 16 / 0 / 9 |
| An 1, après | 2 / 2 / 0 / 0 | 19 / 17 / 12 / 9 | 9 / 18 / 0 / 3 |
| An 2, avant | 6 / 6 / 2 / 0 | 24 / 20 / 1 / 23 | 33 / 33 / 12 / 33 |
| An 2, après | 30 / 18 / 96 / 0 | 14 / 32 / 54 / 29 | 15 / 42 / 24 / 5 |
| Tuiles qui sortent la même semaine, au plus, avant puis après | 4 puis 3 | 7 puis 3 | 8 puis 4 |

- **EX-31** : 4 tuiles au plus, aussi sur six autres graines (1, 2, 3, 99, 314, 12345), contre 6 à 8 avant sur cinq d'entre elles [deux ans]. Calendriers distincts : à l'automne 2 de la graine 42, humus en semaines 83, 85, 86, bois de 84 à 88, racines en 83 et 84.
- **Le jardin ne se vide pas** : des champignons 34 semaines sur 105 contre 20 [moyenne, neuf graines]. Vigueur à cueillir en deux ans : 511 contre 469 [même moyenne]. L'hiver, un peu moins de champignons du bois : 729 contre 882 [neuf graines ensemble]. Le polypore ne sort pas, ni avant ni après [mêmes parties].
- **EX-23**, vraie bêche sur la moitié de chaque tuile, chaque moitié à son tour : aucun champignon de l'humus sur la moitié bêchée, 12 essais sur 12 ; au moins un sur l'autre moitié d'une tuile, 11 sur 12 [42, 7, 2026, bêche semaine 1 ou 11]. L'échec : graine 42, moitié droite, semaine 11. ⚠ Faux quand on bêche après un an de jeu : voir la correction 1.
- **EX-25** : 0,0 juste après. Rang du bord à la moitié du côté intact en 12 à 36 semaines, avant le troisième rang : **47 tuiles sur 48** en bêchant semaine 1, 37 sur 48 en bêchant semaine 11 (S jamais, SE une fois sur deux) [trois graines, deux moitiés, 40 semaines].
- **EX-27** : aucune baisse, quatre réseaux, toutes les parcelles [42, 7, 2026].
- **Temps d'une semaine** : 888 / 920 / 950 ms contre 900 / 916 / 934 avant ; les sorties seules, 4 à 6 ms, 0,4 à 0,6 % [80 semaines, graines 42 / 7 / 2026, une partie chacune, les six lancées ensemble].
- **Suites** : toutes jouées sauf `test_epaisseur_500ans`. Sept rouges, les mêmes qu'au départ avec les mêmes messages : `test_infobulle_vivant` (son bloc des rôles est vert), `test_peripherie`, et dans `bancs` `test_biotique`, `test_liane_relais`, `test_verger_mur`, `test_acces_gestes`, `test_nucleation`. `test_sim_server` 484/484.
  Neuve : `test_sorties` 43/43 ; dix-neuf fautes mises exprès dans une copie, toutes attrapées.
- **Contrôles adaptés, aucun seuil déplacé** : `test_mycelium` (M, N) et `test_fongique` (F) passent par la sortie du tick ; pluie, chaleur, eau, densité et saison sont dans `test_sorties`. `test_vision`, `test_nourriture`, `test_corps`, `test_infobulle_vivant` suivent les nouvelles signatures et le rôle `p`.
- **Tailles** (code pur) : `sorties.py` 61, `test_sorties.py` 263, `sim/engine/reseaux.py` 54, `perception.py` 124. En vigilance, déjà avant : `container.py` 344 (342), `gestes.py` 327, `serialize.py` 382 (385).

## Valeurs après le 04
**Golden `4babb180…`, population `3540e405…`, vigueur 137/137 : inchangés. Pont `0.6.56`.** Aucun fichier C# touché, aucun fichier du moteur (`plants`, `fields`, `sim`) non plus.
Le jardin est le même : mêmes snapshots semaine par semaine que sur une copie du départ, 9ᵉ champ et version mis à part [`full` 40 semaines, graines 42, 7, 2026 ; bancs `allee`, `deux_terres`, `pied_arbre` 26 semaines, `phosphore` 20, graine 42].

## Ce que le 04 a posé (à lire avant le 05)
**Clés du pont**
- `fields` : `reseau_racines`, `reseau_bois`, `reseau_humus`, `reseau_parasite`, de 0 à 1, par parcelle de tuile, 4 décimales (`tools/simserver/reseaux_pont.py`). `reseau_bois` = `mycelium`, qui reste. **`FieldOverlay.cs` n'a pas encore de couleurs pour eux.**
- `carpophores[tuile]` : 9ᵉ champ, `racines` | `bois` | `humus` | `parasite`. Les huit premiers n'ont pas bougé.
- Réponse de `becher` : `reseau_coupe`, de 0 à 1, lu avant le geste ; 0 sur tout refus. Le parasite n'y compte pas. À l'ouverture de `full`, 0,3 partout.

**Bancs** (`bancs/reseaux.py`, catégorie « reseaux », sans herbes sauvages ni attente à l'ouverture). Semaines comptées en `step_week` depuis l'ouverture ; places dans la tuile : `x_cm = 50 c + 25`, `y_cm = 50 r + 25`. Aucun n'a besoin de `vigueur_infinie`.
| Banc | Ouvre | Tuiles | Quoi faire | Quoi lire |
|---|---|---|---|---|
| `moutarde_ble` | semaine 1 | `MOUTARDE`, `BLE`, 7 × 7, un pied par parcelle | 52 semaines ; `deraciner` ce qui vit encore (rien, aux trois graines) ; `planter` `plantain` pour r et c = 1, 3, 5, des deux côtés (18 graines, la banque en a 36) ; continuer | EX-28 : `reseau_racines`, moyenne de la tuile, après la 56ᵉ. EX-29 : `plants[].bilan` et signe `pourpre`, de la 56ᵉ à la 78ᵉ |
| `moutarde_ble_couvert` | semaine 24 | `MOUTARDE`, `NUE` | rien, 28 semaines | EX-30 : `n_milieu`, `n_fond`, moyenne de la tuile |
| `souches` | semaine 1 | `OCCUPEE`, `LIBRE`, souche sur r et c = 2, 3, 4 | rien, 104 semaines | EX-24 : `reseau_parasite`, `reseau_bois`, moyenne des neuf parcelles de la souche |
| `souches_arbres` | semaine 14 | `SAIN`, `SAIN_PARASITE`, `AFFAIBLI`, `AFFAIBLI_PARASITE` | rien, 26 semaines | EX-45 : `plants[].reserves` (la clé manque sur un arbre mort) |

- **Carrés échangés** : `python3 -m tests.bancs.test_moutarde_ble echange mesure`, de même `test_souches`. Sans `echange`, mêmes chiffres à l'endroit.
- **EX-27 par le pont** : la grelinette ne s'a pas à l'ouverture. `commander_objet` `grelinette`, une semaine, `prendre_colis`, `saisir_outil`. Son manche casse après 1000 coups.
- **EX-23 et EX-25** : `init` avec `week: 1`, `vigueur_infinie`, `saisir_outil` `beche`, puis `becher` parcelle par parcelle.

## Écarts au kickoff 04
- **La terre de `moutarde_ble` ne part pas à 0,5 de phosphore, elle y arrive.** Aucun banc n'agit en cours de partie, et tenir le phosphore seul aurait demandé de toucher au moteur. Partie à 0,5, la roche la recharge pendant l'an 1, et c'est le plantain d'après BLÉ qui rougit le plus : 66 / 68 / 70 contre 61 / 11 / 46 [pieds × semaines, graines 42, 7, 2026].
  Partie à 0,1 en haut et la moitié dessous, elle ouvre l'an 2 à 0,65 (blé) et 0,56 (moutarde) de l'équilibre [graine 42]. ⚠ Terre changée à la correction 1.
- **Les deux cultures sont semées en plein** (49 pieds). À 9 pieds par carré, le réseau d'après blé ne monte qu'à 0,18 / 0,18 / 0,20, et l'écart de sucres passe à 4 / 15 / 8 % : EX-29 ne tiendrait pas aux graines 42 et 2026. Le couvert aussi : à 9 pieds, 9 / 8 / 10 % d'azote en moins au milieu, au lieu de 47 / 47 / 48 [mêmes graines, une partie chacune].
- **La souche occupée l'est à 1** : point 2 d'« À DIRE À NICO ». Une souche deux fois plus petite se laisse prendre plus vite : 0,76 / 0,77 / 0,74 au lieu de 0,56 / 0,56 / 0,55 [les deux occupées à 0,6].
- **Parasite des pommiers à 0,3, pas à 0,6** : à 0,6, le pommier affaibli de la graine 7 meurt, et n'a plus de réserves à lire. Le banc ouvre en juin : ouvert en mars, l'arbre affaibli meurt aux trois graines [une partie chacune].
- Humus, structure et foyers du parasite se tirent du NOM de la tuile : les bancs les posent, sinon deux carrés « jumeaux » n'en sont pas. Avec deux blés, l'écart de sucres est alors de 0 % [graine 42].

## Mesures du 04 [par le pont, graines 42 / 7 / 2026, une partie chacune ; la graine change le ciel, donc trois mesures]
| Exigence | À l'endroit | Tuiles échangées | Seuil | |
|---|---|---|---|---|
| EX-24, parasite sur la souche occupée, part de l'autre | 0,38 / 0,38 / 0,37 | 0,38 / 0,41 / 0,37 | ≤ 0,5 | tenue |
| EX-28, réseau après moutarde, après blé | 0,07 / 0,07 / 0,08 contre 0,56 / 0,57 / 0,64 | pareil | ≤ la moitié | tenue |
| EX-29, sucres du plantain [neuf pieds, terre d'avant la correction 1] | −12 / −25 / −18 % | −12 / −27 / −20 % | −10 % | tenue à neuf pieds, pas à dix-huit |
| EX-29, plantains pourpres × semaines, sur 207 / 206 / 206 | 207 / 203 / 199 contre 71 / 70 / 73 | 207 / 205 / 201 contre 69 / 70 / 70 | plus | tenue |
| EX-30, azote du milieu sous la moutarde | −47 / −47 / −48 % (fond −31 / −27 / −35) | −46 / −47 / −48 % | −20 % | tenue |
| EX-45, affaibli, réserves sans puis avec parasite | 0,631 → 0,273 ; 0,634 → 0,112 ; 0,602 → 0,241 | 0,615 → 0,285 ; 0,625 → 0,123 ; 0,594 → 0,252 | −5 % | tenue |
| EX-45, sain | aucun écart | aucun écart | < 0,001 | tenue |

- **EX-29, les premières semaines** (1 à 3 de l'an 2, où le froid rougit tout) sont hors du compte. L'été seul (semaines 14 à 26) : 117 / 115 / 111 pourpres contre 57 / 70 / 66. Entre les deux, de mai à la mi-juillet (semaines 7 à 17), aucun plantain d'après blé n'est pourpre, et tous ou presque le sont après la moutarde, aux trois graines : c'est là qu'il faut regarder.
- **EX-20** : terre riche verte dès la semaine 4, terre pauvre pourpre sur 9 pieds sur 9 en semaine 20 [trois graines, à peu près une seule mesure].
- **EX-23** : aucun champignon de l'humus sur la moitié bêchée, 6 essais sur 6 ; au moins un sur l'autre moitié, 6 sur 6 en tuile O. Graine 42, moitié droite : O est la seule tuile à en montrer. ⚠ Même remarque : correction 1.
- **EX-25** : 0,0 juste après ; rang du bord revenu en 16 à 34 semaines, avant le troisième, sur 47 tuiles sur 48 (SE de la graine 7, moitié gauche, ne revient pas).
- **EX-27** : baisse 0 %, 1000 parcelles, aussi en graine 2026.
- **EX-31** : 3 / 3 / 4 tuiles sur 8 au plus la même semaine d'automne ; aucun réseau n'a le calendrier d'un autre.
- **Rejouées** : EX-5 +12,4 / +12,8 / +13,3 % d'azote (5 exigés) ; EX-6 écart 0,0000, aucune parcelle sous la maison ; EX-7 94 / 110 / 85 % (60 exigés) ; EX-8 70 / 48 / 71 % sous l'arbre contre 98 / 98 / 100 ; EX-10 herbes en semaine 15 / 16 / 18, arbres en 19 / 19 / 22, soit 4 / 3 / 4 semaines (2 exigées), consoude jamais / 21 / jamais ;
  EX-19 la courte gagne 11,1 / 11,8 / 10,8 % de plus en terre arrosée (5 exigés), la profonde tient mieux le sable sec aux trois ; EX-22 0,346 contre 0,320, +8 % [une seule mesure].
- **D'où viennent les sucres et le pourpre d'EX-29** [au printemps de l'an 2, on rend une chose égale des deux côtés] : azote, −5 / −5 / −4 % de sucres, pourpre inchangé ; phosphore, sucres inchangés, pourpres 107 / 93 / 103 ; réseau, sucres −12 / −24 / −18 %, pourpres 135 / 104 / 124 ; phosphore et réseau, pourpres 48 / 54 / 55, moins qu'après le blé.
- **Suites** : toutes jouées sauf `test_epaisseur_500ans`. Sept rouges, les mêmes qu'au 03 : `test_infobulle_vivant` (même ligne que sur la copie du départ), `test_peripherie`, et dans `bancs` `test_biotique`, `test_liane_relais`, `test_verger_mur`, `test_acces_gestes`, `test_nucleation`. Les 34 sections du pont sont vertes.
  Neuves : `tests/simserver/reseaux.py` (section 36, 11/11), `tests/bancs/test_moutarde_ble.py` (12 contrôles par graine seule), `tests/bancs/test_souches.py` (10). Sept fautes mises exprès dans une copie, toutes attrapées.
- **Contrôle adapté, aucun seuil déplacé** : `test_vision` attend 9 champs par champignon au lieu de 8.
- **Tailles** (code pur) : `bancs/reseaux.py` 84, `reseaux_pont.py` 10, `commands.py` 282, `serialize.py` 382 (pas touché), `actions.py` **333**, en vigilance, déjà avant (326).

## Valeurs après le 05
**Golden `4babb180…`, population `3540e405…` : inchangés.** Pont `0.6.56`, numéro inchangé : une clé ajoutée, `legende.champignon.reseaux` = {racines, bois, humus, parasite}, une phrase par réseau ; note complétée dans `version.py`. Rien d'autre ne change au pont. Build C# : zéro erreur, zéro avertissement.

## Ce que le 05 a posé
- **Fils blancs** (EX-26) : `visuals/FilsCoupes.cs` les dessine, `world/WorldView.FilsReseau.cs` les pose. Un nœud par coup de bêche, qui se libère seul après deux secondes : ils se tendent en 0,25 s, tiennent, puis se retirent un à un à partir de 1,3 s. Trente fils pour un réseau plein, neuf à 0,3, aucun sous 0,017.
  Ils sont posés juste après le snapshot qui porte la motte, donc sur la même image, au-dessus d'elle et du paillis, sous les plantes. Même grain et même éclairage que la terre. Le tracé dépend de la parcelle, pas du hasard.
- **Champignons** : le 9ᵉ champ est lu. Une fois l'espèce apprise, l'info-bulle dit de quoi vit son réseau, sous le rôle. Le rôle `p` s'affichait déjà. En affichage technique : le nom du réseau, et la pastille de SA carte.
- **F6** : quatre cartes, bleu (racines), orange (bois), vert olive (humus), prune (parasite), rangées après les minéraux. `mycelium` reste dans le cycle : même carte que `reseau_bois`, avec son ancienne couleur presque blanche.
- **Banc de capture** : `tools/capture_vm.sh -b full -w 0 -z 8 --reseaux` (ou `--reseaux-densite 0.9`, ou `-b moutarde_ble`), code dans `world/WorldView.BancReseaux.cs`. Il bêche par un vrai clic et rejoue l'« Usage » de `moutarde_ble`.

## Écarts au kickoff 05
- **La réponse du geste n'arrive pas dans `ActionDispatch.cs`** : ce fichier l'envoie, c'est `WorldView.cs` qui la reçoit. Elle ne dit pas quelle parcelle a été bêchée : la vue garde donc la cible du geste envoyé.
- **« Il vit avec les racines du chêne » n'est pas possible** : le pont donne le réseau, pas l'hôte, et le cèpe vit aussi avec d'autres arbres. La phrase dit « les racines d'un arbre ».
- **La jauge technique du parasite est retournée** : un parasite clairsemé s'affichait « grave », comme si c'était un mal. Il s'affiche « léger ».
- **Un jardin complet ne tient pas à l'écran au palier ×2** (on en voit à peu près deux tuiles), et sous ×2 les champignons ne sont pas dessinés. La preuve est donc le même cadrage deux semaines de suite.
- **Les coups de bêche du jardinier automate ne montrent pas de fils** : ils se jouent dans le tick, le pont n'en dit pas `reseau_coupe`. ⚠ Faux, relu au tri : l'automate ne bêche jamais, il n'a que la grelinette, qui ne coupe rien (`tools/jardinier_auto/regles.py`).

## Ce qu'on voit sur les captures du 05 [une partie chacune]
Dossier : `/tmp/claude-1000/s/101894282272/scratchpad/r05/` (temporaire, effacé au redémarrage).
| Fichier | Ce qu'on y voit |
|---|---|
| `planche_beche.png` (×8 ; gauche : réseau 0,30, graine 42, semaine 10 ; droite : 0,88, semaine 36) | Gauche : trois éventails de fils crème sur la terre brune ; puis plus rien, la motte reste ; puis la même parcelle rebêchée, aucun fil. Droite : un lacis serré sur presque toute la parcelle ; à 1,7 s il n'en reste que des bouts ; puis plus rien |
| `planche_beche_paliers.png` (×2, ×4, ×16) | Les fils se voient aux trois |
| `x2_35o.png`, `x2_36s.png` (×2, graine 7, automne, semaines 35 puis 36, même cadrage) | 35 : douze amanites rouges en ligne au bord de SO, rien en S. 36 : elles ont disparu, quelques coprins en S, tout petits points pâles à ce palier |
| `planche_bulles.png` (×4, graine 7, semaines 25 à 27 de jeu) | Amanite, collybie, coprin, armillaire, chacun avec sa phrase ; l'armillaire en technique ; l'armillaire pas encore apprise, sans phrase. Seuls l'amanite et le coprin se voient eux-mêmes |
| `planche_f6.png` (×2, graine 7, semaine 36) | Quatre teintes qu'on ne confond pas. Racines : damier net, du bleu pâle au bleu sombre. Bois, humus, parasite : presque unis la première année (au plus 0,38, 0,26 et 0,16 sur une échelle de 0 à 1) |
| `planche_moutarde_ble.png`, `planche_moutarde_x4.png` (graine 42) | Semaine 59 : neuf rosettes pourpres d'un côté, neuf vertes de l'autre. 64 : le pourpre ne tient plus que sur des feuilles du bas. 69 : presque tout vert des deux côtés |

## Mesures et suites du 05
- `moutarde_ble`, semaines 59, 64 et 69 : 9 pourpres sur 9 après la moutarde, 0 sur 9 après le blé, aux trois [graine 42, une partie].
- Les 34 sections du pont, jouées une par une : toutes vertes, 496 contrôles, dont un neuf (section 36 : une phrase différente par réseau). `test_sorties`, `test_encyclopedie`, `test_signes_legende` verts. `test_infobulle_vivant` : la même ligne rouge qu'avant (« clés attendues »). Les autres suites n'ont pas été rejouées : aucun fichier du moteur ne change, sauf des textes.
- **Tailles** (code pur) : `FilsCoupes.cs` 125, `WorldView.FilsReseau.cs` 24, `WorldView.BancReseaux.cs` 138, `FieldOverlay.cs` 184. En vigilance, déjà avant : `WorldView.cs` 334 (333).

## À regarder par Nico (05)
Au menu, la graine se change dans les Paramètres, avant « Lancer ». La molette change le palier, M change l'allure (saison, continu, turbo), Espace lance et arrête.
1. **Les fils (EX-26, UC-5)** : monde `full`, graine 42. Prendre la bêche posée au jardin (clic dessus), choisir « ameublir », palier ×8, cliquer une parcelle nue. Regarder la motte deux secondes. Recliquer la même : aucun fil. Refaire en automne au pied des arbres : bien plus de fils.
2. **Les champignons par côté (UC-5)** : monde `full`, graine 7, avancer jusqu'à « automne, an 1, semaine 9/13 », palier ×2 : l'ouest du jardin (NO, O, SO). Semaine 10 : S, SE et E. Semaine 11 : N, NE et E. Semaine 12 : plus rien.
3. **Les info-bulles** : même jardin, touche P (tout apprendre, essai), palier ×4, souris sur un champignon. Maj+F3 pour l'affichage technique.
4. **Les quatre cartes** : F6, puis Maj+F6 jusqu'à `reseau_racines`, et trois fois de plus.
5. **Moutarde ou blé (UC-6)** : banc `moutarde_ble`, avancer jusqu'à « printemps, an 2, semaine 1/13 », planter neuf plantains de chaque côté, avancer jusqu'à la semaine 8/13. Comparer jusqu'à la semaine 13/13.

## Découvertes du 05, à placer
- **UC-6 dans `00_epic.md`** dit de regarder les semaines 59 à 69 : à ramener à 59 à 64 (point 2 d'« À DIRE À NICO »). Le compte des pourpres du 04 (EX-29) compte le signe envoyé par le moteur, pas ce que l'œil voit : après la floraison, l'écran n'en montre presque plus. Même famille que DEC-45.
- **Les amanites en rang** : trois par parcelle, quatre parcelles d'un même bord. Affaire de `sorties.py`, pas de la vue.
- **Deux cartes F6 pour le même réseau** (`mycelium` et `reseau_bois`) : retirer l'ancienne du cycle est un choix à faire, rien n'a été retiré.

## Découvertes du 04, à placer
- **UC-6 raconte une cause qui n'est pas la bonne pour les sucres** : point 1 d'« À DIRE À NICO ». Pour l'encyclopédie et le carnet (sprint « lire sous terre »).
- **Pour la vérification** : EX-24 et EX-29 tiennent dans les mondes décrits plus haut, pas dans tous (« Écarts au kickoff 04 »).
- **Pour le 05** : `moutarde_ble`, de mai à la mi-juillet de l'an 2 (semaines 59 à 69 depuis l'ouverture), montre les deux couleurs côte à côte ; `souches` se lit surtout avec les calques de F6.

## Découvertes du 03, à placer
- **EX-23 et EX-25, pour le 04 et la vérification** : bêcher en mars, c'est ouvrir `full` avec `week: 1`. Par défaut le jeu ouvre semaine 10, fin mai, et S ne revient plus. Pour EX-23, la tuile O est la plus sûre : 6 essais sur 6 en bêchant semaine 1.
- **`creuser` ne coupe aucun réseau.** Non touché, hors du kickoff.
- **Un jardin qu'on vient d'ouvrir n'a aucun champignon avant la première semaine jouée** : la sortie se décide dans le tick.

## Découvertes du 02, à placer
- **Le phosphore du haut baisse d'année en année**, avant comme après, et plus vite maintenant (point 1 d'À DIRE À NICO). ⚠ Moins vite depuis la correction 1 : 0,83 au lieu de 0,73 au troisième été [graine 42]. Il ralentit sans s'arrêter à cinq ans : 0,82, 0,72, 0,71, 0,67 en fin d'an 2 à 5 [graine 42]. Pour `sprint_releve_vivaces`.
- **EX-29 au 04** : terre à 0,5 de l'équilibre en phosphore. À 0,35, les deux carrés restent pourpres jusqu'au bout ; à 1, aucun [graine 42].
- **EX-25 au 03 et au 04** (mesuré au 03, vraie bêche) : choisir la tuile bêchée ou le dire. N revient en 12 à 14 semaines, au ras du plancher de 12 ; S et SE jamais en 40.
- **EX-23 au 03** : au premier automne, 19 / 13 / 9 parcelles d'humus à plus de 0,2 contre 13 / 5 / 3 avant le réglage de l'eau [semaine 39].

## Découvertes du 01, à placer
- **EX-25, pour le 03** : le seuil (rang du bord à la moitié entre 12 et 36 semaines) n'est tenu que sur une partie des tuiles, et la tuile N de la graine 2026 revient en 11. Le résultat dépend donc de la tuile bêchée. À régler au 02, qui re-fige le golden (consigne ajoutée).
- **EX-23, pour le 03** : le premier automne est le creux du réseau de l'humus. Il tombe de 0,2 à 0,09 en moyenne, faute de matière à demi digérée. Le seuil de sortie devra faire avec 2 à 11 parcelles au-dessus de 0,2 [semaine 39, trois graines].
- **Le réseau des racines est presque partout** : 87 à 96 % des parcelles à plus de 0,2 après cinq ans. Il manque là où rien ne pousse. Au 02, ce qui le distinguera d'un coin à l'autre sera surtout la bêche et la moutarde.
- **Le parasite s'étend plus qu'à l'essai près d'une forêt** : 147 et 61 parcelles à plus de 0,05 après cinq ans [graines 7 et 2026], contre 50 à 98 au dossier. Personne ne le lit encore ; à surveiller au 02, quand il mordra.
- **Avec une ceinture, la faune dépend de l'ordre des tuiles** dès la semaine 15 [petit monde de trois tuiles, une graine]. C'était déjà le cas avant ce sprint. Le test d'ordre des réseaux le contourne ; versé en dette, D199.

## Point de départ (HEAD `dd5de51c`)
Golden `895fbf92…` (rejoué le 2026-12-25, vert), population `143a9e17…`, vigueur 137/137 (`e63b9d7f…`), pont `0.6.55`.

## Relu contre le code le 2026-12-25
**L'ordre d'une semaine** (`sim/engine/boucle.py`) : milieu de toutes les tuiles (dont `eco.tick_mycelium()`) → terre hors tuile → `_prelever` (eau, minéraux, nourriture ressentie, pression du parasite, glisse des racines) → `_exsuder` → racines figées →
`_passe_vivant` (bilan, la plante paie `part_racinaire`) → apports écrits. Les sucres payés une semaine sont donc versés la semaine d'après.
**Qui lit `eco.mycelium`** : décomposition du bois (`matiere_organique.py` 194-199), tas et piles (335-361), liant, vers (`fields/population/resources.py` 152, `registry.py` 137), prise de P (liste au 02), parasite (`sim/engine/racines.py` 112),
champignons visibles (`fields/population/perception.py` 251).
**Sucres** : `sim/bilan.part_racinaire` (165), versés par `sim/engine/apports.py` (`_exsuder`, `_apply_exudates`), plus par `croissance.py`.
**Bêche** : `sim/actions/gestes.py` 686-710. **Champignons au pont** : `tools/simserver/champignon_route.carpophores_compacts`, huit champs, plus dans `serialize.py`.

## Le jardin d'avant, pour comparer
Monde `full`, deux ans, graines 42 / 7 / 2026, une partie chacune, aucun geste joué, relevé à HEAD `dd5de51c` par `SimServer`.
| | 42 | 7 | 2026 |
|---|---|---|---|
| Champignons de l'an 1, semaines 27 à 39 (humus / bois / racines / parasite, classés selon le point 8) [champignons × semaines] | 0 / 1 / 1 / 1 | 1 / 3 / 0 / 1 | 0 / 15 / 0 / 9 |
| Les mêmes, l'an 2 | 7 / 6 / 3 / 2 | 23 / 15 / 0 / 26 | 25 / 60 / 9 / 33 |
| Tuiles qui sortent la même semaine, au plus, sur 8 | 5 | 8 | 8 |
| `mycelium` en semaine 106 : médiane, puis parcelles à 0,2 ou plus sur 1188 | 0,03 ; 19 | 0,04 ; 54 | 0,02 ; 38 |
| `microbiome` moyen, semaine 52 de l'an 2 | 0,330 | 0,338 | 0,317 |
| Le même si la terre reçoit moitié moins de sucres [simulé] | 0,288 | 0,292 | 0,274 |
| Plantes sous 0,6 de phosphore, réseau non compté, an 2 : semaines 12 / 26 / 39 | 45 / 56 / 98 % | 35 / 54 / 99 % | 51 / 68 / 100 % |

## Hérité de la nourriture (DEC-44, DEC-45) : fait au tronçon 02, avant de figer
Le détail est dans `02_echange_et_parasite.md`. Le 02 est le dernier tronçon qui re-fige le golden : après lui, l'allée ne peut plus bouger sans un re-figeage non prévu.

## Ce que le joueur perdrait (à garder sous les yeux)
1. **La vie du sol** : réglé au 02. `EXSUD_REGIME_REF` recalé, écart de 1 % au plus à deux ans, de −4 à +11 % à cinq ans [graines 42, 7, 2026, une partie chacune].
2. **Le bois mort, le BRF et le compost n'aident plus les racines voisines à prendre leur phosphore.** C'était voulu par `conception_mycelium_interconnexions.md` ; DEC-19 donne ce rôle au réseau des racines. Le bois garde ses autres effets.
3. **Sans forêt au bord du monde, le parasite se fait rare** : le pourridié et l'armillaire (D111) aussi. La graine 42 n'a pas de forêt ; 7 et 2026 en ont. Mesuré au 01 : il ne s'éteint pas, mais ne tient que 2 parcelles sur 1188 après cinq ans [graine 42, une partie, plus de 0,2]. Au 02 : 4 parcelles, aucun arbre attaqué après l'an 2 [même graine]. Au 03 : aucun armillaire en deux ans [même graine].
4. **Moins de trèfle et de bambou, et plus de feuilles pourpres visibles l'été** (02) : points 1 et 2 d'« À DIRE À NICO ». En partie rendu à la correction 1 : point 8.
5. **L'armillaire, et la nourriture qu'il donnait** (03) : point 2 d'« À DIRE À NICO ». Un champignon d'un réseau clairsemé est plus petit et nourrit moins ; il y en a davantage, et la récolte totale tient.
6. **Un même coin ne montre plus ses champignons à chaque pluie** (03) : humus et arbres se reposent près de deux ans.
7. **Une parcelle bêchée non plus** (correction 1) : même repos, compté depuis le coup de bêche.
8. **Un jardin plus envahi par le bambou** (correction 1, seconde moitié) : 130 / 220 / 195 pieds au troisième été contre 93 / 138 / 130 [sans jardiner, 42, 7, 2026, une partie chacune]. Le phosphore épargné ne profite pas aux autres plantes. Le rouge du premier automne arrive deux à trois semaines plus tard, celui d'après la moutarde s'efface en juillet.

## §REPRISE
Correction 1 finie côté code le 2026-12-25, les deux moitiés. EX-23 et EX-29 tenues, golden `b15789df…` et population `cd64e005…` re-figés (DEC-53). **Conforme à la deuxième vérification et trié le 2026-12-25 : ce sprint est fini**, reste la recette de l'epic. EX-26 est à jouer par Nico.
