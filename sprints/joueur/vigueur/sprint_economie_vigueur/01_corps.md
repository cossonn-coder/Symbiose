# ① Le corps — effort, forme, repos, recharge (moteur)

## Objectif
Doc §3 : la recharge hebdomadaire dépend de la forme et du repos. Pas encore de faim active ni d'affichage.

## Existant vérifié (2026-12-22)
- `sim/vigueur.py` : `ensure_player`, `regen_rate`, `spend` (SEUL point de débit ; « Vigueur infinie » en sort avant tout débit), `gain`,
  `tick_player_vigueur` (recharge), `refill_saison` (plein). Appelés par `sim/engine/boucle.py` : le plein aux débuts de saison, SINON la recharge.
- `tests/vigueur/contrats.py` et `golden_traj.py` exigent +10 par semaine sans geste → l'état `corps` doit être **opt-in**.
- `tools/simserver/commands.py` `cmd_init` appelle `V.ensure_player` pour toutes les configs.
- Débits qui ne sont PAS de l'effort : `sim/catalogue.py` (`commander`), `sim/magazine.py`, `sim/outils.py` (`acquerir_outil` et l'achat de matériau),
  `sim/champignon_manger.py` (perte), `sim/actions/gestes.py` (`manger`, organe toxique). Tous les autres `spend` sont du travail
  (établi, affûter, ranger, bâtir compris). Refaire le `grep "spend("` : la liste peut avoir grandi.
- L'automate débite la Vigueur du JOUEUR (en mode libre, solde sentinelle `SOLDE_LIBRE`) : `tools/jardinier_auto/boucle.py` `jouer_tick`.

## À faire
1. Module neuf `sim/corps.py` : constantes nommées et fonctions pures sur `corps` (noter un effort, avancer d'une semaine, recharge).
   Il n'importe PAS `sim.vigueur` (c'est `vigueur` qui l'appelle, sinon cycle).
2. `V.ensure_corps(game_state, player)` : opt-in, appelé dans `cmd_init` juste après `ensure_player`. Sans `corps` : comportement d'avant, au bit près.
3. `spend` : note l'effort = Vigueur réellement débitée ; paramètre nommé pour les débits qui ne sont pas du travail.
4. Passage de semaine : l'ordre exact du doc §3. Au début d'une saison, le corps avance aussi (le plein remplace seulement la recharge).
   Tout passe par les fonctions déjà appelées par la boucle : ne pas modifier `boucle.py`.
5. L'automate n'entraîne pas le joueur, dans aucun profil : intention = l'effort noté après `jouer_tick` est celui d'avant.
6. Tests neufs `tests/test_corps.py` : forme monte / descend / remonte plus vite sous le record sans le dépasser d'un bond ; recharge jamais
   sous 10 × maîtrise ni au-dessus de 30 × maîtrise ; achats, poisons, automate et « Vigueur infinie » ne comptent pas ; début de saison.
7. `tests/simserver/*` : adapter seulement les attentes de recharge que le corps change, en disant pourquoi.

## Ne PAS faire
Toucher aux coûts des gestes, à `recolter`, au plein de saison, au pont, à la vue.

## Cadre commun
- Lire d’abord : `CLAUDE.md`, le `00_etat.md` de ce sprint, `docs/joueur/vigueur/conception_economie_vigueur.md`.
- **Golden** (depuis `data/code/`) : `python3 -m tests.test_golden` et `python3 -m tests.test_vigueur` ; `golden_hash.txt` ET `vigueur_hash.txt` INCHANGÉS.
  Aucun re-figeage prévu : si un hash bouge, c’est un bug.
- Zéro RNG ; aucun effet sur une plante ; pas de DeepSeek ; ne JAMAIS lancer `test_epaisseur_500ans`.
- Tests lents : lancer les suites indépendantes en parallèle, sans saturer la machine.
- Taille : `tools/compte_ldc.py` ; code neuf dans des modules neufs, commentaires pédagogiques en français.
- Fin : `00_etat.md` à jour (verdict, mesures, écarts), commit nommé fichier par fichier, push. Ne pas toucher aux dossiers
  `sprint_recolte_gardee` et `sprint_jardin_perenne` (autres conceptions en cours).
