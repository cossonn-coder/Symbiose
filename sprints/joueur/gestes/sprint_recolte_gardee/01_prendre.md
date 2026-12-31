# ① Prendre pour de vrai — fiches, coût, lots (moteur)

## Objectif
Doc §3.1, §3.2 et la création des lots du §3.3. `recolter` retire ce qu'il prend, coûte selon le nombre, ne rend plus de Vigueur.

## Existant vérifié
- `sim/actions/gestes.py` `recolter(game_state, player, plant, eco)` → ratio ; coût fixe 5, gain 15 × maturité, résidu par `add_necromass`, puis `cueillir`
  (trèfle, `sim/quatre_feuilles.py`). `manger` ciblé sait retirer 1 fruit d'une cohorte : même chemin à réutiliser.
- `Fruit` (`plants/base/stades.py`) : `maturite` (mûr ≥ 1), `masse` de litière, `nombre`. Une espèce `fruitier` peut n'avoir aucun fruit mûr.
- `COUTS["recolter"]` sert aussi à `recolter_paille` et au budget de l'automate : garder la clé.
- La technique `récolte` est créditée à l'usage par `tools/simserver/actions.py` ; palier lu par `maitrise.palier(gs, player, "récolte")`.
- Route : `tools/simserver/plante_route.py` ; quêtes : `sim/quetes.py` `notifier_geste` (+1 par geste, et compte aussi les autres verbes).
- Automate : `tools/jardinier_auto/execution.py` attend un ratio ; `diagnostic.py` déclare `organe_mur` sur la maturité de la PLANTE, fruits ou pas.
  `operateurs.py` `but_satisfait` sait déjà regarder le vrai fruit mûr (`FRUIT_MUR`) : même question, une seule fonction.
- Hérédité : `sim/reproduction.py` `find_father`, `heredite`, `child_expression`, `graine_fertile` ; patron d'appel : `sim/engine/passe_vivant.py`, « 11. Récolte »
  (`Seed(espèce, gènes, expression, F)`). La tuile de la plante se retrouve comme dans `_noter_gout` (`gestes.py`).
- Seuil « fruit mûr » : `MUR` de `sim/zoochorie.py`, déjà partagé avec la maîtrise. Ne pas en écrire un autre.
- Maîtrise d'un fruitier (petits correctifs ②) : `sim/maitrise_detection.py` lit les fruits mûrs portés par la plante, juste après le tick, donc avant le
  joueur et avant l'automate : cueillir n'efface pas la preuve de la semaine. En revanche un fruit cueilli avant le palier 2 n'attend plus sur la plante.

## À faire
1. `sim/recolte_fiches.py` : par clé de catalogue, l'organe pris et son nom, l'effort, ce qu'il nourrit, la garde, séchable ou non. Fruits : effort et
   nourrit viennent de `sim/nourriture.py` (D192), pas de doublon. Autres : valeurs proposées, à régler au ④. Test : toute espèce du catalogue a une réponse,
   même « rien ».
2. Brins : nombre par pied dans la fiche ; état sur la plante = places prises avec leur semaine, hors `_PLANT_ATTRS` du golden ; repousse par
   `semaines_rabattu` (`sim/actions/taille_herbacee.py`). La cible peut nommer une place, sinon la première libre.
3. `sim/reserve.py` : lots (doc §3.3), opt-in, patron `sim/appentis.py`. Ici : créer, fusionner, lire, retirer. Graines d'un lot de fruits tirées à la
   cueillette (2, différentes entre elles, déterministes).
4. `recolter` : nouvelle règle, dans un module neuf si `gestes.py` grossit ; le nom public reste. Il renvoie ce qui a été pris (espèce, organe, nombre).
   Pied entier et moisson : la plante part sans laisser de mort au sol (`tile.remove_plant`, jamais `deposer_mort`) ; la paille par le barème de `recolter_paille`.
5. Feuille mangée sur la plante (`manger` sans fruit) : prend un brin quand la fiche en a.
6. Route : message en mots, coût réel dans le bilan, refus sans dépense. Quêtes : le compte avance du NOMBRE pris, pour `recolter` seulement.
   Trèfle à quatre feuilles : `cueillir` ne passe aujourd'hui qu'après une dépense. Le tester AVANT le refus « rien à prendre », sinon le bonus disparaît
   du jeu si la fiche du trèfle ne donne rien.
7. Automate, le minimum pour ne rien casser : il ne propose `recolter` que s'il y a quelque chose à prendre ; sa récolte va dans la même réserve. Le reste est le ③.
8. Tests `tests/test_recolte.py` : récolter deux fois ne prend pas deux fois le même fruit ; plus de source de Vigueur sans fin ; paliers ; solde court ;
   fruit vert refusé ; brin qui repousse ; carotte et blé partis ; trèfle à quatre feuilles ; quêtes. Adapter les attentes fausses par conception, en disant pourquoi :
   au moins `tests/vigueur/gestes.py` (A6, « net positif »), `test_quatre_feuilles`, `test_quetes`, `test_automate_*`.

## Ne PAS faire
Passer poivron, haricot ou myrtille en `fruitier` ; retirer le don de graines d'automne (décision de Nico) ; toucher à la perte, au séchage ou à la vue.

## Cadre commun
- Lire d’abord : `CLAUDE.md`, le `00_etat.md` de ce sprint, `docs/joueur/gestes/conception_recolte_gardee.md` (§3 = ce sprint ; §4-§5 hors périmètre).
- **Prérequis** : `sprint_economie_vigueur` (D192), clos côté code, vérifié le 2026-12-31 (code, git, tests).
- **Chemins** : `sim/`, `plants/`, `tools/simserver/`, `tools/jardinier_auto/`, `tests/` et `bancs/` sont sous `data/code/` ; `tools/splat/`, `tools/capture_vm.sh`, `tools/compte_ldc.py`, `world/`, `visuals/` et `assets/` sont à la racine du dépôt.
- **Golden** (depuis `data/code/`) : `python3 -m tests.test_golden` ; `tests/golden_hash.txt` (`5c8dec87…`) INCHANGÉ, aucun re-figeage prévu. `python3 -m tests.test_vigueur` aussi.
- Zéro RNG ; aucune modification du tick écologique ; pas de DeepSeek ; ne JAMAIS lancer `test_epaisseur_500ans`.
- Taille (`tools/compte_ldc.py`, code pur au 2026-12-31) : `serialize.py` 391, `simserver/actions.py` 334, `gestes.py` 329, `carnet.py` 326, `quetes.py` 324, `instance.py` 318, `PlantRenderer.cs` 318, `evenements.py` et `commands.py` 300. Code neuf dans des modules neufs ; dans ceux-là, le branchement seul.
- Repères relus au code le 2026-12-31 (pont 0.6.70, après l’epic Sous-sol et les petits correctifs).
- Tout chiffre mesuré porte sa limite entre crochets, collée au chiffre. Commentaires pédagogiques en français.
- Fin : `00_etat.md` à jour (verdict, mesures, écarts), commit nommé fichier par fichier, push. Ne pas embarquer le travail d’une autre session.
