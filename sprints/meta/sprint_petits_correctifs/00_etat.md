# Sprint PETITS CORRECTIFS (D210 a, D201 k, D209 b, trou de bêche, jeune arbre)
**CONÇU ET FIGÉ le 2026-12-31, accord de Nico (« ok pour la suite »). Les neuf tronçons sont codés le 2026-12-31. Reste l'essai de Nico (« Points F5 pour Nico »).**

| Tronçon | Golden | État |
|---|---|---|
| `01_moustiques_et_tourbe.md` | re-figé comme annoncé : `3dd4c060…` → `5c8dec87…` | **codé**, F5 à la fin du sprint |
| `02_maitrise_fruitiers.md` | inchangé, vérifié | **codé**, F5 à la fin du sprint |
| `03_jeune_arbre.md` | inchangé, vérifié | **codé**, F5 à la fin du sprint |
| `04_trou_moteur.md` | inchangé, vérifié | **codé**, un critère de vitesse à moitié tenu, F5 à la fin du sprint |
| `04b_mare_et_cure.md` | inchangé, vérifié | **codé**, F5 à la fin du sprint |
| `04c_deplacer_la_terre.md` | inchangé, vérifié | **codé**, F5 à la fin du sprint |
| `04d_terre_dans_la_brouette.md` | inchangé, vérifié | **codé**, F5 à la fin du sprint |
| `05_vue_clic.md` | inchangé, vérifié | **codé**, F5 à la fin du sprint |
| `06_vue_trou_et_arbre.md` | inchangé, vérifié | **codé**, F5 à la fin du sprint |

## §REPRISE
**CLOS côté code le 2026-12-31.** Reste le F5 de Nico (« Points F5 pour Nico ») et ses choix (« À trancher par Nico »). Reliquats : D218. Golden `5c8dec87…`, pont 0.6.70.

## Tronçon 01, fait (2026-12-31)
- **Moustique** : ressource et habitat lus sur la seule lame d'eau (`resources.py`, `registry.py`) ; golden intact à cette étape. **Tourbe** : `MARAIS_MONTEE` 0,015 et `MARAIS_DESCENTE` 0,03 remplacent `MARAIS_LERP`.
- **Vrai code, 104 semaines** [graines 42, 7, 2026, une partie chacune], avant → après : moustiques plus de 3 semaines après l'eau hors NE 1585, 943, 2257 → 0, 0, 0 ; semaines avec moustiques à la mare 52, 54, 52, inchangé ; libellules à la mare 794, 724, 994 → 468, 404, 485 ; tourbe hors NE en l'an 2 1585, 479, 2208 → 9, 0, 102 parcelles × semaines ; mémoire la plus basse d'une parcelle de la mare 0,36, 0,41, 0,75 → 0,44, 0,55, 0,76 ; rossolis 3, 2, 3, inchangé.
- **Cause du golden, confirmée** : décomposition et pH coupés tous les deux de la mémoire de marais, l'ancienne et la nouvelle vitesse donnent le même hash ; un seul coupé, le hash diffère encore. Ce sont donc les deux seuls canaux, et les deux comptent.
- **Trous de bêche** (`mesures/trou.py`) [graines 42 et 7, 1 an] : mêmes semaines en eau avant et après, partout ; une lame maximale change de 0,01.
- **Écart au carnet** : « la vitesse de la tourbe n'entre pas dans le calcul de l'eau » est vrai sauf sur la tuile de la mare. `fields/sous_sol/eau.py` y donne la nappe aux parcelles en marais (`mare and marais`) : un trou creusé là la recevra après ~60 semaines d'eau continue, contre ~18 avant [calcul]. À savoir pour le tronçon 04.
- **Rive endiguée** : le bord devient marais au tick 83 au lieu de 40 (`tests/peripherie/flux.py`, qui attendait 80 ticks ; porté à 100, oublié par le kickoff).
- **Échecs d'avant le tronçon, laissés tels quels** : `bancs.test_acces_gestes`, `bancs.test_liane_relais`, `bancs.test_nucleation`, `bancs.test_verger_mur`, `test_infobulle_vivant`, `test_peripherie` (un contrôle : guildes muettes).
- **Tranché par Nico (2026-12-31)** : « le marais est un lieu du moustique mais pas le seul ». La fiche (`fields/faune_encyclo.py`) cite déjà l'eau ET le marais : rien à changer.

## Tronçon 02, fait (2026-12-31)
- **Origine** : `PlantInstance.origine`, posée à la levée, lue par la seule maîtrise. Le 03 pose `"magasin"`, déjà écarté des deux chemins.
- **Cultiver** : `sim/maitrise_detection.py`, une preuve par plante au fruit mûr. **Laisser faire** : module neuf `sim/arbre_venu_seul.py` (ligne de log écrite par le pont avant le carnet, patron `premieres_fois.py`). Le premier arbre découvre « succession », les suivants la créditent.
- **En jeu** (`mesures/chemins.py`) [graines 42, 7, 2026, une partie chacune, 8 fraisiers semés la première semaine puis aucun geste, palier 2 donné au départ] : fraisier au palier 3 en semaine 35, 65, 85. Premier arbre venu seul en semaine 311, 395, 309, soit la 6e ou la 8e année ; preuves ensuite, en 8 ans : 2, 0, 1.
- **Écarts au kickoff** : (1) la recrue directe des arbres sans fruits semeurs naît dans `sim/engine/mortalite.py`, oublié : sans lui, bouleau, saule, sapin, charme, aulne et frêne n'auraient jamais compté. (2) La fiche « succession » était écrite dans `encyclopedie_corpus/concepts.py`, que rien ne lit : elle est maintenant servie par `concept_corpus.py`. (3) Un arbre greffé par le joueur perd son origine.
- **Choix à confirmer** : un fruit mûri avant le palier 2 ne consomme pas la preuve de la plante, qui pourra compter plus tard.
- **Sauvegarde** : aucune n'existe à ce jour, ni pour les plantes ni pour `_detection`. La mémoire « une fois par plante » garde les plantes elles-mêmes (`comptees`) : une future sauvegarde devra écrire `origine` et ces renvois.
- **Effet de bord** : « succession » peut désormais monter de palier ; à 3, les notes de levée du carnet, jusqu'ici toujours descriptives, deviennent interprétatives, et une page secrète s'ouvre.
- **Remarque** : la fiche « succession » ne parle que d'herbes, alors qu'un arbre la découvre. Texte non touché.
- **Taille** : `sim/succession.py` passe de 300 à 302 lignes de code, en zone de vigilance.
- **Tests** : `tests/test_deux_chemins.py` neuf, 28 sur 28. Mêmes six échecs que ceux d'avant le tronçon, aucun nouveau (toutes les suites `tests/` et `tests/bancs/`, sauf `test_epaisseur_500ans`).

## Tronçon 03, fait (2026-12-31)
- **Fait** : `sim/jeune_arbre.py` neuf, branché dans `sim/catalogue.py` ; 13 articles à 40 Vigueur, mondes de jeu seulement, autant qu'on veut. Colis S+1 ; pris à la boîte, chaque arbre arrive dans son pot, posé à la place libre la plus proche (80 cm de la boîte, du chemin, du puits, des troncs et des autres pots, jamais dans l'eau ni dans la maison). Gènes et port propres à chaque arbre. `repiquer` s'ouvre à la réception. Pont 0.6.66.
- **De quoi ils meurent** : du chignon. À l'étroit, un arbre perd 70 % de ses radicelles au repiquage, boit au tiers de sa soif et paie leur repousse ; ses réserves de deux ans n'y suffisent pas toujours. Ni gel, ni sécheresse, ni maladie. Le même sapin sans racines coupées vit très bien [graine 42, 30 semaines].
- **Réglage** : pot de 200 L au lieu de 20. Le moteur juge « à l'étroit » en comparant la hauteur de l'arbre (0,6 à 1,7 m) aux litres, d'où ce grand volume. À 20 L le critère passait déjà, mais le sapin mourait à tout coup.

| Vivants un an après, sur 13 [une partie par graine] | 42 | 7 | 2026 |
|---|---|---|---|
| **200 L, commandé semaine 11 (réglage livré)** | 13 | 13 | 13, dont un sapin à bout |
| 200 L, semaine 14 | 13 | 13 | 11 |
| 20 L, semaine 11 | 11 | 12 | 12 |
| 200 L, semaine 11, sans arrosage [pots à 60 cm] | 13 | 13 | 13 |
| 200 L, semaines 1 puis 6 de l'an 2 [pots à 60 cm] | 13, 13 | 13, 13 | 11, 11 |
| 200 L, semaine 30 [pots à 60 cm] | 13 | 12 | 10 |
| 200 L, semaine 41 [pots à 60 cm] | 13 | 10 | 8 |

  Arbres à 2 m les uns des autres et de tout ligneux, places les plus claires d'abord, une dose d'eau par semaine l'été (`mesures/an_arbre.py`). L'espacement des pots change les gènes tirés, donc un peu les chiffres. **Sapins seuls, en pleine lumière**, vivants sur 12 [3 graines, 4 chacune, pots à 60 cm] : 20 L 0, 40 L 0, 80 L 1, 100 L 2, 120 L 6, 150 L 11, 200 L 12.
- **Saison conseillée** : printemps. Planté en été ou en automne, l'arbre refait feuilles et racines aux premières semaines froides, à l'ombre des voisins qui feuillent, et y laisse ses réserves. Le conseil part avec l'article, clé `conseil`.
- **En pot** : un arbre n'y meurt pas et n'y vieillit pas (`Container.tick` n'a ni bilan, ni gel, ni âge), comme les godets. Lumière et pluie de fond lui arrivent où qu'il soit, tuile ou allée ; il boit cette pluie à mesure, son humidité reste à 0. Repiqué après 51 semaines d'attente : 13, 13, 9 vivants sur 13 [graines 42, 7, 2026, une partie chacune, pots à 60 cm].
- **Contre-intuitif, à savoir** : à l'automne, saison de plantation des vrais jardiniers, le jeu punit. Les racines ne repoussent pas en dormance (`sim/repiquage.py`). Non touché, à verser à l'epic Arbres.
- **Effet de bord** : le pot de 200 L reste au joueur, vide, après le repiquage.
- **Pour le 06** : (1) article `{objet: "pommier", type: "jeune_arbre", cout_vigueur, rachat, conseil}` ; les 13 boutons apparaissent déjà dans `MagazinePanel`, en noms de clé (`chene`, `hetre`, `frene` sans accent) : compléter `NomObjet`, afficher `conseil`. (2) Pot : entrée de `containers`, `id` `jeune_<espèce>_…`, 200 L ; la vue prend le plus grand pot cuit (75 L). Arbres de 64 à 167 cm [graine 42]. (3) Le banc `ToutPosseder` (`WorldView.BancPieceReel.cs`) commande tout sauf la tonne : il recevrait treize pots, l'écarter par `type`. (4) Les messages du moteur disent la clé (« chene commandé »), comme pour les outils.
- **Tests** : `tests/test_jeune_arbre.py` neuf, 23 sur 23. Suites `tests/` et `tests/bancs/`, 223 lancées, sauf `test_epaisseur_500ans` : les six échecs d’avant, aucun nouveau. Pont 526 sur 526.

## Tronçon 04, fait (2026-12-31)
- **Fait** : `sim/coup_de_beche.py` neuf (refus, place du tas, plantes, graines) ; `sim/trous.py` tient le registre `[r, c, profondeur_cm, r_tas, c_tas]`, l'effondrement et sa voix ; `creuser` reçoit la tuile. Pont 0.6.67. Golden inchangé, `5c8dec87…`. Aucun C# touché : `TrouSousLaBeche` ne lit que les deux premiers champs de `trous`, relu au code.
- **Règle retenue** : une semaine mouillée (lame d'eau, ou pluie prolongée, orage, tempête, grêle) comble `GLISSE_CM` = 0,5 cm, partagé entre les voisines plus hautes au prorata du dénivelé ; une berge couverte retient 90 % de sa part (`TENUE_COUVERT`). Premier essai écarté : une part fixe du dénivelé, où le relief naturel décidait seul de la vitesse.
- **Critère « un trou seul dans l'argile se referme en un à deux ans » : à moitié tenu.** `mesures/effondrement.py seuls` [graines 42, 7, 2026, une partie chacune, 3 ans, sans soin], trous d'argile de 15 cm (14,9 au moins) : 9 sur 16 refermés, tous entre les semaines 56 et 96 ; 7 sur 16 encore ouverts à 3 ans, de 1,9 à 15 cm. Ceux-là sont sur des bosses : leurs voisines passent sous le fond du trou et « aucune voisine plus haute : rien ne tombe ». Changer la vitesse n'y fait rien (mêmes trous bloqués à 0,4 et 0,6) [graines 42 et 7]. Les trous moins profonds (sol à moins de 15 cm du plancher) se referment plus vite : 9 sur 10 en moins d'un an.
- **Sable** : plus lent, comme demandé. 5 trous de 15 cm sur 17 refermés en 3 ans, semaines 90 à 147 [mêmes parties].
- **Critère de la mare 3×3 : tenu par rapport à l'effondrement, pas par rapport à la météo.** Carré creusé jusqu'au fond sur chaque tuile d'argile, semaines d'hiver en eau au centre la 3e année, sur 13 [mêmes parties, couverture des berges FORCÉE à 1 ou 0] :

| Tuile | 42 NO, E, SE | 7 NO, E, SE | 2026 NO, E, SE |
|---|---|---|---|
| berges couvertes | 3, 13, 13 | 0, 0, 2 | 10, 3, 2 |
| témoin sans effondrement | 5, 4, 8 | 0, 0, 3 | 9, 5, 2 |
| berges nues | 1, 13, 13 | 0, 0, 0 | 1, 4, 5 |

  Le centre reste en eau une partie de l'hiver dans 7 mares sur 9 ; les deux à sec le sont aussi sans effondrement. Il perd 2 à 4 cm en 3 ans entre des berges couvertes, 13 à 21 entre des berges nues [profondeur de départ : 4 à 36 cm sous le sol d'origine ; les centres les moins profonds se sont refermés avant, un sur 9 couvert, trois sur 9 nus]. En jeu, sans rien planter, les berges d'un trou ne sont couvertes qu'à 0 à 25 % : il faudra vraiment les planter.
- **Tranché par Nico, codé au 04 b** ; à l'époque du 04 : (1) creuser au bord de la mare d'ouverture verse la terre DEDANS, car la voisine « la plus basse » est la mare : 12 parcelles de berge sur 16 [graines 42, 7, 2026]. (2) Le centre d'une mare 3×3 ne se cure pas : ses quatre voisines sont des trous, donc « aucune place à côté ». Il faut le creuser en premier.
- **Ajouts non prévus** : deux refus sans Vigueur, « la bêche ne descend pas plus bas » (moins d'1 cm à retirer, 29 à 32 parcelles par monde [mêmes graines]) et voisines au plafond du relief (60 cm), sinon de la terre se perdait. Une berge qui est elle-même un trou se creuse de ce qu'elle donne.
- **Mare et nappe** (écart du 01) : le code n'y ajoute rien. Un trou devenu marais sur la tuile de la mare recevra la nappe, comme toute parcelle ; cas non mesuré.
- **Non touché** : bac, ruche, tuteur posés sur la parcelle creusée ou sur celle du tas restent en place ; la banque de graines du sol (`seed_bank`) ne voyage pas, seules les graines en attente suivent.
- **Pour le 06** : (1) `trous` du snapshot = `{tuile: [[r, c, profondeur_cm, r_tas, c_tas], …]}`, profondeur au dixième ; trou refermé absent, clé absente s'il n'y en a plus. (2) `altitude` baisse au trou et monte au tas, donc le relief dessiné bouge déjà ; ne pas creuser deux fois. Une parcelle peut atteindre 60 cm, l'échelle de la carte de debug s'arrête à 40. (3) `r_tas, c_tas` = la DERNIÈRE pelletée ; cette parcelle peut être devenue un trou depuis, et le tas s'use sans que ces champs changent. (4) La trace `creuser` (`traces_sol`, rebord de terre autour) existe toujours, six semaines : à accorder avec le tas. (5) Les refus arrivent dans `message`. (6) `--trou` de `capture_vm.sh` peut désormais tomber sur un refus.
- **Tests** : `tests/test_trou_beche.py` neuf, 44 sur 44. Pont 527 sur 527. 224 suites `tests/` et `tests/bancs/` lancées, sauf `test_epaisseur_500ans` : les six échecs d’avant, sorties identiques à celles du commit précédent, aucun nouveau.

## Tronçon 04 b, fait (2026-12-31)
- **Fait** : la terre ne va plus dans l'eau, et va plus loin s'il le faut (`_place_du_tas`, `sim/coup_de_beche.py`). `sim/mare_agrandie.py` neuf : la mare gagne les trous creusés contre elle. Sixième champ `mare` au registre `trous`, pont 0.6.68. Message de `creuser`, fiche du geste et conception mis à jour. Aucun C# touché.
- **« Dans l'eau »** = une flaque, un marais, ou le fond de la mare d'ouverture, reconnu à sa source : à sec l'été, il reste la mare. Les berges reçoivent la terre et se creusent.
- **La pente suffit contre la mare** : la berge creusée tombe à 0 cm, sous le fond (2 cm), et l'eau y vient dès la première semaine. Aucune règle ajoutée pour cela.
- **Règle ajoutée pour la suite** : d'un trou plein à un trou aussi profond, rien ne coulait (deuxième trou d'une file : 13, 5, 51 semaines en eau la 1re année, 0, 1, 43 la 2e [graines 2026, 7, 42]). `partager` met l'eau de niveau entre la mare et ses trous, sans en créer. Après : 51, 51, 51 puis 52, 52, 42.
- **Mesure** (`mesures/mare.py`) [graines 42, 7, 2026, une partie par case, 2 ans, trous creusés à l'ouverture] :

| Semaines en eau, 1re et 2e année sur 52 | 42 | 7 | 2026 |
|---|---|---|---|
| Berge ouest (8,3) intacte | 19, 14 | 10, 9 | 23, 10 |
| La même, creusée | 44, 34 | 41, 52 | 52, 52 |
| Un trou par côté, le moins mouillé des quatre | 44, 34 | 41, 52 | 52, 52 |

| Ancienne mare, parcelles × semaines en eau sur 936 | 42 | 7 | 2026 |
|---|---|---|---|
| Sans trou | 826 | 863 | 917 |
| Un trou | 825 | 863 | 915 |
| Un trou par côté | 825 | 842 | 913 |
| Les 16 berges creusées au fond | 765 | 828 | 911 |

  Lame totale de l'ancienne mare, 1re et 2e année, sans trou → un trou par côté → 16 berges : 16,1 et 14,1 → 13,8 et 12,6 → 8,6 et 8,3 (42) ; 13,0 et 15,7 → 11,0 et 13,1 → 7,7 et 8,3 (7) ; 17,4 et 15,1 → 14,6 et 13,4 → 9,7 et 9,5 (2026). Elle garde donc ses semaines d'eau mais baisse, d'environ moitié avec 16 trous. Entièrement à sec : jamais, sauf une semaine avec 16 trous [graine 42]. Une fois gagné, un trou ne perd plus de profondeur.
- **Limite : la mare ne grandit pas sans fin.** Le troisième trou d'une file vers l'est ne se remplit pas : 2, 8, 3 semaines en eau la 1re année, 0 la 2e [graines 42, 2026, 7], bien qu'il soit creusé au fond [vérifié graine 7]. Le sable boit le peu qui arrive ; il s'effondre donc comme un autre. Nappe inchangée : c'est la même eau pour une mare plus large.
- **À savoir** : creuser une berge pose souvent la terre sur la berge voisine, la plus basse. Celle-ci demande alors deux ou trois coups pour descendre sous l'eau. Un trou resté plus haut que l'eau de la mare n'est pas gagné et s'effondre : en donnant un seul coup à chacune des 16 berges, 6, 7 et 6 sont gagnées [graines 42, 7, 2026, avant l'ajout de `partager`].
- **Seule la mare d'ouverture gagne des trous.** Une mare que le joueur creuse ailleurs s'effondre toujours, comme au 04.
- **Pour le 04c** : (1) de la terre reversée dans un trou gagné doit lui retirer `mare` s'il remonte au-dessus de l'eau ; aujourd'hui `mare` ne s'efface jamais. (2) Le tas peut être à plus d'une parcelle du trou.
- **Pour le 06** : (1) `trous` = `[r, c, profondeur_cm, r_tas, c_tas, mare]`. `mare` vrai : dessiner de la mare (son eau, sa rive), pas un trou de bêche aux parois sèches, même les semaines où l'eau manque ; il ne se comblera plus. (2) L'eau du trou gagné est dans `eau_surface`, comme celle de la mare ; sa tourbe (`marais`) ne vient qu'après des mois. (3) `r_tas, c_tas` peut être à plusieurs parcelles : ne pas supposer un tas contre le trou.
- **Tests** : `tests/test_mare_agrandie.py` neuf, 23 sur 23 ; `test_trou_beche.py` 45 sur 45 ; pont 527 sur 527. 226 modules de `tests/` et `tests/bancs/` lancés, sauf `test_epaisseur_500ans` : les six échecs d’avant, aucun nouveau, plus `diag_morts_field`, un outil de diagnostic qui plante sur une signature de météo que ce tronçon n'a pas touchée.

## Tronçon 04 c, fait (2026-12-31)
- **Fait** : `sim/tas_de_terre.py` neuf (registre `[r, c, cm]` par tuile), geste `porter_terre` (`sim/actions/terre.py`, règles dans `sim/coup_de_beche.py`), route `tools/simserver/terre_route.py` (avec `creuser`, sorti d'`actions.py`), pont 0.6.69. Vue : `world/WorldView.Pelletee.cs`. Golden inchangé. Le nom `deplacer_terre` était pris par la fonction interne de `creuser`, d'où `porter_terre`.
- **À l'écran** : `creuser` armé, clic sur un tas = pelletée en main (motte au curseur), second clic = versée. Au survol d'un tas, le losange devient ocre et le bandeau le dit. Échap, clic droit ou autre geste : rien ne bouge, rien n'est payé. Pas de bouton neuf dans la palette.
- **Ce qui change pour le joueur** : cliquer sur un tas ne le creuse plus. Au bord d'un trou, une parcelle qui a reçu de la terre se débarrasse d'abord de son tas, puis se creuse. Avant, ce premier coup ne faisait que retirer le tas, mais la parcelle était notée « trou ».
- **Écart, la mare ne se comblait pas** : la nappe poussait son eau au sommet du tas. Deux pelletées au centre (fond à 32 cm) : encore 47 semaines en eau sur 52 [graine 42, une partie]. `recaler_source` (`sim/mare_agrandie.py`) : à hauteur de berge, 12 cm, le fond ne reçoit plus que le suintement d'une berge ; recreusé, il retrouve la nappe. Ajout non prévu au kickoff, à dire à Nico. Mesure (`mesures/combler.py`) [une partie par case, 1 an, terre venue de nulle part] :

| Semaines en eau sur 52, puis lame moyenne | 42 | 7 | 2026 |
|---|---|---|---|
| Centre de la mare, intact | 52 ; 2,84 | 52 ; 1,18 | 52 ; 2,61 |
| Le même, deux pelletées | 22 ; 0,17 | 21 ; 0,13 | 27 ; 0,22 |
| Les neuf parcelles comblées, parcelles × semaines sur 468 (intactes) | 180 (440) | 136 (404) | 224 (457) |

  Une parcelle comblée garde donc une fine lame l'hiver, comme une berge (19, 10 et 23 semaines la 1re année, tronçon 04 b). Elle reste « marais » toute la première année : la tourbe s'en va lentement.
- **Limites** : (1) reboucher un trou gagné qui en reliait un autre à la mare laisse cet autre noté `mare`. (2) Un reste de moins d'1 cm n'est plus un tas, mais sa hauteur demeure. (3) Bac, ruche ou tuteur sur le tas restent en place, comme au 04. (4) Avec `ameublir` armé, un clic sur un tas l'ameublit ; seul `creuser` le prend.
- **Tests corrigés** : trois mises en place de `test_trou_beche.py` et `test_mare_agrandie.py` creusaient une parcelle qui venait de recevoir un tas ; elles enlèvent maintenant ce tas d'abord. Ce qu'elles vérifient n'a pas changé.
- **Pour le 04d** : (1) dans `sim/coup_de_beche.py`, prendre (`_refus_de_prendre`, `_pelletee_cm`) et poser (`_refus_de_poser`, `_poser`) ne se connaissent pas : la brouette remplace l'une ou l'autre moitié. `_poser` prend des cm, d'où qu'ils viennent. (2) `porter_pelletee` déterre et porte les graines vers l'arrivée : à la brouette, il faut un autre lieu pour elles. (3) Pont : `target` = le tas, `params` = l'arrivée. (4) Vue : `_grabbedTas` = la source ; `PrendrePelletee` et `ResoudreVerser` sont les deux clics. La brouette passe AVANT `TryAction` dans `WorldView.Controls.cs`, mais `ClicSurOutil` rend la main dès qu'un geste est armé. (5) `ResoudreVerser` refuse une autre tuile : à garder pour la bêche seule. (6) `ActionDispatch.cs` est à 298 lignes de code, `Hud.cs` à 313 : passer par un fichier à part.
- **Pour le 06** : (1) dessiner les tas depuis `tas_de_terre` = `{tuile: [[r, c, cm], …]}`, au dixième, clé absente sans tas. `r_tas, c_tas` de `trous` ne sert plus qu'au message. (2) `altitude` contient déjà le tas : le bloc monte, il manque l'aspect de terre meuble. (3) Un tas peut être dans la mare, ou loin de tout trou. (4) La trace `creuser` (cercle de mottes) reste autour d'un trou rebouché jusqu'à six semaines.
- **Tests** : `tests/test_tas_de_terre.py` neuf, 40 sur 40 ; `test_trou_beche.py` 46 sur 46 ; `test_mare_agrandie.py` 23 sur 23 ; pont 528 sur 528. `dotnet build` sans avertissement. `--trou` (étendu aux deux clics, `WorldView.BancPelletee.cs`) et `--clic` verts. 227 modules de `tests/` et `tests/bancs/` lancés, sauf `test_epaisseur_500ans` : les six échecs d’avant et `diag_morts_field`, les mêmes qu'au commit précédent, rejoués côte à côte ; aucun nouveau.

## Tronçon 04 d, fait (2026-12-31)
- **Fait** : `sim/terre_brouette.py` neuf (charger, vider, refus) ; la charge vit sur l'objet brouette, `terre` = `{sorte: cm}`, absente sans terre ; `BONUS_CAPACITE` = 10, moins une place par pelletée (`sim/brouette.py`). Verbe `porter_terre` : `params` `{vers: "brouette"}` ou `{depuis: "brouette"}`, `target` reste la parcelle du jardin. Pont 0.6.70. Vue : `world/WorldView.TerreBrouette.cs`, `visuals/OutilNode.Terre.cs`. Golden inchangé.
- **À l'écran** : `creuser` armé, un tas puis la brouette = chargée ; la brouette puis une parcelle de n'importe quelle tuile = versée. Le survol allume la brouette et le bandeau dit le mélange (« deux parts de sable, une de terre »). Sa case, au bout de l'inventaire, se clique pareil et le dit au survol. Brouette vide et bêche vide : le clic creuse derrière elle, comme avant.
- **Le broyeur ne va que dans la caisse** : avec lui, huit pelletées. Compter seulement les places d'inventaire en aurait laissé neuf, donc onze places dans une brouette de dix. Un outil, lui, peut rester sur soi : avec la seule bêche, dix pelletées entrent.
- **Effet de bord, à dire à Nico** : 2 + 10 = 12 places, exactement ce que prennent les onze outils du registre. Avec une brouette sans terre, on ne choisit donc plus ses outils, on les a tous ; « les mains pleines » n'arrive plus.
- **Prix** : charger et verser coûtent chacun une pelletée (15 de Vigueur, atténué par la maîtrise). Le kickoff ne le disait pas ; à confirmer au F5. Les brancards fatiguent au chargement seulement : ~500 pelletées [calcul, sans la pourriture, bois moyen].
- **Brancards cassés** : elle ne se charge plus et, tant qu'elle a de la terre, ne suit plus les gestes ; on la vide à moins de 4 m. Reste possible : la poser ailleurs à la main, terre comprise, comme avant pour une brouette cassée.
- **Écart, taille** : `WorldView.ActionDispatch.cs` passait à 302 lignes ; l'envoi d'un geste au pont en sort (`WorldView.EnvoiGeste.cs`), sans changement.
- **Limites** : (1) versé, le mélange monte le relief et rien d'autre ; repris, il est de la sorte de sa nouvelle tuile. Dette à ouvrir à la clôture. (2) Dans la pièce de l'atelier, la brouette rangée est dessinée sans sa terre. (3) Au-delà de trois outils, la caisse en montre une seconde brassée, pas un dessin par outil. (4) À peine prise dans un bâtiment, elle n'est au sol qu'après un premier geste : d'ici là, cliquer sa case.
- **À l'œil** : aucun cas de la caisse ne se confond, sauf deux parts de sable et une de terre, très proche du sable seul ; les mots tranchent.
- **Tests** : `tests/test_terre_brouette.py` neuf, 57 sur 57 ; `test_brouette.py` 41 sur 41, quatre attentes passées de 5 à 12 places ; `test_tas_de_terre.py` 40, `test_trou_beche.py` 46, `test_mare_agrandie.py` 23 ; pont 528 sur 528. 230 modules de `tests/` et `tests/bancs/` lancés, sauf `test_epaisseur_500ans` : les six échecs d’avant et `diag_morts_field`, sorties identiques au commit précédent, aucun nouveau. `dotnet build` sans avertissement. Bancs `--brouette` (étendu, `WorldView.BancTerreBrouette.cs`), `--trou` et `--clic` verts.
- **Pour le 06** : (1) un tas peut maintenant naître sur n'importe quelle tuile, loin de tout trou, et monter haut : dix pelletées font 150 cm, mais le relief s'arrête à 60, le surplus est refusé. (2) `AspectTerre` (`WorldView.TerreBrouette.cs`) donne la couleur d'une terre d'après `CouleurSol` ; un tas au sol prend celle de sa tuile, même s'il vient d'un mélange. (3) `terre_motteuse` (`StructuresSplats.Surface`) rend bien la terre meuble : la même matière irait au tas. (4) Bêche armée, la brouette prend le clic avant le trou et le tas qu'elle couvre.

## Tronçon 05, fait (2026-12-31)
- **Fait** : `world/WorldView.PointSol.cs` neuf. La souris donne deux points : `PointSol` (`_sourisSol`), la terre dessinée ; `ScreenToWorld` (`_sourisMonde`), inchangé, pour ce qui est dessiné au niveau 0. `TrouSousLaBeche` s'en sert à la place de son propre test. Vue seule : golden `5c8dec87…`, pont inchangé.
- **Qui prend quoi.** Terre dessinée : parcelle visée par un geste, losange de survol, point à planter / arroser / tuteurer, outil posé au sol, bord du jardin, seconde moitié d'épandre, repiquer et bouturer. Niveau 0 : pots (poser, prendre, déplacer, survoler), compost et ruche (prendre, retourner, miel), champignons, bêtes, butineurs, piqûre, rivière, murs des tonnes, pose de l'Atelier, brouette garée.
- **Écart 1, les plantes** : le point corrigé ne leur suffit pas, il change d'un coup au bord d'une parcelle. `FindPlant` et le préfiltre des branches (`FindSegmentGlobal`, oublié par le kickoff) mesurent maintenant jusqu'au pied DESSINÉ.
- **Écart 2, l'ordre de peinture** : dans la vue de départ, la parcelle de devant couvre celle de derrière. Dans les trois autres, `BuildGround` peint dans le même ordre, donc celle de DERRIÈRE est peinte par-dessus le haut de celle de devant. Le clic suit ce qui est peint. Défaut de dessin d'avant ce sprint, non touché.
- **Preuve** : `tools/capture_vm.sh -b full --clic` (`world/WorldView.BancClic.cs`), 2 min 30. Juge = les triangles du maillage peint. À côté, avant → après [graine 42, semaine 12, une partie ; tas forgés côté vue, une parcelle sur sept à 60 cm, une à 0] :

| | vue 0 | vue 1 | vue 2 | vue 3 |
|---|---|---|---|---|
| Jardin : centres, sur 1188 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| Jardin : points du sol, sur ~29 350 [un tous les 4 px] | 10350 → 0 | 6571 → 0 | 1066 → 0 | 5261 → 0 |
| Jardin : pieds de plante, sur 147 à 149 | 5 → 0 | 3 → 0 | 3 → 0 | 1 → 0 |
| Tas de 60 cm : centres non couverts | 174 → 0 sur 1066 | 66 → 0 sur 990 | 7 → 0 sur 1021 | 22 → 0 sur 998 |
| Tas de 60 cm : points du sol, sur ~29 600 [un tous les 4 px] | 11940 → 0 | 7884 → 0 | 1255 → 0 | 5832 → 0 |
| Tas de 60 cm : pieds de plante, sur 147 | 24 → 0 | 23 → 0 | 24 → 0 | 22 → 0 |

  Hors des tuiles, aucun point changé. Un vrai coup de bêche par vue, deux pots et un champignon : justes.
- **Autres bancs** : `--trou` passe, après un changement : il visait le coin du losange, que la terre haute de devant recouvre, et ce coin désigne maintenant cette terre. Plan `gestes_lisibles` : 24 gestes sur 25, comme avant ; `recolter` était déjà refusé (fruits pas mûrs).
- **Ce qui change pour le joueur** : le dessin du trou se referme quand la bêche passe sur le bord avant du trou, là où la terre de devant le recouvre. Avant, il restait ouvert alors que le clic visait ailleurs.
- **Pour le 06** : (1) un tas de 60 cm perd son sommet dans les vues 1 à 3 (écart 2) : à corriger dans `BuildGround` si le tas doit s'y lire. `PointSol` lit `Plots` au rang `r * Cols + c` et suppose cet ordre de peinture : changer l'un oblige à changer l'autre, et `--clic` doit repasser. (2) Pots, compost, tuteurs et supports sont dessinés au niveau 0 : sur un tas de 60 cm, ils paraissent ~12 px internes trop bas. L'arbre en pot est concerné. (3) `PointDessine(w)` donne le point écran d'un point posé sur la terre ; un banc qui clique passe par `PointACliquer`. (4) Le trou dessiné en permanence doit être recouvert par la terre haute de devant, comme le sol, sinon on verra un trou là où le clic prend la voisine.

## Tronçon 06, fait (2026-12-31)
- **Fait** : trous et tas toujours dessinés, bêche en main ou non, à tous les zooms (`world/WorldView.TerreRemuee.cs`, neuf). Magazine : les 13 jeunes arbres dans leur rubrique, avec le conseil de plantation et leurs noms français. Golden inchangé, pont inchangé (0.6.70). `dotnet build` sans avertissement.
- **Écart 1, pas de calque neuf** : trou et tas sont des triangles du maillage du sol, posés au rang de leur parcelle. La terre haute de devant les cache donc comme elle cache le sol, et le clic, qui suit ce maillage, reste juste. Un calque posé par-dessus aurait montré des trous là où le clic prend la voisine. Aucune prise de texture de plus : `terre_motteuse` entre dans le tableau existant. Refait seulement si le registre, le relief ou la vue change.
- **Trou** : deux parois au fond, hautes de la profondeur ouverte, plafonnées à 30 cm ; pas de paroi entre deux trous voisins. Bêche en main au survol, `ParoisTrou` prend la place, comme avant. L'eau s'étale au fond, sans dire si elle est haute ou basse.
- **Mare** : un trou au champ `mare` est dessiné avec la mare, même à sec.
- **Tas** : à sa vraie hauteur, alors que le reste du relief est dessiné à moitié. À la même échelle que le sol, 15 cm ne se voyaient pas.
- **Ordre de peinture corrigé** : dans les vues 1 à 3, la parcelle de derrière était peinte sur le haut de celle de devant. Chaque tuile se peint maintenant du fond vers l'avant dans les quatre vues ; `PointSol` suit le même ordre.
- **Écart 2, plantes en pot** : elles étaient dessinées au niveau du sol, devant leur pot, tronc sur la terre cuite. Elles sont maintenant posées sur la terre du pot (enfants du nœud pot). Vaut pour tous les pots et bacs, pas seulement l'arbre.
- **Écart 3, moteur** : « chene commandé » devient « chêne commandé » (`nom_article`, `sim/jeune_arbre.py`). Messages seuls.
- **Banc `ToutPosseder`** : il ne commande plus les jeunes arbres.
- **Bancs** [graine 42, une partie chacun] : `--terre` (neuf, `WorldView.BancTerre.cs`) : vrai trou et son tas ; berge gagnée par la mare en 5 semaines ; trou d'argile en eau après 21 semaines ; pommier commandé, reçu en pot, repiqué par deux vrais clics. `--clic` : dans les quatre vues, 0 point à côté sur ~29 400 [un tous les 4 px], relief du jardin puis tas de 60 cm. `--trou NE,E,SE` et `--brouette` : aucun échec. Seize prises de texture simulées (`tools/seize_prises.c`) : mêmes images à l'œil.
- **Tests Python** : golden, `test_jeune_arbre` 23 sur 23, `test_catalogue_objets` 46 sur 46, `test_tonne` 50 sur 50, `test_etabli` 58 sur 58, `test_brouette` 41 sur 41, `test_accroche_pont`. Pont : 528 sur 528. Les autres suites n'ont pas été relancées : le moteur n'a changé que par ces messages.
- **À l'œil** (`planche/`) : le trou se lit dès ×4, et encore à ×1. Son eau aussi. Le tas de 15 cm est ce qui se lit le moins bien : à ×4 on voit une terre sombre et sans fissures, le bombé ne vient qu'à ×8.
- **Défauts restants** : (1) à l'automne et en hiver, les feuilles mortes recouvrent le tas et une partie du trou. (2) Une branche ou un caillou tombé sur la parcelle est dessiné au fond du trou, en entier. (3) Un tas de 60 cm cache la parcelle derrière lui : 140 à 146 centres couverts sur 1188 quand une parcelle sur sept porte un tel tas [tas forgés] ; il faut tourner la vue. (4) Pots, composts et tuteurs restent dessinés au niveau 0 : sur un tas, ils paraissent enfoncés. (5) L'arbre en pot garde ses feuilles vertes l'hiver : le pot n'a pas de saison dans le moteur ; repiqué, il les perd aussitôt.
- **Taille** : `WorldView.Snapshot.cs` reste à 318 lignes de code, en zone de vigilance (317 avant). Les deux fichiers neufs sont sous 160.

## Points F5 pour Nico (tronçons 01 à 06)
**Le trou et sa terre**
1. Creuse une parcelle à la bêche, puis range la bêche. Le trou reste visible, avec un tas de terre à côté. Le vois-tu bien à ×4 ? Le tas ressemble-t-il à de la terre ?
2. Creuse une parcelle où poussent de petites plantes. Elles disparaissent.
3. Creuse au pied d'un gros arbre. La bêche refuse et dit pourquoi, sans prendre de Vigueur.
4. Tourne la vue quatre fois autour d'un trou. Il reste un trou dans chaque vue.
5. Creuse sur la tuile d'argile (E) et laisse passer l'automne. L'eau finit par venir au fond.
6. Laisse un trou ouvert plusieurs saisons. Il devient moins profond. Le rythme te plaît-il ?
7. Bêche en main, clique le tas, puis clique ailleurs sur la même tuile. La terre a changé de place.
8. Verse un tas dans un trou. Le trou se rebouche.

**La mare**
9. Creuse le bord de la mare, plusieurs coups si besoin, et laisse passer quelques semaines. L'eau gagne le trou, la mare est plus grande.
10. Verse deux pelletées dans la mare. À cet endroit, elle n'a plus d'eau une bonne partie de l'année.
11. L'été, regarde l'argile loin de la mare. Plus de moustiques là où il n'y a plus d'eau ; il en reste à la mare.

**La brouette**
12. Bêche en main, clique un tas puis la brouette. Elle se charge.
13. Clique la brouette puis une parcelle d'une autre tuile. La terre s'y pose.
14. Charge du sable, puis de la terre. En passant la souris dessus, le bandeau dit le mélange.

**Le clic**
15. Passe la souris sur une terre haute ou sur un tas, dans les quatre vues. Le losange est bien sur la terre que tu montres, et le geste tombe là.

**Le jeune arbre et la maîtrise**
16. Ouvre le Magazine et descends. Les treize jeunes arbres ont leur rubrique. Commandes-en un.
17. La semaine suivante, prends le colis à la boîte. L'arbre est là, planté dans son pot.
18. Choisis « repiquer », clique le pot, puis une parcelle claire. L'arbre est en terre.
19. Regarde tes autres pots et tes bacs. Les plantes sortent bien de la terre du pot.
20. Sème des fraisiers et mène-les jusqu'au fruit. La maîtrise du fraisier dépasse le palier 2. Compte de 35 à 85 semaines [3 parties].
21. Si un arbre venu tout seul arrive à maturité, la fiche « succession » s'ouvre. C'est long : 6 à 8 ans dans mes essais [3 parties].

## À trancher par Nico
Rien ici n'est accepté : ce sont mes choix, les plus simples.
1. **Le cercle de mottes** qui restait six semaines autour d'un trou n'est plus dessiné : le trou et son tas le remplacent. C'est un effet retiré.
2. **Le tas à sa vraie hauteur**, deux fois plus haut que le reste du relief ne l'est à l'écran. Un très gros tas cache la parcelle derrière.
3. **Les parois du trou s'arrêtent à 30 cm** à l'écran, même si le trou est plus profond.
4. **L'eau d'un trou** couvre tout le fond, qu'il y en ait peu ou beaucoup.
5. **Les feuilles mortes** tombent aussi sur le tas et dans le trou, et les cachent en partie. **Tranché par Nico le 2026-12-31 : « elles sont au fond du trou ».** Codé : elles tombent sur le fond, les parois restent nues (`FondTrou`, `world/WorldView.TerreRemuee.cs`). Sur le tas, rien ne change : il n'en a pas parlé.
6. **Pots, composts et tuteurs posés sur un tas** paraissent enfoncés. À corriger, ou est-ce rare ?
7. **Un gros arbre arrête la bêche** au lieu de disparaître.
8. **La brouette offre 12 places** : sans terre dedans, tous les outils y tiennent, on ne choisit plus.
9. **Charger et verser la brouette coûtent chacun une pelletée** de Vigueur (15 au départ). **Nico, 2026-12-31 : « pour l'instant c'est inconséquent »** : inchangé, à revoir avec l'équilibre.
10. **Une parcelle de la mare remontée à 12 cm** ne reçoit plus l'eau de la nappe.
11. **Un trou sur une bosse ne se referme jamais**, faute de terre plus haute autour. **Accepté par Nico le 2026-12-31.**
12. **« L'autre maîtrise » est « succession »**, dont la fiche ne parle que d'herbes.
13. **Un fruit mûri avant le palier 2** n'use pas la preuve de la plante, qui pourra compter plus tard.
14. **Le pot de 200 L reste au joueur** une fois l'arbre planté.

## D210 a — moustiques et tourbe l'été sur l'argile
- **Cause, relue au code** : `_eau_stagnante_grid` et `_mare_habitat_grid` (`data/code/fields/population/resources.py`) lisent `marais_memory`. Cette mémoire monte et descend de 5 % par semaine (`MARAIS_LERP`, `fields/ecofields/constants.py`) ; un hiver de flaques suffit donc à la charger.
- **Essai moustique** : ressource ET habitat lus sur la seule lame d'eau (moustique et libellule). Parcelles × semaines avec moustiques plus de 3 semaines après l'eau, hors tuile NE : 1585, 943, 2257 → 0, 0, 0 [graines 42, 7, 2026, 104 semaines, une partie chacune]. La mare garde ses moustiques autant de semaines, 52, 54, 52, inchangé. Prix : libellules à la mare divisées par deux environ, 794, 724, 994 → 343, 357, 431. Rossolis vivants à la fin : 3, 2, 3, inchangé.
- **Essai tourbe**, rejoué hors moteur sur l'eau de l'an 2 répétée dix ans [mêmes graines ; sans effet en retour sur l'eau]. Parcelles × semaines tourbeuses hors tuile NE, la dixième année, puis mémoire la plus basse d'une parcelle de la mare :

| Montée / descente par semaine | 42 | 7 | 2026 | mare, au plus bas (42) |
|---|---|---|---|---|
| 0,05 / 0,05 (aujourd'hui) | 808 | 140 | 446 | 0,37 |
| 0,03 / 0,05 | 348 | 10 | 84 | 0,33 |
| 0,02 / 0,05 | 105 | 0 | 16 | 0,28, sous le seuil de sortie 0,30 |
| 0,015 / 0,03 | 138 | 0 | 33 | 0,40 |

- **Conseil provisoire** : 0,015 / 0,03. Conséquence visible à demander à Nico : une mare creusée par le joueur mettrait environ 24 semaines d'eau continue à montrer sa tourbe et 60 à devenir marais, contre 7 et 18 aujourd'hui [calcul].
- **Golden, mesuré** (`mesures/gold.py`) : la règle des moustiques le laisse intact ; la tourbe 0,015 / 0,03 le change (`3dd4c060…` → `5c8dec87…` avec ce script). Re-figeage à annoncer au tronçon 01. Cause probable, à confirmer : les flaques du smoke chargent la mémoire (max 0,73 → 0,32), que lisent la décomposition et le pH.
- **Essai retenu, tout ensemble** (`mesures/moust.py`, variante D : moustique, ressource et habitat sur la lame seule ; libellule, habitat INCHANGÉ ; tourbe 0,015 / 0,03) [graines 42, 7, 2026, 104 semaines, une partie chacune] : moustiques plus de 3 semaines après l'eau hors NE 0, 0, 0 ; semaines avec moustiques à la mare 52, 54, 52, inchangé ; libellules à la mare 794, 724, 994 → 468, 404, 485 ; tourbe hors NE en l'an 2 : 9, 0, 102 parcelles × semaines ; la tourbe de la mare tient ; rossolis 3, 2, 3. Il reste des libellules hors NE plus de 3 semaines après l'eau : 128, 0, 152.

## D201 k — le clic tombe derrière, sur une terre haute
- **Cause** : `ScreenToWorld` (`world/WorldView.Projection.cs`) projette au niveau 0, alors que le sol et les plantes sont dessinés remontés de `ReliefRiseAtPlot` (altitude + épaisseur). `FindPlot` et `FindPlant` (`WorldView.ActionPicking.cs`) reçoivent ce point faux ; le losange de survol aussi (`WorldView.Curseur.cs`).
- **Piste** : corriger le POINT une fois, là où la souris devient un point du monde (`WorldView.Survol.cs`, `WorldView.ActionDispatch.cs`), plutôt que chaque geste ; prendre la parcelle DESSINÉE sous la souris, la plus en avant si deux se couvrent. `TrouSousLaBeche` (`WorldView.Trou.cs`) fait déjà ce calcul pour les trous. Vue seule, golden intact. Rien à trancher avec Nico.
- **Deux points, pas un** (relu au code) : sol, plantes, outils posés et boîte sont remontés du relief ; conteneurs, champignons, butineurs et bêtes sont dessinés au niveau 0 (`WorldView.Conteneurs.cs`, `CarpophoreLayer.cs`, `ForagerLayer.cs`, `MacroLife.cs`). Le point corrigé sert donc à `FindPlot` et `FindPlant` ; les autres gardent le point actuel. Relief au départ : 0,3 à 40 cm, soit 8 px internes au plus, pour une demi-parcelle de 10 [graine 42].
- À relever : tous les appels de `ScreenToWorld` (hub, boîte, brouette, atelier, champignon, conteneurs), pour ne pas corriger deux fois.

## D209 b — la maîtrise des fruitiers bloquée au palier 2
- **Cause** : le palier 2→3 demande l'événement `repro`, lu sur la ligne « 🌰 Reproduction ». Un fruitier ne l'écrit plus : ses jeunes lèvent sous « 🌱 Levée (semé par chute/merle/geai…) », que la détection (`sim/maitrise_detection.py`) ne lit pas ; le carnet, si (`semis_spontane`).
- Espèces touchées : cerisier, chêne, fraisier, framboisier, hêtre, noisetier, noyer, pommier.
- **Piège** : même lue, la preuve exige un geste du joueur sur la MÊME parcelle dans les 4 semaines d'avant (`FENETRE_IMPUTATION`). Une graine tombée en automne lève au printemps, ailleurs : la preuve n'arriverait presque jamais. **Choix pour Nico** : qu'est-ce qui prouve qu'on a amené un fruitier à se reproduire ?
- **Mesuré** : ces jeunes existent mais sont rares, sans jardinier, en deux ans [graines 42, 7, 2026, une partie chacune], toutes origines sauf la forêt : cerisier 4, 1, 0 ; pommier 1, 0, 1 ; noisetier 7, 0, 0 ; noyer 1, 2, 2 ; hêtre 0, 0, 4 ; chêne 0, 1, 0 (plus 7 et 4 venus de la forêt, graines 7 et 2026) ; fraisier et framboisier aucun. Le palier demande 4 preuves (`preuves_requises(2)`).
- **Découvert** (`mesures/recolte.py`, `mesures/arbres.py`) : le joueur ne peut PAS semer un arbre. Leurs graines n'entrent jamais dans sa réserve (`_SPECIES_KEY`, `sim/engine/passe_vivant.py`, ne lit que `PLANT_CATALOGUE`) et le pont refuse de les planter (`tools/simserver/actions.py`). Fraisier et framboisier, si : 17, 34, 32 et 5, 7, 9 graines récoltées en deux ans. Semer des arbres = à verser à l'epic Arbres, pas ici.
- Le palier 3→4 lit le même événement et demande 8 preuves (2, 4, 8, 16) : la règle choisie vaut pour les deux.
- Bambou et lierre : tranché par Nico, rien à faire maintenant.

## Décisions de Nico (2026-12-31)
1. **Tourbe 0,015 / 0,03 : oui**, « mais un trou fait à la bêche doit pouvoir se remplir d'eau ».
2. **Libellules moins nombreuses à la mare : oui.**
3. **Preuve d'un fruitier** : « il faut une trace des fruits du travail fait sur la graine pour avoir la preuve. si 4 graines sont menées à bout en parallèle ça marche ». Donc un travail du joueur mené jusqu'au résultat, et les preuves se cumulent en parallèle. Un jeune né tout seul ne suffit pas. Le sens exact de « mené à bout » est redemandé.
4. **Semer des arbres : epic Arbres** (à verser à `BACKLOG.md` en figeant). **Pour le moment : commander un jeune arbre au magazine et le planter à la réception** → entre dans CE sprint.

## Mesures sur ces réponses
- **Trou de bêche** (`mesures/trou.py`) [graines 42 et 7, 3 trous par tuile, 1 an, tourbe d'aujourd'hui]. Parcelles qui prennent l'eau au moins une semaine, sans trou / un coup / deux coups : argile 12, 17, 18 sur 18 (jusqu'à 22 semaines) ; terre 1, 3, 3 sur 18 (jusqu'à 10) ; sable 0, 0, 2 sur 12 (une semaine). La vitesse de la tourbe n'entre pas dans le calcul de l'eau (`ruissellement.py`).
- **Jeune arbre** (`mesures/jeune.py`) : les briques existent. Commande, livraison S+1, boîte : `sim/catalogue.py` (patron : la tonne, `sim/tonne.py`, 30 Vigueur). Mise en terre : `repiquer` (`sim/actions/conteneurs.py`) accepte un arbre pré-poussé de 2 ans en pot. Un an après, sans soin, 13 espèces plantées serrées, surtout au nord : 6 vivants sur 13 (graine 7), 7 sur 13 (graine 42) [une partie chacune]. Pot de 20 L trop petit : toutes « chignon ». Causes de mort non cherchées ; calibrer pot, âge et place avant de livrer.

## Décisions de Nico, second lot (2026-12-31)
1. Trou : l'argile garde l'eau, la terre et le sable la boivent, **ok**. En plus : le trou reste visible, ses plantes disparaissent, sa terre va sur une parcelle à côté, l'eau finit par l'effondrer et le combler avec la terre des voisines.
2. Mené à bout = **quand il fait un fruit**. L'arbre du magazine **ne compte pas**. Un arbre germé tout seul qui arrive à maturité compte, « mais c'est une autre maîtrise vu que le chemin est différent ».
3. Les 13 arbres dès le départ, 40 Vigueur, 2 ans, en pot : **ok**.

## Mes choix, dits à Nico, à confirmer au F5
- Un gros arbre arrête la bêche au lieu de disparaître.
- L'« autre maîtrise » est le concept « succession », qui a déjà sa fiche.
- Un trou seul se referme avant de devenir marais ; une mare large aux berges plantées tient.
- Les six arbres fruitiers restent au palier 2 jusqu'à l'epic Arbres, faute de pouvoir semer un arbre.
