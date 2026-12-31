# ② La réserve vit — perte, séchage, manger, graines, compost (moteur)

## Objectif
Doc §3.3 en entier.

## Existant vérifié
- Patron du pas hebdomadaire joueur : `sim/engine/boucle.py`, avant `week += 1` (`tick_sechage`, puis colis, chantier, tonnes), gardé par la présence de la
  clé, import paresseux. L'automate joue APRÈS ce pas : ce qu'il cueille a l'âge 0 jusqu'à la semaine suivante, comme pour le joueur.
- Bac : `structure_de_tuile(eco, "bac")` (`sim/actions/compost.py`) et `eco.deposer_dans_structure(struct, tissu, masse)` ; un bac par tuile.
- Graines : `game_state["player_seed_bank"].add(Seed(...))` ; une graine d'ARBRE ne se plante pas, vérifié : `planter` (`tools/simserver/actions.py`)
  refuse ce qui n'est pas dans `PLANT_CATALOGUE`, et semer des arbres attend l'epic Arbres (Nico, 2026-12-31). Le geste ne se propose donc que pour
  tomate, courgette, fraisier, framboisier ; pour les sept arbres à fruits, pas de verbe, et le noter en reliquat pour cet epic.
- Goût : `sim/gout.py` ; faim : `vigueur.nourrir` (D192).

## À faire
1. Pas hebdomadaire : âge, fraîcheur, gâté, séchage qui avance. No-op sans réserve.
2. Gestes de réserve, par id de lot : manger une pièce, mettre à sécher, extraire les graines d'une pièce, porter au compost. Refus en mots, sans dépense.
   Effort : manger 0 ; les trois autres faibles, compté comme du travail.
3. Compost : le lot va dans un bac, premier bac dans l'ordre des tuiles ; masse conservée. Sans bac, le lot reste et on le dit.
4. Carnet, une seule fois chacun, par le canal `log` lu par `sim/evenements.py` : premier lot gâté, premier séchage réussi, première graine choisie.
   Patron « une seule fois » : `sim/premieres_fois.py` ; `evenements.py` et `carnet.py` sont pleins (voir Taille).
5. Tests `tests/test_reserve.py` : durées de garde, fraîcheur, manger gâté refusé, séché qui dure, masse conservée au compost, graine de la bonne lignée,
   fruit stérile, bouchée toxique, déterminisme sur deux passes.

## Ne PAS faire
Troc, colis, confitures, foyer.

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
