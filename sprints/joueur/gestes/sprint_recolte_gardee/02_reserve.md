# ② La réserve vit — perte, séchage, manger, graines, compost (moteur)

## Objectif
Doc §3.3 en entier.

## Existant vérifié
- Patron du pas hebdomadaire joueur : `sim/engine/boucle.py`, juste avant `week += 1` (`tick_sechage`), gardé par la présence de la clé, import paresseux.
- Bac : `structure_de_tuile(eco, "bac")` (`sim/actions/compost.py`) et `eco.deposer_dans_structure(struct, tissu, masse)` ; un bac par tuile.
- Graines : `game_state["player_seed_bank"].add(Seed(...))` ; la phase 11 de la boucle ne connaît que `PLANT_CATALOGUE` : vérifier qu'une graine d'ARBRE
  peut être plantée et lever avant de l'offrir ; sinon, ne pas la proposer et le noter en reliquat.
- Goût : `sim/gout.py` ; faim : `vigueur.nourrir` (D192).

## À faire
1. Pas hebdomadaire : âge, fraîcheur, gâté, séchage qui avance. No-op sans réserve.
2. Gestes de réserve, par id de lot : manger une pièce, mettre à sécher, extraire les graines d'une pièce, porter au compost. Refus en mots, sans dépense.
   Effort : manger 0 ; les trois autres faibles, compté comme du travail.
3. Compost : le lot va dans un bac, premier bac dans l'ordre des tuiles ; masse conservée. Sans bac, le lot reste et on le dit.
4. Carnet, une seule fois chacun, par le canal `log` lu par `sim/evenements.py` : premier lot gâté, premier séchage réussi, première graine choisie.
5. Tests `tests/test_reserve.py` : durées de garde, fraîcheur, manger gâté refusé, séché qui dure, masse conservée au compost, graine de la bonne lignée,
   fruit stérile, bouchée toxique, déterminisme sur deux passes.

## Ne PAS faire
Troc, colis, confitures, foyer.

## Cadre commun
- Lire d’abord : `CLAUDE.md`, le `00_etat.md` de ce sprint, `docs/joueur/gestes/conception_recolte_gardee.md` (§3 = ce sprint ; §4-§5 hors périmètre).
- **Prérequis** : `sprint_economie_vigueur` (D192) CLOS côté code. Sinon s’arrêter et le dire.
- **Golden** (depuis `data/code/`) : `python3 -m tests.test_golden` ; `golden_hash.txt` INCHANGÉ, aucun re-figeage prévu. `python3 -m tests.test_vigueur` aussi.
- Zéro RNG ; aucune modification du tick écologique ; pas de DeepSeek ; ne JAMAIS lancer `test_epaisseur_500ans`.
- Taille : `tools/compte_ldc.py`. `gestes.py`, `serialize.py` et `boucle.py` (moteur) sont déjà entre 300 et 400 : code neuf dans des modules neufs.
- Les repères « vérifié » datent du 2026-12-22, avant D192 et l’eau de l’arrosoir : refaire le `grep` avant de s’y fier.
- Tout chiffre mesuré porte sa limite entre crochets, collée au chiffre. Commentaires pédagogiques en français.
- Fin : `00_etat.md` à jour (verdict, mesures, écarts), commit nommé fichier par fichier, push. Ne pas embarquer le travail d’une autre session.
