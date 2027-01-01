# 02 — Les graines en réserve vieillissent (DEC-13, DEC-21 ; EX-16, EX-17)
Lire `00_etat.md`, la conception, et DEC-21 dans `epic_outils/dossiers/06_memoire.md` (durées et sources).

## Le code d'aujourd'hui
- `sim/seeds.py` : `Seed` (espèce, gènes, expression, F), `PlayerSeedBank.lots`. `take` prend la plus ancienne : c'est voulu, à garder.
- Entrées : `magazine.py`, `quetes.py`, `engine/passe_vivant.py` (récolte), `actions/reserve_gestes.py`, `simserver/commands.py` (ouverture), et les bancs.
- Sorties : `actions/gestes.py` (`planter`), `simserver/actions.py`, `simserver/conteneurs_route.py`, `jardinier_auto/operateurs.py`.
- Levée : `_lever_grains_en_attente` (`sim/succession.py`), `niche = eco.seed_bank.niche_index(…)`, puis tolérance à l'ombre et pH.

## À faire
1. **Durée** : attribut de classe `conservation_ans` sur `PlantBase`, 4 par défaut ; valeurs de DEC-21, chacune avec sa source en commentaire, ou « supposé » pour celles qui n'en ont pas. Ail : 1. Arbres : pas de vieillissement (`None`), laissé à l'epic Arbres. Vérifier que des graines d'arbres n'entrent pas en nombre dans la banque ; si oui, la mémoire n'est pas bornée : le mesurer et le dire.
2. **Âge** : `Seed.semaine`, semaine d'entrée en banque. Des appelants ne la connaissent pas : une graine sans date la reçoit au passage suivant. Écrite par `to_dict` et relue par `from_dict`, absente des vieilles sauvegardes.
3. **Passage** : une fois par semaine, hors des tuiles, seulement si une banque existe. Module neuf. Force = 1 jusqu'à D ans, puis `1 − (âge − D) / D`, 0 à 2 × D : la graine quitte la banque. Ne pas reparcourir toute la banque chaque semaine : les lots sont rangés du plus vieux au plus jeune, on s'arrête à la première graine encore forte. Vérifier que `reserve_gestes` et l'option d'ouverture gardent cet ordre.
4. **Force à la levée** : calculée au moment de planter, portée par `GrainEnAttente` (défaut 1,0), multipliée à `niche`. Une graine plantée ne vieillit plus. Les grains sauvages n'ont pas de force : 1,0. Pots et godets (`conteneurs_route`) : même règle, trouver leur levée ; sans levée à freiner, le dire.
5. **Carnet** : quand la première graine d'une espèce dépasse D, une note dans le carnet du joueur, qui nomme l'espèce, sans chiffre, avec une forme descriptive et une interprétative (patron des autres événements, `sim/carnet.py`). Une seule tant que l'espèce garde des graines faibles. Exemple de ton : « Mes graines de tomate ont quelques années. Elles lèveront moins bien si j'attends encore. » Rien à la perte elle-même : le joueur a été prévenu des années avant.
6. **Option d'ouverture** `vieillir_graines` (années, entier) dans `cmd_init` : toutes les graines de la banque prennent cet âge. Un outil d'essai, décrit dans `version.py`, comme `sans_abri`. Mal écrit : `ok: false`.
7. **Pont** : le snapshot dit, par espèce, combien de graines sont faibles (nombre à côté du compte existant, `serialize.py` vers la ligne 576), sans changer les clés présentes. Numéro de version du pont.

## Critères
Golden inchangé. EX-16 et EX-17. Un test interne : tomate à 0, 7, 11 et 14 ans ; ordre de prise ; aller-retour de sauvegarde ; une seule note. Banque de 20000 graines : le passage coûte moins de 0,1 ms par semaine en moyenne.
Ne pas toucher à la péremption des grains sauvages (`perime_a`).
