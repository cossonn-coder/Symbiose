# Recette, premiers retours de Nico, 2026-12-31
Commit joué : `178a3d10`, monde complet, graine 42, jusqu'à l'automne de l'an 21, presque toujours avec l'automate (1056 semaines sur 1072).

| Exigence | Verdict | Ce qu'il a vu |
|---|---|---|
| EX-26, les fils blancs | passe | « les coups de bêche fonctionnent, le mycélium se rétracte au premier coup et après il n'y en a plus, la terre noircit » |
| EX-44, l'été sec se lit à l'œil | **échoue** | « l'été sans arroser ne montre aucune terre craquelée » |
| EX-43, le trou creusé | pas encore jouée | rien dit |

**Cause trouvée pour EX-44, mesurée** : la terre craquelle bien, mais le dessin pose la litière et le paillis PAR-DESSUS (`visuals/tapis_sol.gdshader` : terre, craquelé, puis herbe, litière, paillis), et la moindre trace de litière est montée à 25 % (`PlancherLitiere`, `visuals/TapisSol.cs`). Premier été, sans jardiner : 842 parcelles craquelées sur 1117 ont de la litière ou du paillis en semaine 19, 635 sur 735 en semaine 23 [graine 42, une partie] ; toutes ne sont pas forcément cachées en entier. Script : une lecture de `sol_sec`, `litiere`, `paillage` du snapshot.
**Même endroit, autre plainte** : « la terre a toujours cet effet paillé pas beau, qui ne disparaît en ×1 que pour la tuile ouest ». Probablement cette litière ; pas encore vu en capture, et le cas de la tuile ouest n'est pas expliqué.
**À savoir** : le rapport dit 16 semaines seulement sans automate, et « automate BRANCHÉ » à l'automne de l'an 21, alors que Nico dit l'avoir éteint à l'an 19. À éclaircir avec lui.
