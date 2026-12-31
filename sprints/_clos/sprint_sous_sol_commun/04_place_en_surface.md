# 04 — La place se compte en surface (golden re-figé, annoncé)
**But** : une graine lève au pied d'un arbre si elle a de la lumière et de la place. Exigence EX-7 : sous un pommier adulte, au moins 60 % des levées de la terre libre.

## Aujourd'hui, une racine refuse la place à trois endroits
1. **Graines semées** : `sim/succession.py`, `_lever_grains_en_attente` (vers 390), par `root_density`, part des voisines où passe une racine, donnée à `seed_bank.niche_index`.
2. **Herbes sauvages** : `succession`, même calcul (vers 599). Le tapis y freine DÉJÀ la levée : `niche *= (1 − couverture) ** COUVERTURE_GERM_EXP`.
3. **Recrues directes** : `sim/engine/mortalite.py`, `_reproduction`, ensemble `occupied` (256 et 334).

## À faire
1. Graines semées : le troisième facteur de `niche_index` devient `min(1, eco.couverture_sol)` de la parcelle (paramètre `root_density` de `fields/seedbank.py`, `niche_index` ; `tests/bancs/test_climatique.py` l'appelle par position). C'est ce qui a été essayé dix ans (24 à 30 levées sur 60 sous un pommier, contre 1 à 4 [n=3 graines]).
2. Herbes sauvages : ne PAS compter le tapis deux fois. Retirer le frein par les racines (passer 0 à `niche_index`), puis MESURER : ce cas n'a pas été essayé. Le tapis les coupe déjà net à `COUVERTURE_ADVENTICE_SEUIL` (0,5). Si le jardin compte plus de 25 % de plantes de plus à cinq ans,
   recaler `GERM_PRESSION_FERALE` pour revenir à ±10 %, et le dire dans le carnet. Pas de nouveau refus caché.
3. Recrues directes : une parcelle est prise si une tige y est, ou si `couverture_sol` atteint `COUVERTURE_SATURATION` (0,85, `sim/clonal.py`). Une seule source pour ce seuil.
4. Renommer ce qui parle de racines et n'en compte plus (`root_density`, `occupied`), avec ses commentaires. `occupied_roots` n'a plus de lecteur : il disparaît, avec son paramètre. Garder l'ancien code en commentaire pour mémoire, comme ailleurs dans ces fichiers.
La couronne d'un arbre ne compte JAMAIS comme une place prise : elle fait de l'ombre, `lumiere` s'en charge.

## Golden
Il BOUGE (levées). Re-figeage annoncé, écart expliqué par les levées en plus.

## Preuve
- Test neuf : plantain sous un pommier adulte contre terre libre, trois graines, seuil d'EX-7 ; sous un tapis dense, presque rien ne lève.
- `test_levee_graines`, `test_competition`, `test_flore_spontanee`, `test_grain_sauvage`, `test_chute_seme` verts ou écart expliqué.
- Cinq ans, trois graines, contre le début du sprint : tick entre −5 et +8 %, arbres du même ordre. Au-delà de +10 % de tick : le signaler, ne pas l'accepter en silence.
