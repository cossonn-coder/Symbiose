# ③ L'automate sait cueillir et tenir la réserve

## Objectif
Doc §3.5 (demande de Nico, 2026-12-22). Fenêtre ouverte sur l'automate, on le voit cueillir, manger, sécher, prendre des graines et porter au compost.
Le ① l'a seulement empêché de cueillir dans le vide ; ici il apprend tout le circuit.

## Existant vérifié
- `tools/jardinier_auto/boucle.py` `jouer_tick` : plans réactifs par plante cultivée, plus `proposer_repiquages(engine)`, règle réactive dont la cible n'est pas
  une plante de tuile → c'est le patron à suivre. Même gating, même budget (`_couper_au_budget`), même trace.
- `execution.py` `_jouer` : un `if` par verbe, résultat « ok », « tronque » ou « echec ». `trace.py` `entree` : `point=None` pour un geste sans lieu.
- `_couper_au_budget` lit `cout_action` : faux pour `recolter`, dont le prix dépend désormais du nombre.
- `_appliquer_part_recoltee` : part des plantes laissées, et trèfle à quatre feuilles réservé au joueur → à garder.
- `_couper_au_budget` compte aussi l'eau de l'arrosoir (`EA.reste`) : à garder.
- Une plante qui part compte comme une MORT : `comptabilite.py` `consequences_morts` (journal) et `_chronique.apres_automate` (`tools/simserver/commands.py`).
  Carotte, ail, blé et seigle cueillis n'en sont pas : les en exclure.
- `recolter_paille` (ravitaillement, `proposition.py`) prend la paille d'un pied qui reste debout. Avec la moisson, le même blé peut la donner deux fois :
  le mesurer et le dire dans `00_etat.md`, sans retirer ce geste.
- Il ne soigne que les zones cultivées (`tutelle.py`) : un arbre du décor n'est pas cueilli. Ne pas élargir.
- Profils : LIBRE (Vigueur sans limite) et BRIDE (paie sa Vigueur, celle du joueur).

## À faire
1. Module neuf `tools/jardinier_auto/reserve_auto.py` : lit la réserve et propose, dans cet ordre, les gestes de réserve du ②, par leurs façades :
   a. porter au compost un lot gâté ; sans bac, une impasse, comme pour les autres manques ;
   b. manger, en BRIDE seulement, quand la faim est nette : d'abord ce qui va se gâter, jamais un organe amer ou toxique ;
   c. sécher ce qui est séchable et entre dans la seconde moitié de sa garde ;
   d. extraire les graines d'UNE pièce quand la banque n'en a plus de cette espèce.
   Ordre et seuils : placeholders nommés. Tri stable, zéro RNG.
2. Budget : le prix réel de la récolte et des gestes de réserve, par la même fonction que la façade. Pas assez pour tout : il cueille ce qu'il peut payer.
3. Trace : ce qui est pris, avec le nombre. Récolte au point de la plante, pour l'icône ; gestes de réserve sans point.
4. Objectifs (« récolter 5 tomates ») : ils comptent désormais les pièces prises, comme les lettres
   (`objectifs.incrementer` n'ajoute que 1 : lui passer le nombre). Le dire dans `00_etat.md` et adapter les bancs.
5. L'effort de l'automate n'entraîne pas le joueur (règle D192) : vérifier que cela tient aussi pour ces gestes.
6. Tests `tests/test_automate_reserve.py` : un an en LIBRE et en BRIDE, chaque geste apparaît au journal au moins une fois ; aucune récolte vide ; deux passes
   identiques ; sans bac, impasse ; trèfle à quatre feuilles laissé. Relancer les suites `test_automate_*`.

## Ne PAS faire
Le filtre de tâche et le budget d'un voisin (sprint 3 de D137) ; manger en LIBRE ; toucher à la vue.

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
