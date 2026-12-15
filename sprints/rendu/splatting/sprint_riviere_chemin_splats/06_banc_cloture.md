# ⑥ Banc F5 + planche de captures + clôture

Lire d'abord : `CLAUDE.md`, `00_etat.md` (tout ce que ①-⑤ ont livré et leurs écarts), la conception.

## Objectif
Rendre le sprint **observable** par Nico au F5 (sa graine 42 n'a pas de rivière) et clore.

## À faire
1. **Banc d'observation** : un moyen simple pour Nico de voir rivière, ouvrages et franchissements sans chercher
   une graine — p. ex. une entrée de banc du registre `BANCS` (monde full sur graine 17 : chemin sur rivière +
   une rivière à endiguer) et/ou documenter l'argument de lancement de graine déjà existant. Le banc ne force
   rien d'autre que ce qu'il annonce (règle des bancs, `commands.py` ~l. 216). Si possible, une variante avec
   un ouvrage posé, un ouvrage rompu et une mare creusée en lisière.
2. **Planche de captures VM** ×1 / ×4 / ×8 / ×16 : rivière calme, pluie, vent, glace (si forçable), seuil,
   rigole, restes, mare de lisière, chemin (friche, rivière + passerelle, falaise + marches), bord du jardin
   (R5). Ouvre chaque PNG avec Read ; consigne les défauts vus dans `00_etat.md` (et corrige ceux qui sont
   triviaux, sinon reliquat).
3. **Perf** : temps de reconstruction du décor (log existant) avant/après le sprint, FPS au banc VM
   (`tools/perf_vm.sh`) sur une graine à rivière ; noter avec la limite `[VM, n=…]`.
4. **§F5 de `00_etat.md`** : checklist numérotée pour Nico (quoi lancer, où regarder, quoi juger : couleur de
   l'eau, vitesse du courant, densité des roseaux, passerelle à l'échelle, ornières, flaques, plus de vert uni
   au bord, la mare inchangée, Maj+F11 rend l'ancien rendu).
5. **Clôture** : `DETTE.md` (D118 (C) rivière animée → close côté code ; reliquat D149 « chemin non peint côté
   rivière/falaise » → clos ; ouvrir une dette seulement pour un reliquat réel), `BACKLOG.md` /
   `docs/rendu/splatting/backlog_splatting.md` (ligne du sprint), §REPRISE « clos côté code, F5 attendu ».

## Golden / build
Golden INCHANGÉ. `dotnet build` vert. Ne pas lancer `test_epaisseur_500ans`.
