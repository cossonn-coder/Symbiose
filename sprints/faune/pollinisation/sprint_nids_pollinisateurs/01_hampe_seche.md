# ① Hampe sèche — l'entité (sprint NIDS POLLINISATEURS, D177)

Lire d'abord : `CLAUDE.md`, `00_etat.md` de ce dossier, `docs/faune/pollinisation/conception_nids_pollinisateurs.md`
§4.1. Moteur seul, pas de C#. Golden **RE-FIGÉ, annoncé** : les tuiles du golden portent des herbacées qui
meurent ; la hampe ajoute ombre légère, litière différée et graines étalées → dérive attendue et **localisée** à
ces trois canaux. Si le golden bouge pour une autre raison, s'arrêter et comprendre.

## Objectif
Une herbacée à tige creuse ou à moelle laisse en mourant une **hampe sèche debout** qui passe l'hiver, puis tombe en
litière à la fin du printemps suivant. C'est le support des cavités (②) et du couvain (② ③).

## À faire
1. **Attributs d'espèce** (pas de flag de comportement) : une description de hampe par espèce porteuse — hauteur
   relative ou absolue, nombre de cavités, semaine de chute (défaut : fin de printemps, ~sem. 22), part des graines
   gardées. Porteuses : `carotte`, `molene`, `armoise`, `chanvre`, `framboisier` (cannes mortes), `bambou`
   (chaume mort/cassé). Valeurs = placeholders commentés « calibrage F5 ». Les autres espèces : aucune hampe.
2. **Entité `Hampe`** dans la couche `fields` (là où vivent `Structure` / litière) — position cm, plot, espèce,
   hauteur, cavités, `couvain: dict[str, float]` (vide au ①, rempli au ②/③), graines gardées, âge. Liste par tuile
   ou sur l'`eco` : **vérifier au code** où les structures et la litière sont tenues et suivre ce patron.
3. **Naissance** :
   - à la mort : `sim/effects/perturbations.deposer_mort` est le point d'entrée UNIQUE de la mort. Y créer la hampe
     pour une espèce porteuse ; la plante, elle, suit son chemin actuel (retrait dans `_tick_skeletons`). Un
     **déracinage** (`appliquer_deracinage`, `sim/actions/gestes.py`) couche la plante : **pas de hampe** (elle gît).
   - au repli d'hiver d'une vivace herbacée dormante (`armoise`) : repère `retenir_hauteur(repli=…)` dans
     `sim/engine/croissance.py` ; **une seule hampe par plante et par hiver** (garde idempotente).
   - bambou : quand un chaume (ramet) meurt. Vérifier au code comment le clonal (`sim/clonal.py`) représente les
     ramets ; s'ils sont des plantes, la mort passe déjà par `deposer_mort`.
4. **Vie et chute** : vieillit chaque semaine ; à sa semaine de chute (ou si elle est trop vieille d'un an) elle
   devient **litière** coriace au plot (`eco.deposer_litiere`, tissu existant le plus proche — vérifier les tissus).
5. **Graines gardées** : là où la fin de cycle dépose les graines à la mort (`sim/engine/mortalite.py`, fin de cycle
   `_tick_senescence_health`, vérifier), retenir la part de l'espèce sur la hampe et la **libérer chaque semaine
   d'hiver** dans la banque de graines (même fonction de dépôt, mêmes origines, déplacement sous le vent si un champ
   vent est lisible — sinon au pied). Zéro RNG : `_hash_noise`.
6. **Lecteurs dosés** :
   - `fields/light.py` : une hampe ombre **faiblement** (constante neuve, bien plus basse que `SILHOUETTE_SECHE`) ;
   - `sim/caches.py` : une hampe **plus haute que `HAUTEUR_PERCHOIR_CM`** est un repère de cache, comme un mort debout.
7. **Pont** : exposer les hampes dans le snapshot (position, espèce, hauteur, `occupee: bool` — faux au ①) pour la
   vue (⑥). Version du pont : +1 patch sur la version COURANTE (`tools/simserver/version.py`) ; mettre à jour les
   suites qui l'attendent (`grep -rl` la version courante dans `tests/`). Le sprint `sprint_interieur_appentis`
   avance en parallèle et bouge aussi cette version : prendre celle qui est sur disque au moment du tronçon.
8. **Tests** : nouveau `tests/test_hampes.py` — mort d'une carotte → hampe ; d'une laitue/autre non porteuse → rien ;
   déracinée → rien ; armoise : une hampe par hiver ; chute → litière à la bonne semaine ; graines libérées en
   plusieurs semaines, total conservé ; ombre d'une hampe < ombre d'un mort debout ; déterminisme (deux runs = mêmes
   hampes).

## Ne PAS faire
- Ne pas réutiliser `stade_mort == "seche"` pour la hampe. Ne pas toucher à la rondelle pollinisateur.
- Pas de NID ni de couvain (②), pas de C#. Ne pas lancer `test_epaisseur_500ans`.

## Vérifier
- `python3 -m tests.test_golden` : nouveau hash, **dérive expliquée** dans `00_etat.md` (quels canaux, quelles tuiles).
- Perf : `tools/profile_tick.py` avant/après, `[VM, n=…]` ; budget ≤ +3 %.
- `tools/compte_ldc.py` sur les fichiers touchés. Mettre à jour `00_etat.md` (§Tronçons + §①).
