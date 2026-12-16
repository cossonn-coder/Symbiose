# ⑤ Bancs, planche, perf, §F5, clôture

Lire d'abord : `CLAUDE.md`, `00_etat.md` (toutes les mesures ①-④),
`docs/rendu/splatting/conception_retouches_riviere_chemin.md`.

## Objectif
1. **Bancs F5** : `chemin_riviere` (passerelle, lampions, piste), `chemin_falaise` devenu témoin. Ajouter
   si utile un banc `rivieres_confluence` (2 rivières adjacentes, composition au post-init comme
   `data/code/bancs/franchissements_lisiere.py`, enregistré dans `data/code/bancs/__init__.py`) — sinon
   donner les graines `full` trouvées au ④.
2. **Planche VM** (`tools/capture_vm.sh`) relue avec Read : piste ×1/×4/×8 (beau temps, pluie, neige),
   passerelle ×8/×16, rivière bord à bord ×0,5 et coin ×4 (1 rivière, adjacentes, opposées), banc témoin.
3. **Perf ×4** banc `chemin_riviere` : FPS et draw calls, comparés aux valeurs de D155 ⑥ (splats 10,0 FPS /
   58 draw calls [VM llvmpipe, n=8]) ; noter la charge VM (`uptime`) avant de mesurer.
4. **§F5** dans `00_etat.md` : checklist numérotée, graines, placeholders réglables (largeur, évasement,
   contraste et intermittence des traces, position des lampions).
5. **Clôture** : `00_etat.md` (§REPRISE : sprint clos côté code, F5 attendu), `DETTE.md` D157 → « CLOS CÔTÉ
   CODE, F5 attendu », `BACKLOG.md`, `docs/rendu/splatting/backlog_splatting.md` si concerné, entrée de
   journal (`journal/` + pointeur dans `journal.md`).

## Golden
INCHANGÉ `bce813af…` (bancs Python seulement, le smoke n'a pas de ceinture). Vérifier en fin de tronçon.

## Ne PAS faire
Pas de C# sauf correction triviale vue à la planche (annoncée). Ne pas lancer `test_epaisseur_500ans`.
