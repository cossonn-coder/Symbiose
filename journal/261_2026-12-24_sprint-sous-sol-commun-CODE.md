# 2026-12-24 — Sprint SOUS-SOL COMMUN, codé, vérification à venir (epic sous-sol, 1 sur 6)

`/sprint-auto` dans `/epic sous-sol`, 6 tronçons. Golden `bce813af…` → `5f4df380…`, re-figé trois fois (②③④), chaque fois annoncé. Pont 0.6.51.

## Livré
- ① La semaine se joue en deux temps : le milieu de toutes les tuiles, puis le vivant (golden inchangé).
- ② Les racines puisent dans les cellules du monde, allées et ceinture comprises, et se partagent la terre. Jamais sous la maison ni hors d'un pot.
- ③ Sucres, allélopathie, terre lassée, ravageurs, faim, voix : tout suit les mêmes racines.
- ④ La place se compte en surface : une graine lève au pied d'un arbre, un tapis bas fermé la refuse.
- ⑤ Le pont dit la nourriture reçue et les parcelles ; bancs `allee` et `pied_arbre`.
- ⑥ F6 « racines » : les parcelles de la plante survolée. Captures dans le dossier du sprint.

## Mesuré par le codeur (le testeur juge à part)
- Pommier du bord : +15,1 à +15,8 % d'azote, compost étalé en face [graines 42, 7, 2026, moyenne de 30 semaines] ; environ +4,4 % si le bac tombe sur une seule parcelle [mêmes graines].
- Levées au pied de l'arbre : 85, 92, 78 % de la terre libre, contre 18, 8, 24 % avant le sprint [graines 42, 7, 2026].
- Tick à cinq ans, après ④ : −1,9 à +2,4 % [VM, n=3 graines].

## Appris
- C'étaient les racines voisines qui tenaient le nombre d'herbes sauvages. Sans ce frein il faut baisser leur pression partout, et une terre nue verdit plus lentement [12 plantes contre 30 à un an, n=3 graines]. Un frein par la place des tiges éviterait ce prix : à concevoir.
- Un seuil jugé après un réglage bouge avec lui : `niche < 0.01` se durcissait en silence quand la pression baissait. Il est maintenant nommé.
- Le golden ne voit presque plus de levées sauvages [14 en deux ans, n=1 monde].

## Reste
Vérification par le testeur, puis tri des découvertes (`sprint_sous_sol_commun/00_etat.md`). Points à l'écran : tableau « À regarder à la recette » de `epic_sous_sol/00_epic.md`.
