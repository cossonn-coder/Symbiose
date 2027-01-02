# 02 — Les graines en réserve vieillissent (DEC-13, DEC-21 ; EX-16, EX-17)
Lire `00_etat.md`, la conception, et DEC-21 dans `epic_outils/dossiers/06_memoire.md` (durées et sources).

## Pour le joueur (DEC-13, DEC-21, voulu par Nico)
- **Il perd** : une graine gardée ne dure plus toujours. Elle faiblit après D ans et disparaît à 2 × D, y compris l'unique graine de départ d'une espèce jamais semée (au plus tôt : ail 2 ans, violette 4 ans).
- **Il gagne** : une raison de ressemer, et le carnet qui prévient D ans avant la perte.

## Le code d'aujourd'hui
- `sim/seeds.py` : `Seed` (espèce, gènes, expression, F), `PlayerSeedBank.lots`. `take` prend la plus ancienne : c'est voulu, à garder.
- Entrées, toutes par `bank.add` : `sim/magazine.py`, `sim/quetes.py`, `engine/passe_vivant.py` (récolte), `actions/reserve_gestes.py`, `simserver/commands.py` (ouverture), et les bancs.
- Sorties, deux appels à `take` : `actions/gestes.py` (`planter`) et `simserver/conteneurs_route.py` (semer en pot). `simserver/actions.py`, `jardinier_auto/operateurs.py`, `objectifs.py` et `reserve_auto.py` ne font que compter.
- Levée : `_lever_grains_en_attente` (`sim/succession.py`), `niche = eco.seed_bank.niche_index(…)`, puis tolérance à l'ombre et pH.

## À faire
1. **Durée** : attribut de classe `conservation_ans` sur `PlantBase`, 4 par défaut ; valeurs de DEC-21, chacune avec sa source en commentaire, ou « supposé » pour celles qui n'en ont pas. Ail : 1. Arbres : pas de vieillissement (`None`), laissé à l'epic Arbres. Elles n'entrent pas à l'automne (`passe_vivant.py` ne connaît que `PLANT_CATALOGUE`), seulement fruit par fruit, par le geste « Prendre les graines » (`extraire_graines`) ; l'automate ne le fait que si la banque n'en a plus. Vérifier le nombre à l'an 20 (tronçon 04).
2. **Âge** : `Seed.semaine`, semaine d'entrée en banque. Des appelants ne la connaissent pas : une graine sans date (`None`) la reçoit au passage suivant. Ces graines sont en FIN de lot (`add` ajoute au bout) : les dater en remontant depuis la fin, jusqu'à la première déjà datée. Le parcours du point 3, qui part du début et s'arrête tôt, ne les verrait jamais. Écrite par `to_dict` et relue par `from_dict`, absente des vieilles sauvegardes.
3. **Passage** : une fois par semaine, hors du tick, seulement si une banque existe. Règle dans un module neuf de `sim/`, appelée par `cmd_step_week` (`simserver/commands.py`) après `tick_semaine`, à côté de `noter_fanaisons` et avant `J.consigner`, sinon la note du carnet se perd quand le log est vidé. La semaine jouée est `week - 1`. Force = 1 jusqu'à D ans, puis `1 − (âge − D) / D`, 0 à 2 × D : la graine quitte la banque. Ne pas reparcourir toute la banque chaque semaine : les lots sont rangés du plus vieux au plus jeune, on s'arrête à la première graine encore forte. `reserve_gestes` garde cet ordre : il crée des graines neuves, datées de leur entrée en banque.
4. **Force à la levée** : calculée au moment de planter, portée par `GrainEnAttente` (défaut 1,0), multipliée à `niche`. Une graine plantée ne vieillit plus. Les grains sauvages n'ont pas de force : 1,0. Pots et godets (`conteneurs_route.py`, `planter_dans`) : la plante y naît aussitôt, il n'y a pas de levée à freiner. Une graine faible y lève donc comme une neuve : ne pas inventer de règle, l'écrire dans `00_etat.md` et dans le rapport.
5. **Carnet** : quand la première graine d'une espèce dépasse D, une note dans le carnet du joueur, qui nomme l'espèce, sans chiffre, avec une forme descriptive et une interprétative (patron : `sim/premieres_fois.py`, `evenements.py`, `carnet.py` ; mais par espèce, et non une fois par joueur). L'interprétative demande un concept qui existe dans l'encyclopédie. Une seule tant que l'espèce garde des graines faibles. Exemple de ton : « Mes graines de tomate ont quelques années. Elles lèveront moins bien si j'attends encore. » Rien à la perte elle-même : le joueur a été prévenu des années avant.
6. **Option d'ouverture** `vieillir_graines` (années, entier) dans `cmd_init`, lue et refusée au même endroit que `sans_abri` (attention : en Python `True` est un entier, le refuser ; négatif aussi) : toutes les graines de la banque prennent cet âge. Un outil d'essai, décrit dans `version.py`, comme `sans_abri`. Mal écrit : `ok: false`.
7. **Pont** : le snapshot dit, par espèce, combien de graines sont faibles (nombre à côté du compte existant, `serialize.py` vers la ligne 576), sans changer les clés présentes. Numéro de version du pont.

## Critères
Golden et seconde référence inchangés (le grain planté porte 1,0 par défaut ; la seconde référence a une banque, mais rien n'y est semé par le joueur). EX-16 et EX-17. Un test interne : tomate à 0, 7, 11 et 14 ans ; ordre de prise ; graine sans date ajoutée derrière des graines datées ; aller-retour de sauvegarde ; une seule note. Banque de 20000 graines : le passage coûte moins de 0,1 ms par semaine en moyenne.
Ne pas toucher à la péremption des grains sauvages (`perime_a`).
