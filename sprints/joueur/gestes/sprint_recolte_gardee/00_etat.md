# Sprint RÉCOLTE GARDÉE (D137) — carnet de conception

**Phase A : dialogue. RIEN N'EST FIGÉ, aucun kickoff.** Ouvert le 2026-12-22 (`/conception D137`). Nom provisoire.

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
~0 : un pas hebdo sur les lots de la réserve, hors boucle des plantes. Golden `bce813af…` intact visé.

## §REPRISE
Lire `CLAUDE.md`, ce fichier, D137. **D137 EN PAUSE, en attente de D192** (Vigueur). Prochaine étape :
`/conception D192` (coût par fruit, valeur d'un panier en travail, ce que manger rend), puis revenir finir D137 : paliers de
fruits par clic, valeurs du troc, étagères, automate et quêtes, taille des sprints, kickoffs. À confirmer au retour : table des
spécialités, chantier faisable seul.
