# Sprint RÉCOLTE GARDÉE (D137, 1/3) — état et carnet de conception

**CONCEPTION FIGÉE le 2026-12-22 (accord de Nico).** Doc qui fait foi : `docs/joueur/gestes/conception_recolte_gardee.md`.
**Prérequis : `sprint_economie_vigueur` (D192), clos côté code le 2026-12-23.** Golden `5c8dec87…` INCHANGÉ à chaque tronçon (le doc cite encore `bce813af…`, périmé).
**Kickoffs relus au code le 2026-12-31** : voir « Relecture du 2026-12-31 ».

| Tronçon | Kickoff | État |
|---|---|---|
| ① prendre pour de vrai | `01_prendre.md` | FAIT le 2026-12-31, golden `5c8dec87…` inchangé |
| ② la réserve vit | `02_reserve.md` | FAIT le 2026-12-31, golden `5c8dec87…` inchangé |
| ③ l'automate sait faire | `03_automate.md` | FAIT le 2026-12-31, golden `5c8dec87…` inchangé, à commiter |
| ④ pont, banc, calibrage | `04_pont_banc.md` | à faire |
| ⑤ étagères en splats | `05_etageres_splats.md` | à faire |
| ⑥ vue Godot, F5 | `06_vue_f5.md` | à faire |

Sprints suivants de D137, à figer après celui-ci : troc du village, puis coup de main (doc §4 et §5).

## Sujet
Où vont les fruits récoltés, comment les garder et les transformer. Étagères prévues sur le mur nu de l'appentis
(Nico, 2026-12-21), pour ce qui supporte le dehors. Lire `DETTE.md` D137.

## Constats au code (vérifiés)
- `recolter` (`data/code/sim/actions/gestes.py`) ne lit ni ne retire `plant.fruits`, et ne pose aucune trace sur la plante :
  8 récoltes de suite du même pied de tomate = 20 → 100 de Vigueur, 5 fruits avant, 5 après [mesure directe de la façade,
  1 pied, hors pont]. Coût 5, gain 15 × maturité de la PLANTE : une source de Vigueur sans fin, et du résidu créé à chaque fois.
- `manger` avec fruit ciblé retire bien 1 fruit de la cohorte ; sans cible (feuille), rien n'est retiré, gratuit.
- Fruits comptés (`fruitier`) : tomate, courgette, fraisier, framboisier, figuier, pommier, cerisier, noyer, chêne, hêtre,
  noisetier. Absents : poivron, haricot, myrtille, blé, seigle, ail, carotte, feuilles et aromates.
- Les fruits de l'arbre nourrissent déjà le merle, tombent en litière et sèment (`sim/zoochorie.py`, `sim/engine/decompo.py`) :
  retirer le vrai fruit rend l'arbitrage cueillir / laisser réel sans mécanique ajoutée.
- `sim/appentis.py` = patron du stock joueur (lots, pas hebdo de séchage, opt-in, golden neutre).
- Foyer et cuisine : pas implémentés (D54). Graines : `player_seed_bank`, remplie par la phase récolte du tick d'automne.
- Gestes liés à adapter : automate (`tools/jardinier_auto`), quêtes `recolte_cumulee`, trèfle à quatre feuilles.

## Proposition en balance (reco de Claude)
Récolter = prendre de vrais fruits et les mettre en réserve. Ce que ça rend en Vigueur : hors D137 (voir décision 1).

## Décisions arrêtées
1. **La Vigueur sort de D137** (Nico, 2026-12-22) : conception dédiée → D192. D137 ne décide ni quand ni combien la
   récolte et la réserve rendent de Vigueur.
2. **La réserve se perd** (Nico, 2026-12-22). Rythme par espèce et sort de ce qui est perdu (compost) : reco, à confirmer.
3. **Le troc** (direction Nico, 2026-12-22, « j'ai l'impression qu'il faudrait arriver à… ») : échanger la récolte contre
   de la Vigueur, des outils, ou des récoltes qui ne poussent pas au jardin. Modalités à trancher (lot 2).
4. **Transformations simples d'abord** (Nico, 2026-12-22) : sécher et extraire les graines, à l'appentis. Confitures et
   bocaux : plus tard, avec le foyer (D54).
5. **Troc par les voisins, lettres et colis** (Nico, 2026-12-22, A). Pas d'étal, pas d'argent.
6. **« Contre de la Vigueur » = un coup de main sur UNE tâche précise** (Nico, B) : construire l'atelier, arroser les
   plantes… L'automate se branche sur cette tâche et la réalise à la hauteur du travail possible (budget de travail fini).
7. **Les graines des récoltes reçues se sèment** (Nico, C). Reco : seulement si elles peuvent germer (confiture → rien).
8. **Chaque voisin a sa spécialité, « c'est tout un village »** (Nico, 2026-12-22, D).
9. **Le chantier demande de l'aide** (Nico, E) : il réclame du travail, fourni par le joueur ou un voisin (lecture de Claude :
   remplace la durée fixe de 3 semaines ; le chantier de D153 ③ est donc à modifier).
10. **Ce qu'on prend disparaît de la plante** (Nico, F) : une branche de basilic coupée n'est plus sur le pied, un fruit
    cueilli n'est plus sur l'arbre. Vaut au moteur ET au dessin.
11. **On ne voit pas le voisin : on voit l'automate s'activer, par ses icônes** (Nico, 2026-12-22, G). Pas de personnage.
12. **Un clic = un fruit ; la maîtrise de la récolte augmente le nombre de fruits par clic**, jusqu'à récolter tout l'arbre
    d'un clic, en dépensant la Vigueur associée (Nico, H). La maîtrise fait gagner des clics, pas de la Vigueur.

13. **Le don automatique de graines à l'automne RESTE** (Nico, 2026-12-22, I, contre la reco de Claude). Ne pas rouvrir.
    Conséquence (lecture de Claude, à confirmer) : extraire est un PLUS, jamais un passage obligé : graines d'un fruit choisi, et graines
    des récoltes reçues des voisins (décision 7), que le don d'automne ne donne pas.
14. **Limite du troc** (Nico, J, « ok pour l'instant » : à revoir au F5) : panier jusqu'à 60 de travail, voisin servi pour 4 semaines, un
    seul coup de main à la fois.
15. **Trois sprints en série** (Nico, K) : récolte gardée → troc du village → coup de main.
16. **L'automate doit savoir faire tout cela** (Nico, 2026-12-22, après figeage) : cueillir et tenir la réserve → tronçon ③ ajouté.

## Village — spécialités proposées (tirées de leurs lettres, `sim/quetes_corpus.py`), à valider
Gaston : construire, outils, osier. Augustin : tailler, greffer (ancien pépiniériste). Bertrand : ruches. Amélie : aromates,
pots. Odette : compost, paillage. Marcel : potager, arrosage. Léa (enfant) : petits travaux.
« Pas de PNJ » (corpus, `CLAUDE.md`) reste respecté : décision 11.

## Prélèvement visible — constats au code
- Fruits : le moteur sait déjà en retirer un (`manger` ciblé) et le pont envoie le nombre par cohorte ; `recolter` doit faire pareil.
- Basilic : AUCUNE branche au moteur (espèce sans squelette, port dessiné par la vue). Une coupe rabat tout le pied, repousse
  en 8 semaines ÷ gène `repousse` (`sim/actions/taille_herbacee.py`). Il faut un compte de brins pris, et une vue qui efface
  le brin cliqué. Même besoin pour les autres aromates et feuilles.
- Poivron, haricot, myrtille : pas de fruits comptés ; les ajouter peut toucher le golden, à mesurer.
- Carotte, ail : prendre = la plante entière. Blé, seigle : une moisson (reco, cohérente avec la décision 10).

## Coup de main — constats au code
- Réutilisable : l'automate joue après chaque semaine, côté pont (`tools/simserver/commands.py`), trie ses gestes et sait
  s'arrêter à un budget (`_couper_au_budget`). Verbes câblés dont arroser, pailler, grelinette, tailler, récolter, planter.
- Manque 1 : aucun filtre de tâche dans `ProfilAutomate` (il fait tout ce que ses règles proposent).
- Manque 2 : le budget est la Vigueur du JOUEUR ; il faut une réserve de travail propre au voisin.
- Manque 3 : construire n'est pas un verbe de l'automate, et le chantier de l'Atelier dure 3 semaines fixes, sans travail
  à fournir (`sim/atelier_batiment.py`) ; coût 40 de Vigueur à la pose.
- L'automate ne soigne que les zones cultivées ; il vit dans `tools/`, donc `sim` ne peut pas l'importer (branchement au pont).

## Troc — ce qui existe et ce qui est proposé
- Existe : 7 voisins qui écrivent (Marcel, Léa, Amélie, Bertrand, Gaston, Odette, Augustin), boîte aux lettres, colis livrés
  la semaine suivante (`sim/catalogue.py`), récompenses variées des lettres. Marcel propose déjà des tomates contre de la
  confiture de coings (`sim/quetes_corpus.py`), mais la lettre compte des gestes `recolter`, rien n'est donné.
- Proposé : panier déposé à la boîte aux lettres, réponse par colis la semaine suivante ; pas de PNJ visible, pas d'argent.
- Garde-fou proposé : chaque voisin a un besoin fini (rassasié → il ne prend plus), sinon la source sans fin revient.
- À ne pas oublier : une récolte étrangère porte des graines → nouveau canal d'acquisition d'espèces, à côté du magazine.

## Questions posées à Nico (lot 1)
1. Vigueur → sortie, D192. 2. Garde → oui, ça se perd (décision 2). 3. Transformations → simples d'abord (décision 4).

## Questions posées à Nico (lot 2) — A, B, C TRANCHÉES (décisions 5 à 7)
A. Troc : demandes et offres des voisins, ou étal à prix fixes ? B. Que veut dire « contre de la Vigueur » : coup de main
d'un voisin, ou points rendus ? C. Graines des récoltes étrangères : semables ?

## Questions posées à Nico (lot 3) — D, E, F TRANCHÉES (décisions 8 à 10)
D. Tâche libre, ou selon le métier de chaque voisin ? E. Chantier : le voisin raccourcit la durée, ou paie l'effort ?
F. Plantes sans fruits comptés : racine/bulbe = plante prise, feuilles = repousse, grains = une fois ?

## Questions posées à Nico (lot 4) — G, H TRANCHÉES (décisions 11 et 12)
G. Voit-on le voisin travailler, ou seulement ses traces et sa lettre ? H. Arbre chargé : un clic = un fruit, ou une poignée ?

## Coût perf estimé
~0 : un pas hebdo sur les lots de la réserve, hors boucle des plantes. Golden `5c8dec87…` intact visé.

## Reprise du 2026-12-22, après D192 figée — constats neufs au code
- **Les graines arrivent déjà toutes seules** : au tick de récolte, chaque plante vivante, fécondée et fertile dépose une graine dans
  `player_seed_bank` (`sim/engine/passe_vivant.py`, « 11. Récolte »), sans geste. Ce don reste (décision 13).
- La technique `récolte` a déjà un palier, crédité à l'usage (`tools/simserver/actions.py`) : il peut porter la décision 12.
- Les lettres qui comptent des `recolter` (tomate 4 et 5, basilic 3) resteront valables si le compte se fait par FRUIT ou brin pris.
- Le sol reçoit déjà un résidu à chaque `recolter` : il faudra le lier à ce qui est pris, sinon cueillir 100 cerises = 100 résidus.
- Ordre d'exécution : `sprint_economie_vigueur` (D192) doit être CLOS avant le premier sprint de D137 (fiches, faim, effort).

## Propositions de Claude (défauts, valables sauf objection de Nico)
- Fruits par clic selon le palier de `récolte` : 1, 3, 10, 30, tout l'arbre [placeholder]. Mûrs seulement, le fruit cliqué d'abord ;
  Vigueur insuffisante → on prend ce qu'on peut payer.
- Garde en semaines [placeholders] : fraise et framboise 1, cerise et figue 2, tomate 3, courgette 4, pomme 20, noix, noisette, gland et
  faîne 40 ; séché 40. Un lot gâté reste sur l'étagère, un clic le porte au compost : rien ne disparaît du cycle.
- Fruit mangé depuis la réserve : même faim et même fiche que D192, × fraîcheur.
- Chantier faisable seul : le travail à fournir remplace les 3 semaines ; il se paie en plusieurs fois, par soi ou par un voisin.
- Poivron, haricot, myrtille : cueillis par « brins » (le poivron n'a pas de squelette pour porter des fruits) ; vrais fruits = dette.
- Découpage en trois sprints : ① récolte gardée (prendre, réserve, perte, sécher, graines, étagères) ; ② troc du village (panier, colis,
  récoltes étrangères) ; ③ coup de main (chantier en travail, tâche confiée, automate à budget). Chacun finit par sa vue Godot.

## Questions posées à Nico (lot 5) — I, J, K TRANCHÉES (décisions 13 à 15)
I. Graines : pour les plantes à fruits comptés, supprimer le don automatique d'automne (la graine vient du fruit cueilli) ? Reco : oui.
J. Limite du troc : un panier vaut la somme de ce que ses fruits nourrissent (fiches D192, comme mangés avec faim, sans rassasiement),
   jusqu'à 60 de travail [placeholder] ; ensuite ce voisin est servi pour 4 semaines [placeholder] ; un seul coup de main à la fois. Reco : oui.
   Repères : un arrosage coûte 15, 30 pommes = 60. Le verger mûr borne le total : ~670 de travail par an [4 arbres, 1 pied chacun, moyenne
   de 2 seeds, fiches provisoires], contre 880 au plus aujourd'hui pour le joueur [calcul, sans maîtrise].
   Écarté : la formule de faim de D192 appliquée au voisin (20 au plus par panier = un arrosage, trop maigre).
K. Trois sprints en série au lieu d'un ? Reco : oui.

## Relecture du 2026-12-31 (scrummaster, avant lancement)
Aucune décision touchée. Ce qui a changé depuis le 2026-12-22 :
- **D192 codée** : `sim/nourriture.py` (fiches des 11 fruits), `sim/corps.py`, `vigueur.nourrir`. `recolter` rend toujours 15 × maturité sans rien retirer : ① reste entier.
- **D195 close** (epic Sous-sol) : `qi_local` lit la terre voisine. Les fruits des arbres de bord nourrissent mieux qu'aux mesures de D192 ; à remesurer au ④.
- **Semer un arbre est impossible** (confirmé au code, reporté à l'epic Arbres par Nico) : « extraire les graines » sert à tomate, courgette, fraisier, framboisier.
- **Maîtrise des fruitiers** : la preuve est un fruit mûr porté par un pied semé par le joueur, lue avant tout geste de la semaine. Compatible avec la cueillette.
- **Jeune arbre en pot, brouette** : sans effet ici. La brouette porte outils et terre, pas de récolte ; un pied en pot n'est pas une cible de `recolter`.

Effets que le joueur a aujourd'hui et que la conception retire (doc §3.1, §3.2), à lui redire à la recette :
- cueillir ne rend plus de Vigueur ; elle revient en mangeant ;
- une plante dont la fiche dit « rien » ne se cueille plus : aujourd'hui, toute plante sans fruit se récolte et rend de la Vigueur ;
- une feuille mangée prend un brin, au lieu d'être gratuite et sans fin.

## Tronçon ① — fait le 2026-12-31
**Code neuf** : `sim/recolte_fiches.py` (une ligne par espèce), `sim/reserve.py` (lots), `sim/actions/recolte.py` (la règle ; `disponible(plant, semaine)`
= la seule question « y a-t-il quelque chose à prendre ? », pour le joueur, `manger` et l'automate), `tools/simserver/recolte_pont.py` (visée, mots, quêtes).
Tests : `tests/test_recolte.py`. Pont resté en 0.6.70 : `target.fruit` et `target.brin` déjà acceptés par `recolter`, `target.brin` par `manger` ; version à monter au ④.

**Mesure** : l'automate a fait 491 récoltes, toutes réussies [monde full, 1 seed, 60 semaines, profil LIBRE, palier 0 = une pièce par clic], surtout basilic,
thym, menthe, haricot. Une pièce y rend peu : basilic 0,39, pomme 0,46 [même run, moyenne par lot, 1 seule pomme] : à regarder au ④.

**Placeholders à régler au ④**
- `recolte_fiches.py` : `EFFORT_BRIN` 0,05 ; `EFFORT_PIED` 0,5 ; `EFFORT_MOISSON` 1 ; efforts poivron 0,15, haricot 0,03, myrtille 0,02 ; ce que nourrissent
  brin 1,5 (= `FEUILLE`), poivron 1,2, haricot 0,3, myrtille 0,1, carotte 2, ail 1, grains 3 ; gardes brin 1, poivron, haricot et myrtille 3, carotte 12, ail 26,
  grains 52 (fruits : doc §3.3) ; brins par pied de 4 (poivron) à 20 (myrtille).
- `recolte.py` : `PAR_CLIC` 1, 1, 3, 10, 30, puis tout (paliers 0 à 5). Le trèfle à quatre feuilles coûte `EFFORT_BRIN`.

**Choix faits au code** (à trancher par Nico s'il n'est pas d'accord)
- Fleurs à cueillir (lavande, achillée, violette, jasmin) : seulement quand la plante est en fleur. Vivace dormante : rien en hiver.
- Carotte et ail : à prendre une fois le stade de la racine accompli, pas dès qu'il commence.
- Fruit visé vert ou brin visé déjà pris : refus, on ne prend pas le voisin.
- La moisson ne laisse que sa paille au stock, aucun chaume au sol.

**Écarts au kickoff** : aucun sur les décisions. L'automate lit `a_cueillir` au lieu de la maturité de la plante ; `percevoir` et `but_satisfait` reçoivent la semaine.

**Attentes de tests changées** : `vigueur/gestes.py` A6 (récolter coûte et ne rend rien, le fruit part) et A9 (le pied porte un fruit) ; `maitrise_seam.py`
(la maîtrise ne baisse plus le prix d'une récolte, décision 12) ; `test_quatre_feuilles` (la façade rend une `Prise` ; la seconde récolte est refusée) ;
`test_automate_planif` et `_troncon2` (signature, champ de perception).

**Découvertes, non corrigées**
- `tools/jardinier_auto/planification.py` l. 105 passe la semaine ABSOLUE à `saison_de`, qui attend 1 à 52 : dès l'an 2, le planificateur se croit toujours en
  hiver. Même défaut corrigé dans la perception semiologique, puisque sa signature changeait.
- Le budget de l'automate (`_couper_au_budget`) compte encore 5 par récolte, le comptage des morts prend une carotte tirée pour une morte, et un objectif avance
  de 1 par geste et non par pièce : tronçon ③.
- L'en-tête de `world/WorldView.Recolte.cs` décrit l'ancienne règle, et la vue n'envoie pas encore le fruit cliqué : tronçon ⑥.

**Ce que le joueur perd dès maintenant** : récolter ne rend plus de Vigueur, et la réserve n'est pas encore visible ni mangeable (②, ⑥) ; les espèces « rien » ne se
récoltent plus ; une feuille mangée prend un brin, et se refuse s'il n'y en a plus ; un poivron mangé remplace sa feuille toxique ; carotte, ail, blé et seigle
disparaissent quand on les récolte, par l'automate aussi ; la maîtrise et l'état du sécateur ne changent plus le prix d'une récolte ; l'automate bridé perd ce revenu de Vigueur.

## Tronçon ② — fait le 2026-12-31
**Code** : `sim/reserve.py` (garde, fraîcheur lue et non stockée, `tick_reserve` appelé en fin de tick, gardé par la clé), `sim/actions/reserve_gestes.py`
(`manger_reserve`, `secher`, `extraire_graines`, `porter_au_compost`, par id de lot), `sim/actions/bouchee.py` (goût, faim et note du carnet, partagés avec `manger`,
sortis de `gestes.py`). Tests : `tests/test_reserve.py`. Aucune commande de pont : c'est le ④, les gestes ne sont donc pas encore jouables.
**Pour ③ et ④** : `reserve_gestes.refus(game_state, lot, geste)` dit si un geste est possible, sinon pourquoi, déjà en mots ; son prix est dans `EFFORT[geste]`.
Un lot a un champ de plus, `depuis` : la semaine d'entrée dans son état (`frais`, `qui_seche`, `seche`, `gate`).

**Mesures**
- L'automate, qui cueille sans tenir la réserve jusqu'au ③, laisse 554 lots, dont 550 gâtés [monde full, seed 42, 60 semaines, profil LIBRE, palier 0]. Le critère « moins de
  100 lots » du ④ dépend donc du ③.
- Ce monde full n'a AUCUN bac à compost [même run] : au ③, « sans bac, une impasse » y serait la règle, pas l'exception.
- Le pas hebdomadaire coûte 0,6 ms [554 lots, 100 passes, VM].

**Placeholders à régler au ④**
- `reserve.py` : `SECHAGE_SEMAINES` 3, `GARDE_SECHE` 40, `NOURRIT_SECHE` 0,8, `FRAICHEUR_FIN` 0,5 (valeurs du doc §3.3).
- `reserve_gestes.py` : `EFFORT` 0,5 pour sécher, 0,5 pour les graines, 0,5 pour le compost, par geste et non par pièce ; manger 0.

**Choix faits au code** (à trancher par Nico s'il n'est pas d'accord)
- Une garde de 1 (fraise, framboise, brins) ne laisse que la semaine de la cueillette : au passage de semaine, c'est gâté.
- Sécher remet la fraîcheur à neuf : un fruit fatigué, à 0,5, vaut 0,8 une fois sec. C'est le doc §3.3 à la lettre ; à regarder au ④.
- Un lot se met à sécher en entier, et ne se mange pas pendant ses trois semaines.
- Graines : seulement d'un vrai fruit compté, frais, qui sèche ou séché. Poivron, haricot, blé et seigle n'en donnent pas (le doc ne parle que des fruits).
- Sans bac, on peut quand même prendre les graines : la chair reste sur l'étagère, gâtée, sans graines.
- On peut porter au compost un lot encore bon.
- Les trois notes du carnet suivent la règle des premières fois : elles ne se replient pas, découvrent leur concept et valent une preuve. « Comestibilité » pour la perte et le
  séchage, « lignée » pour la graine. Le joueur ouvre donc la fiche « comestibilité » à sa première récolte perdue, plus seulement à sa première bouchée amère.

**Écarts au kickoff** : aucun sur les décisions. `evenements.py` et `carnet.py` ne sont pas touchés : les trois textes sont dans `sim/premieres_fois.py`, que ces deux-là lisent déjà.
**Attentes de tests changées** : aucune.

**Reliquats et découvertes**
- Epic Arbres : « prendre les graines » est refusé en mots pour les arbres (pommier, cerisier, noyer, noisetier, chêne, hêtre ; figue stérile). Les lots portent déjà leurs graines : lever
  `R_ARBRE` suffira le jour où semer un arbre sera possible.
- Toutes les pièces d'un lot portent les deux mêmes graines (tirées au ①) : ouvrir dix tomates d'un lot donne vingt graines de deux sortes seulement.

**Ce que le joueur perd avec le ②** : rien. Ce qui se gâte n'était encore ni visible ni mangeable.

## Tronçon ③ — fait le 2026-12-31
**Code neuf** : `tools/jardinier_auto/reserve_auto.py` (compost, manger, sécher, graines). Ailleurs, le branchement : `boucle.py` (budget au prix réel, réserve tenue après les
gestes au jardin), `recolte.devis` (le prix, lu par la façade ET par le budget), `executer` rend aussi le nombre de pièces, `chronique.py` et `comptabilite.py` (plante cueillie
entière ≠ morte). Tests : `tests/test_automate_reserve.py`. Aucun C#.
**Pour ④ et ⑥** : une ligne `geste` du journal de l'automate a une clé de plus, `nombre` (null hors récolte et réserve) ; version du pont à monter au ④. La vue ne l'affiche pas encore.
Verbes de réserve au journal : `manger`, `secher`, `graines`, `compost`, tuile « - », sans point. Impasse neuve : `sans_bac`.

**Mesures** [monde full, seed 42, 60 semaines, palier 0]
| | sans bac | un bac ajouté pour la mesure |
|---|---|---|
| LIBRE : lots gâtés sur l'étagère à la fin | 151 [sur 554 ; 550 avant ce tronçon] | 0 |
| LIBRE : lots au plus fort | 554 [même run] | 519 [même run] |
| LIBRE : mis à sécher / portés au compost | 547 / 0 [même run] | 547 / 151 [même run] |
| LIBRE : impasse au journal | 1 fois [même run] | 0 [même run] |
| BRIDE : récoltes / lignes « manger » | 150 / 150 [même run] | 150 / 150 [même run] |
- **Le critère « moins de 100 lots » du ④ n'est pas tenu en LIBRE**, même avec un bac : un lot par pied et par semaine, et le séché se garde 40 semaines. À trancher au ④.
- En BRIDE dans ce monde, il mange tout ce qu'il cueille le jour même [150 pièces en 60 semaines] : ni séchage, ni compost, ni graines. Le circuit complet en BRIDE n'est prouvé que sur
  la tuile d'essai du test. Il ne cueille guère que des brins (basilic, menthe, ortie, thym).
- Prendre les graines n'apparaît pas en monde full [LIBRE et BRIDE, même run] ; prouvé sur la tuile d'essai.
- Paille en double (moisson et `recolter_paille`) : 0 pied sur les 4 qui donnent de la paille [LIBRE, même run]. Le blé et le seigle n'y sont jamais moissonnés. Rien n'empêche le double.
  À côté : ces 4 pieds donnent de la paille 72 fois [même run], sans jamais s'épuiser ; défaut d'avant ce sprint.
- Saison de l'an 2 (`planification.py`) : corrigée, test qui échoue sans la correction. Effet en jeu : aucun, mêmes semis semaine par semaine pour 13 espèces [smoke, 1 seed, objectif poussé en
  an 2, 2 ans d'automate]. La saison ne sert qu'à réarmer un semis raté au MÊME endroit, et la première place libre change presque toujours avant.

**Placeholders à régler au ④** : `reserve_auto.py`, `FAIM_NETTE` 0,5 (il mange à partir de là et s'arrête en dessous), `PART_AVANT_SECHER` 0,5.

**Écarts au kickoff**, aucun sur les décisions
- Les gestes de réserve ne passent pas par le tri commun des plans : ils se décident un par un après la cueillette, sur l'état réel. Un brin cueilli est gâté la semaine suivante, il faut le sécher dans
  le même passage. Ils n'ont donc que la Vigueur qui reste ; un geste impayable attend.
- « Seconde moitié de sa garde » ne suffit pas : avec une garde de 1 semaine, le brin et la fraise n'en ont pas. Règle ajoutée : ce qui sera gâté la semaine prochaine sèche aussi.
- La plante cueillie quitte la chronique sans être une mort ; si c'était la dernière de l'espèce, le registre dit « recolte ».

**Choix faits au code** (à trancher par Nico s'il n'est pas d'accord)
- L'automate ne goûte rien d'amer, même un peu. Un lot amer sèche puis finit au compost.
- L'impasse « pas de bac » se redit seulement si un bac a existé entre-temps.
- « Récolter 5 tomates » compte les pièces : un objectif s'accomplit en moins de gestes dès le palier 2.

**Attentes de tests changées** : `test_automate_visible` et `test_eau_arrosoir` (`executer` rend un couple), `test_chronique` (le faux automate a une liste `cueillies`).
Les bancs d'objectifs n'ont pas eu à changer : au palier 0, une récolte vaut une pièce.

**Découvertes, non corrigées**
- En LIBRE, le solde géant se perd en cours de passage : tout geste qui rend de la Vigueur (`vigueur.gain`, par exemple `tailler`) le ramène au plafond du joueur. 426 tailles y échouent
  [même run, avec bac] ; 0 quand le solde est maintenu [essai de mesure, non gardé]. La réserve s'en protège, les gestes au jardin non.
- La chronique compte encore comme mort (`joueur`) la carotte tirée par le JOUEUR ; le kickoff ne visait que l'automate.

**Ce que le joueur perd avec le ③** : rien n'est débranché. À savoir : un automate BRIDE mange la réserve du joueur, comme prévu au doc §3.5 (« il mange aussi dans la réserve »).

## §REPRISE
Tronçons ①, ② et ③ faits. Prochain : `04_pont_banc.md` (lire d'abord « Mesures » du ③ : le critère des 100 lots).
Prérequis vérifié. Lire `CLAUDE.md`, le doc de conception, ce fichier et le premier kickoff « à faire ».
Après ce sprint : `/conception D137` pour figer le sprint 2.
