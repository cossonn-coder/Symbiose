# L'air qui sèche, et l'air des racines
> **Statut : FIGÉE le 2026-12-24.** Epic `sprints/champs/sol/epic_sous_sol`. DEC-39 vient de Nico ; DEC-41 et DEC-42 suivies en son absence, à confirmer à la recette. Essayée dans une copie du moteur avant d'être écrite.
> Complète `conception_trois_profondeurs.md` et remet en service l'accord de juin, `docs/champs/climat/conception_vent_evapotranspiration.md` (D37).

## 1. Ce que la nature fait
- L'air boit plus quand il fait chaud, quand le ciel est clair et quand le vent souffle. La chaleur et le soleil : formule de Hargreaves (1985), l'eau demandée suit `T + 17,8` et le rayonnement. Le vent : avec la formule de la FAO (bulletin 56), passer d'un air presque immobile (0,5 m/s) à 4 m/s fait monter la demande de moitié, 25 °C [calculé, un seul jeu de valeurs].
- Un brise-vent garde l'eau : c'est l'effet cherché par toutes les haies de plaine.
- Une racine respire. Une terre dont les gros trous sont pleins d'eau n'a plus d'air. Elle en a besoin de deux à trois fois moins tous les dix degrés de moins : un arbre au repos supporte une terre gorgée l'hiver, pas au printemps (Kozlowski, 1997).

## 2. Dans le jeu
1. **La soif de l'air de la semaine**, en mm, sans vent : `etp(semaine) × RYTHME × tirage / normale`.
   `tirage = (max(-10, T) + 17,8) × (1 − 0,55 × nuages)`. `normale` = moyenne, sur les trente premières années de CETTE graine, de `tirage × (1 + 0,8 × 0,3 × vent)`, semaine de l'année par semaine, lissée sur cinq semaines. Trente ans, comme une vraie « normale » de météorologue.
   La moyenne de l'année reste donc celle d'aujourd'hui : seules les semaines chaudes, grises ou ventées s'en écartent.
   Une exception, voulue : les plantes de plus de 80 cm, en plein vent, demandent 13 à 14 % d'eau de plus sur l'année [calcul hors jeu, trente ans, 3 graines]. L'essai le contient déjà, et EX-10 y tient, avec peu de marge en graine 42.
2. **Le vent, sur place** : × `1 + 0,8 × vent local` sur chaque parcelle, et pour chaque plante au pied de laquelle il souffle. Une plante de plus de 80 cm (`ABRI_HAUTEUR_MIN_CM`) prend le vent plein : c'est elle qui abrite les autres.
   0,3 = part du vent qui arrive au sol du jardin, 0,24 à 0,43 [dix semaines, graines 42, 7, 2026].
3. **Les plantes endurcies au sec boivent moins** : `frein_secheresse` revient pour la pleine terre (perdu sans le dire au sprint des trois profondeurs).
4. **L'air des racines** : une échelle commune, 2,0 = gros trous vides, 3,0 = gros trous pleins, chaque terre selon la sienne. Les seuils du jeu (2,3 et 2,6) ne changent pas, ils se lisent sur cette échelle. L'excès commence donc un peu plus tôt sur le sable (1,30 fois la réserve au lieu de 1,59) et sur la terre (1,18 au lieu de 1,22) [calculé, sans humus] ; le sable, qui s'égoutte en une semaine, n'étouffe toujours personne dans l'essai. Le besoin d'air est multiplié par `2,5^((T − 18)/10)`, 1 au plus.
5. **Drainer** vide aussi les gros trous du haut et du milieu de la parcelle : l'air y revient. **Dériver** une rivière déjà plus basse que la terre reste permis ; le jeu dit que l'eau coule déjà trop bas.

## 3. Mesures de l'essai (copie du moteur, automate éteint)
| Quoi | Aujourd'hui | Essai |
|---|---|---|
| Eau perdue par le haut en deux semaines de canicule, contre deux semaines de beau temps | 1,00 [par construction] | 1,19 et 1,18 [graines 42 et 7, une partie chacune] |
| Eau qui reste après deux semaines de grand vent, coins abrités contre les mêmes sans abri | 1,00 [par construction] | 1,25, 1,24 et 1,25 [graines 42, 7, 2026] |
| Herbes d'argile qui étouffent, ans 2 et 3, bambou à part | 58 et 56, 34 et 33, 85 et 57 % [graines 42, 7, 2026] | 0 % [mêmes graines] |
| Plantes d'argile qui étouffent après seize semaines de pluie au printemps et en été | non mesuré | 18 et 32 % [graines 42 et 7] ; sable 0 % |
| EX-9, 10, 11, 14, 18 | tenues | tenues ; sable au printemps 1,38 à 1,62 fois l'argile, à nourriture égale |

## 4. Ce qu'on ne fait pas
- La mémoire du sol ne retient pas d'eau à part : ce calcul en créait, son retrait est dans le modèle accordé le 2026-12-22. L'humus agrandit déjà la réserve.
- Le seuil où commence la soif ne bouge pas avec la canicule (la FAO le propose) : gardé pour D107.
- Les mares et l'eau libre s'évaporent toujours pareil toute l'année : D202, hors de l'epic par décision de Nico.
