# Sprint RÉCOLTE GARDÉE (D137, 1/3) — état et carnet de conception

**CONCEPTION FIGÉE le 2026-12-22 (accord de Nico).** Doc qui fait foi : `docs/joueur/gestes/conception_recolte_gardee.md`.
**Prérequis : `sprint_economie_vigueur` (D192), clos côté code le 2026-12-23.** Golden `5c8dec87…` INCHANGÉ à chaque tronçon (le doc cite encore `bce813af…`, périmé).
**Kickoffs relus au code le 2026-12-31** : voir « Relecture du 2026-12-31 ».

| Tronçon | Kickoff | État |
|---|---|---|
| ① prendre pour de vrai | `01_prendre.md` | FAIT le 2026-12-31, golden `5c8dec87…` inchangé |
| ② la réserve vit | `02_reserve.md` | FAIT le 2026-12-31, golden `5c8dec87…` inchangé |
| ③ l'automate sait faire | `03_automate.md` | FAIT le 2026-12-31, golden `5c8dec87…` inchangé |
| ④ pont, banc, calibrage | `04_pont_banc.md` | FAIT le 2026-12-31, golden `5c8dec87…` inchangé, pont 0.6.71 |
| ⑤ étagères en splats | `05_etageres_splats.md` | FAIT le 2027-01-01, images seulement, aucun code du jeu |
| ⑥ vue Godot, F5 | `06_vue_f5.md` | FAIT côté code le 2027-01-01, golden `5c8dec87…` inchangé, pont 0.6.71 inchangé, F5 attendu |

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

## Tronçon ④ — fait le 2026-12-31
**Code neuf** : `tools/simserver/reserve_pont.py` (contenants, commande `reserve`), `tools/banc_recolte.py` (mesure), `bancs/recolte_gardee.py` (banc F5), `tests/test_reserve_pont.py`.
Branchements : `serialize.py` [394 lignes de code pur], `server.py`, `taille_pont.py` (`brins_pris`), `recolte_pont.py` (places, niveaux), `verif_pont_identique.py` (option `--sans`). Aucun C# : la liste des
bancs vient du serveur, et la version du pont n'est écrite qu'en Python.

### Contrat du pont 0.6.71, pour ⑤ et ⑥
`snapshot.player.reserve` : liste de **contenants**, `[]` sans récolte. Un contenant réunit les lots de même espèce et de même état ; ordre fixe, par espèce puis par état.
```json
{"id": 2, "espece": "AppleTree", "organe": "fruit", "etat": "frais", "niveau": "plein",
 "texte": "un plein panier de pommes, en pleine fraîcheur",
 "verbes": ["manger", "secher", "compost"],
 "refus": {"graines": "une graine d'arbre : tu ne sais pas encore la semer"}}
```
| Clé | Valeurs |
|---|---|
| `id` | le lot du contenant qui se gâtera le premier. À renvoyer tel quel. Il CHANGE quand ce lot est fini : relire le snapshot, ne pas le garder comme identité (l'identité stable est `espece` + `etat`) |
| `espece` | nom de classe, comme `plants[].species` : la vue y retrouve la teinte |
| `organe` | `fruit`, `brin`, `pied`, `moisson` |
| `etat` | `frais`, `avance` (la fraîcheur baisse), `qui_seche`, `seche`, `gate` |
| `niveau` | `peu` (moins de 7 pièces), `moyen` (7 à 15), `plein` (16 et plus) ; même table que les mots |
| `texte` | phrase entière, quantité comprise ; à afficher telle quelle |
| `verbes` / `refus` | les gestes possibles / pour les autres, pourquoi, en mots. La fatigue n'y est pas : elle se dit à la réponse |

Commande `{"cmd": "reserve", "verbe": "manger"|"secher"|"graines"|"compost", "lot": 2, "delta": true}` → `{ok, result: {applied, message, vigueur, vigueur_max, en_main}, snapshot}`, comme `saisir_outil`.
Lot parti : `applied: false` et son message. Verbe inconnu ou lot non entier : `ok: false`.

Brins : `player.places_de_brin` = `{"Basil": 8, "Thyme": 10, …}`, constant. Sur la plante, `"brins_pris": [2, 5]` = numéros des places vides (0 à total − 1), clé ABSENTE si aucune ; une place repoussée en sort.
Cueillir : `recolter` avec `target.fruit` (index dans `plants[].fruits`) ou `target.brin` (numéro de place) ; sans visée, le premier organe mûr. `manger` accepte les deux aussi.
Automate : verbes de réserve au journal, `nombre` de pièces (voir ③).

### Valeurs retenues, et ce qui les prouve
Mesures : `python3 -m tools.banc_recolte` [monde full, seeds 42 et 7, 52 semaines dès la semaine 10, bac ajouté, palier 0]. Le jardinier type cueille tout le jardin et ne fait rien d'autre : cas le plus favorable.
| Nombre | Avant → retenu | Preuve et limite |
|---|---|---|
| `EFFORT_PIED` | 0,5 → 0,15 | carotte à 0,5 : 1 sur 3 mangée à perte ; à 0,15 : 0 [3 carottes seed 42, 1 carotte et 1 ail seed 7] |
| `EFFORT_MOISSON` | 1 → 0,3 | seigle : nourrit 0,85 pour 1 d'effort ; à 0,3 il rend 0,65 à 0,81 [1 pied, seed 42] |
| effort haricot | 0,03 → 0,02 | bouchées à perte 40 % → 0 % [60 gousses, seed 42], mais 50 % → 50 % [24 gousses, seed 7] |
| myrtille, nourrit | 0,1 → 0,15 | calcul seul, comme la framboise ; en jeu elle reste à perte, voir critères |
| sécher, graines, compost | 0,5 → 0,2 | à 0,5, sécher un seul brin (0,17 à 0,46 frais, × 0,8) coûtait plus qu'il ne rend [2 seeds] ; à 0,2 le thym reste juste en dessous |
| `EFFORT_BRIN` 0,05, poivron 0,15 et 1,2, grains 3, carotte 2, ail 1 | gardés | rendent plus que l'effort en moyenne [2 seeds ; ail et blé : 1 pièce] |
| gardes, `SECHAGE_SEMAINES` 3, `GARDE_SECHE` 40, `NOURRIT_SECHE` 0,8, `FRAICHEUR_FIN` 0,5 | gardés | les parties passent l'hiver [2 seeds] ; aucune autre valeur essayée |
| `FAIM_NETTE` 0,5, `PART_AVANT_SECHER` 0,5 | gardés | rien ne se gâte chez qui sèche ni chez l'automate [2 seeds] ; aucune autre valeur essayée |
| `PAR_CLIC` | gardé, PAS réglé | c'est un nombre de clics : au F5 |

Pourquoi un effort 3 fois plus petit que la valeur ne suffit pas : la terre du jardin ne laisse à un organe qu'un quart de sa fiche (`qi_local` 0,11 à 0,37, souvent 0,25 [semaine 26, 2 seeds, 8 espèces]).
Les 11 fiches de fruits de D192 ne sont pas touchées.

| Un an [même banc] | cueillies | mangées | gâtées | séchées | travail cueillette + étagère | Vigueur rendue | lots max |
|---|---|---|---|---|---|---|---|
| cueille ce qu'il mange, 42 / 7 | 1079 / 883 | 1079 / 883 | 0 | 0 | 64 + 0 / 51 + 0 | 335 / 313 | 0 |
| cueille tout, 42 / 7 | 4544 / 2754 | 2057 / 1374 | 2487 / 1380 | 0 | 207 + 0 / 130 + 0 | 432 / 322 | 68 / 63 |
| cueille tout et sèche, 42 / 7 | 4544 / 2754 | 4047 / 2754 | 0 | 2714 / 1428 | 207 + 13 / 130 + 10 | 525 / 520 | 49 / 44 |
| automate LIBRE, 42 / 7 | 540 / 386 | 0 | 0 | 532 / 378 | 24 + 111 / 17 + 80, offerts | 0 | 519 / 363 |
| automate BRIDE, 42 / 7 | 144 / 66 | 144 / 63 | 0 | 0 / 3 | 7 + 0 / 3 + 1 | 50 / 20 | 0 / 3 |

### Critères
1. *Manger rend plus que l'effort, pour chaque organe* : tenu en moyenne pour fruit, brin, pied et moisson [2 seeds]. **Non tenu pour la myrtille**, toujours à perte [40 à 120 baies, 2 seeds] : son unique pied est dans une terre
   qui ne lui convient pas (`qi_local` 0,04, pH 5,7 [2 seeds]). C'est la terre qui répond ; fiche non gonflée. À perte aussi par moments : poivron 9 à 12 %, haricot et noisette en fin de repas ou sur un pied faible.
2. *Cueillir tout sans sécher en perd plus de la moitié* : tenu de justesse en pièces, 55 % et 50,1 % [seeds 42 et 7]. **Non tenu en nourriture** : 41 % et 46 % [mêmes parties], car il mange d'abord ce qui presse.
3. *Sécher permet de manger tout l'hiver* : tenu, 13 semaines sur 13 [2 seeds]. Sans sécher : 12 et 3 sur 13 [seeds 42 et 7] ; pommes et noix suffisent donc certaines années.
4. *Moins de 100 lots* : tenu pour le joueur (68 au plus) et l'automate BRIDE (3). **Non tenu en LIBRE** : 519 et 363 [seeds 42 et 7].

### Le critère des 100 lots
Fondre deux lots changerait leur définition (doc §3.3) : ils diffèrent par le pied ou la semaine, donc par l'âge, la valeur, le goût, les graines. Non fait. Le pont regroupe pour la vue : **28 contenants au plus** [LIBRE, seed 7 ;
27 seed 42], 22 chez un joueur qui cueille tout [seed 42]. Coût des 519 lots [LIBRE, seed 42, VM] : bloc du pont 7,4 ko sur 429 ko de snapshot delta (106 ko si chaque lot partait) ; 1,1 ms par snapshot sur une semaine de 626 ms ;
151 ko en JSON pour une future sauvegarde [estimation : le jeu ne sauvegarde pas encore].
**Question pour Nico** : garder un lot par pied et par semaine, et compter le critère en contenants vus (28 au plus) ? Conseil : oui, cela ne coûte presque rien et garde l'âge et les graines de chacun.

### Vérifications
- Snapshot sans geste identique à celui d'avant, hors `reserve` et `places_de_brin` [monde full, seed 42, 8 semaines, delta et complet].
- Banc F5 `recolte_gardee` : 7 pieds prêts (pommier, fraisier, tomate, basilic, lavande, carotte, blé), bac, appentis posé, réserve de 5 contenants (dont cerises gâtées, thym sec). Semaine 13, sans semaine d'avance.

### Choix faits au code (à trancher par Nico s'il n'est pas d'accord)
- « Sécher » et « porter au compost » agissent sur tout le contenant, chaque lot à son prix (0,2) ; si la force manque, on fait ce qu'on peut et on le dit. « Manger » et « graines » prennent une pièce.
- `avance` et `frais` font deux contenants côte à côte.

### Écarts au kickoff
- Le total des places de brin est dans une table par espèce, pas sur la plante : sinon la vue l'ignorerait au premier clic, quand la clé est encore absente.
- La quantité est dans `texte`, pas dans une clé à part ; `refus` ajouté, pour dire « pas de bac » et « graines vides » (doc §3.3).

**Attentes de tests changées** : la version, dans les cinq tests qui la recopient ; `test_automate_reserve` écrivait en dur le prix d'un compost et d'un séchage
(0,5 chacun), il le lit maintenant dans `EFFORT`.

**Pour ⑥** : la recette F5, point 8 (« les étagères se remplissent »), ne marche pas avec l'automate BRIDE : au banc il mange tout, étagères vides en 2 semaines [1 partie, 12 semaines]. La jouer en LIBRE.
Les fruits mûrs du banc tombent après 3 semaines : cueillir d'abord.

**Ce que le joueur perd avec le ④** : rien.

## Tronçon ⑤ — fait le 2027-01-01
**Recettes neuves** (`tools/splat/recettes/`) : `interieur_appentis_etageres.js` (tablettes, perche, table des places), `interieur_appentis_recolte.js` (fabrique) et ses 7 familles
`interieur_appentis_recolte_<famille>.js`, formes dans `interieur_recolte_{formes,contenants,bottes}.js`. Planche : `node tools/splat/controle_perspective_recolte.js DOSSIER`.
Images dans `assets/splats/interieur/`. Le décor et les autres objets de la pièce ne sont pas recuits. Planches jugées : `planche/recolte_familles.png`, `planche/recolte_piece.png` (×4 = l'écran).

### Pour ⑥ : noms, places, règle
| Famille (`interieur_appentis_recolte_…`) | Espèces (`notes.especes`) | Places | États |
|---|---|---|---|
| `cageot` | AppleTree, Tomato, Fig, Pepper | `tablette` | les cinq |
| `panier` | Strawberry, Raspberry, CherryTree, Vaccinium | `tablette` | les cinq |
| `caisse` | Carrot, Zucchini, Bean | `tablette` | les cinq |
| `sac_noix` | WalnutTree, HazelTree, OakTree, BeechTree | `tablette` | frais, avance, gate |
| `sac_grain` | Wheat, Rye | `tablette` | frais, avance, gate |
| `tresse` | Garlic | `perche` | frais, avance, gate |
| `botte` | `*` : toute autre espèce | `perche` | les cinq |

- **Famille par `espece`, pas par `organe`** : haricot, poivron et myrtille sont des `brin` au pont, mais se posent.
- **Pose** = `<etat>_<niveau>_z<zone>`, états et niveaux du pont mot pour mot. Zone = l'indice de `notes.zones_x_px` le plus proche du x de la place.
- **Places** : `notes.places_px.tablette` (19) et `.perche` (20) du manifeste `interieur_appentis_etageres`, dans l'ordre de remplissage. Une place = où tombe l'attache.
  `PlacesPiece.Poser` part de `ancre_px` de la pose : `decal` = place − `ancre_px`. Le contour s'écarte alors d'un pixel d'art au plus [5 formes pleines, 3 places extrêmes].
- **Ordre du peintre** : mur, gauche, droite, toit, sol, billot → `etageres` (pose unique) → récoltes → osier, fagots, broyeur, hache, feuilles, bois mêlé → cadre.
- **Couches à teindre**, absentes de `PlacesPiece` : `tablette`, `ombre` (étagères) ; `toile`, `linge`, `fruit` (= le fruit ou la feuille), `chair`, `fleur`, `queue`, `tige`, `tache`, `moisi`, `mouche`.
  Couleurs de départ par espèce et par état dans `controle_perspective_recolte.js` (`ESPECES`, `ETAT`, `teintes`) : ce sont elles qu'on voit sur les planches. Pour un aromate sans fleur, `fleur` = un vert plus clair.
- `InterieurSplats.Charger` recopie toute l'image à chaque pièce (`img.GetData()` dans la boucle) : sans effet jusqu'ici, à sortir de la boucle avec ces planches de 135 à 360 pièces.

### Place pour tous, et regroupement
Il en faut au plus 18 à la perche et 15 sur les tablettes [monde full, LIBRE, seeds 42 et 7, 52 semaines] ; il y en a 20 et 19. Chez un joueur qui cueille tout : 13 et 15 au plus [2 seeds, mêmes semaines, borne haute pour les tablettes].
**Règle au-delà** (celle de la pile de fagots) : on remplit dans l'ordre du pont ; la dernière place montre son contenant, et sa bulle ajoute « — rangés derrière — » avec le `texte` des suivants.
Ses verbes sont ceux du contenant montré ; quand il part, le suivant prend sa place. Un gâté qui serait caché passe devant : il prend la dernière place.

### Comment un état se reconnaît
frais : pièces pleines · avance : quelques taches, un moucheron · qui_seche : fruits ouverts sur une claie penchée, botte resserrée · seche : rondelles ratatinées et linge blanc ; botte nouée dans un linge ·
gate : tas affaissé, taches, moisi pâle, moucherons.

### Jugement des planches, sans complaisance
- Se lisent bien : les familles, les trois niveaux, la claie, le linge du séché, le gâté des paniers, des caisses et de l'ail.
- Faible : `frais` et `avance` se ressemblent, surtout à `peu` ; c'est la bulle qui tranche.
- Faible : noix, noisettes, glands et faînes ont le même sac, seule la teinte change ; idem pour les feuilles entre elles. Conséquence de « par famille, pas par espèce ».
- Moyen : une botte `peu` qui sèche est très mince ; un cageot gâté et plein garde beaucoup de couleur, le moisi et les mouches font la différence.
- Les moucherons sont fixes ; les épis d'un sac de grain plein posé sur la tablette basse passent devant la tablette haute.

### Vérifications
Deux cuissons complètes donnent les mêmes octets, 16 fichiers sur 16 [8 recettes, même machine]. Aucun Python ni C# touché : golden non concerné, non relancé.

### Écarts au kickoff
- Une famille de plus que prévu pour l'ail (`tresse`), et le sac en deux : une botte de feuilles ne disait pas l'ail, des noix ne disaient pas le blé. Courgette et haricot vont en caisse, avec ce qui est long.
- Images cuites en trois zones et non à chaque place (« un objet n'a la bonne image qu'à SA place ») : l'écart est mesuré ci-dessus.
- La tablette haute est coupée derrière la tête de l'osier, qui la traverserait.

**Ce que le joueur perd avec le ⑤** : rien. Rien n'est encore visible en jeu avant le ⑥.

## Tronçon ⑥ — fait côté code le 2027-01-01
**Code** (vue seule, aucun Python touché)
- Cueillir : `world/WorldView.Recolte.cs` (ce que le clic désigne), `visuals/PlantRenderer.FruitsSuivis.cs` (quel fruit dessiné est parti), `visuals/PlantRenderer.Brins.cs` (quel brin, quelle place du moteur) ; un branchement dans chaque port.
- Étagères : `world/PlacesReserve.cs` (famille, place, bulle, menu), `world/TeintesReserve.cs` (couleurs). Identité d'un contenant = `espece` + `etat`, l'`id` changeant.
- Automate : `world/PhrasesReserve.cs`, lu par l'onglet (`AutomateContent.cs`).
- Bancs : `tools/capture_vm.sh --recolte ESPECES|tout` (`WorldView.BancRecolte.cs`), et trois réserves forgées plus les quatre verbes joués pour de vrai dans `--interieur appentis` (`WorldView.BancReserve.cs`).

**Ce qu'un clic de récolte désigne, dans l'ordre** : le fruit dessiné sous la souris (mûr d'abord) ; sinon, sur une plante qui a un fruit mûr, « visez un fruit mûr, pas la plante » ; sinon le brin dessiné sous la souris ; sinon le pied.
Le moteur répond pour tout le reste. « Manger » vise de la même façon.

### Mesures
- Fruits : pommier, tomate, fraisier, courgette, framboisier : le fruit cliqué part, aucun autre ne bouge [1 pied par espèce, 1 ou 2 clics]. Cerisier, figuier : non essayés (pas de fruit mûr aux bancs).
- Brins : la place cliquée se vide pour les 16 espèces à brins [1 pied, 1 clic chacune, banc `planche_especes`]. Basilic et lavande cueillis jusqu'au bout : tiges nues, puis « déjà cueilli, laisse-lui le temps de repousser ».
- Carotte et blé : le pied est parti [1 pied].
- Pièce : 37/37, 27/27 et 28/28 objets répondent au clic [réserves forgées]. Les quatre verbes passent par le vrai moteur et leur message s'affiche en entier.
- Automate : le panier joue sur la plante et l'onglet parle français [2 captures, LIBRE]. En turbo, des icônes sautent : six au plus à la fois.
- **La repousse n'a pas été vue en capture** : le dessin suit `brins_pris`, que les tests du moteur couvrent. À regarder au F5 (point 3).

**Rouge d'avant ce tronçon, non traité** : banc de la pièce, « réel broyeur : geste armé (aucun geste ouvert) », identique avant et après [monde full, 2 semaines].
Sur `recolte_gardee`, « dehors : ÉCHEC » est normal : ce banc n'a pas d'outil.

### Captures jugées (`planche/vue_*.png`)
- `vue_pommier_avant_apres` : les pommes cliquées manquent, les autres n'ont pas bougé. Bon, mais discret sur un arbre qui en porte 160 [banc].
- `vue_basilic_avant_apres` : la branche du bas est partie. Net.
- `vue_brins_avant_apres` : lavande, bourrache, pissenlit, mâche : net. Achillée : plateau coupé d'un côté, lisible. Haricot : faible.
- `vue_etageres`, `vue_etageres_debordent`, `vue_lot_gate_menu` : sortes et états lisibles ; la bulle couvre en partie l'étagère basse. Les textes en anglais sont ceux de la réserve forgée du banc, pas du jeu.
- `vue_automate` : le panier cache la plante pendant qu'il joue.

### Brins : où le dessin ne peut pas suivre un pour un
Quand le port dessine moins d'unités que le moteur n'a de places, une unité porte plusieurs places et diminue à chaque prise ; elle disparaît à la dernière.
- Concernés : basilic jeune, menthe, ortie, achillée, haricot, myrtille, parfois moutarde. **Un seul brin pris ne se voit presque pas sur la myrtille, le haricot et la menthe.**
- Thym : la touffe perd ses rameaux par secteur, le dôme sombre reste. Rosettes (pissenlit, mâche, plantain) : plus de feuilles que de places, un brin emporte 2 ou 3 feuilles. Lavande : certains brins emportent 2 épis.
- Aucun organe dessiné (haricot ou poivron hors saison) : pas de brin à viser, le moteur prend le premier.

### Écarts au kickoff
- La maîtrise fait prendre plusieurs pièces d'un clic (« quelques pommes ») : partent le fruit cliqué et ses plus proches voisins. Pour les brins, le moteur choisit les suivants.
- Un arbre de plus de 500 fruits n'en dessine qu'une part : un fruit caché peut apparaître quand un autre part.
- Le pont ne dit pas QUEL fruit est pris, seulement combien il en reste. La vue s'en souvient ; en rouvrant la partie, le nombre est juste mais pas la place. Quand l'automate cueille, le nombre baisse, sans choix du fruit.
- Une pièce de tête n'est cuite qu'à une ou deux tailles : une tête entamée est coupée d'un côté, pas réduite.
- L'onglet de l'automate ne reçoit que les 60 dernières lignes : en monde full, ses récoltes peuvent en sortir avant d'être montrées, icône comprise. Limite d'avant ce sprint.

### À trancher par Nico (choix faits par Claude)
- Poivron : 4 fruits dessinés au lieu de 8, pour qu'un fruit dessiné = un fruit à prendre.
- « visez un fruit mûr, pas la plante » : seule phrase de refus écrite par la vue, gardée.
- Menu d'un contenant : mots et ordre des verbes ; seuls les verbes du pont y sont, avec ses refus.
- Étagères pleines : la dernière place dit « — rangés derrière — » ; un lot gâté y passe devant.
- Phrases de l'automate : on compte des « pièces », pour ne jamais accorder un nom de plante.

### Ce que le joueur perd
- Le poivron montre deux fois moins de fruits. Rien d'autre : devoir viser un fruit mûr plutôt que le pied était déjà la règle.

### Recette F5
Les fruits mûrs du banc tombent après 3 semaines : cueillir d'abord.
1. **Dans les Paramètres, couper « Vigueur infinie (test) »**, puis ouvrir le banc `recolte_gardee`.
2. Cliquer une pomme mûre : elle quitte l'arbre. La même ne se cueille pas deux fois.
3. Cliquer une branche de basilic : celle-là disparaît, pas les autres. Elle repousse en quelques semaines.
4. Cueillir une carotte, puis du blé : la plante est partie.
5. Ouvrir l'appentis : tout est sur les étagères, chaque sorte se reconnaît.
6. Manger une pièce, en faire sécher un lot, prendre les graines d'une tomate, porter le lot gâté au compost.
7. Laisser passer quelques semaines : les fraises se gâtent avant les pommes, cela se voit sans lire.
8. Rouvrir le banc, allumer l'automate (touche A) **en LIBRE, son réglage de départ** (en BRIDE il mange tout et les étagères se vident), et laisser passer une saison : les lots gâtés partent au compost tout de suite,
   il paille d'abord, puis cueille, et les étagères se remplissent. Première récolte vers la 9e semaine [1 partie, seed 42].

## §REPRISE
**Sprint CLOS côté code le 2027-01-01**, journal 272, reliquats en D219. Attend l'essai en jeu de Nico (« Recette F5 » ci-dessus) et ses choix « à trancher ».
Ensuite : `/conception D137` pour figer le troc du village.
