# 07 — Le temps de la dixième année (golden INCHANGÉ)
**Ajouté le 2026-12-25 par `/epic`, joué après le 05 et avant le 06.** EX-2 tient sur dix ans (1,18 pour 1,20), pas sur la dixième année seule (1,29) [graines 42, 7, 2026, une partie chacune, six parties ensemble].
DEC-3 (Nico, 2026-12-23) : « au plus +20 % pour tout l'epic, **avec le droit d'accélérer l'existant** ». On accélère donc ; on ne touche ni au seuil, ni à ce que le jeu fait.
**But** : EX-2 tenue des deux façons, **avec de la marge** : viser 1,12 sur la dixième année. Il reste un sprint après celui-ci, et la mesure bouge d'une fois sur l'autre.
## D'où partir
Le tableau par étape du 04, dans `00_etat.md` : tick 841 → 1016 ms par semaine, pont 164 → 254. Il manque environ 75 ms pour 1,20, et près du double pour 1,12.
Pistes vues par le codeur du 04, **à mesurer avant de les suivre** :
1. **Le pont** (+90 ms, la plus grosse hausse) : le journal est lu trois fois par semaine ; l'image des plantes est refaite entière.
2. **Manger et boire aux trois étages** (+59 et +57 ms), **partager entre voisines** (+25).
3. **Ravageurs et maladies** (+22), **réseaux** (+24).
4. **Le reste, éparpillé** (+82) : il suit le nombre de plantes.
Regrouper les étages en une passe est déjà fait, rien à y gagner.
## Règles
- Même résultat au bit près : golden, population et vigueur INCHANGÉS, et la même image du pont semaine par semaine, comme au 04 (432 semaines comparées). C'est cette comparaison qui fait foi, le golden ne voit pas le pont.
- Ne rien retirer au joueur, ne rien lire moins souvent. Un résultat gardé en mémoire doit se refaire seul quand ce dont il dépend change, geste du joueur compris : un test neuf par mémoire ajoutée.
- Mesurer sur la dixième année seule, depuis un état enregistré à la semaine 468, ancien et neuf lancés ensemble. Une seule vraie partie de dix ans à la fin.
- Si 1,20 reste hors d'atteinte : le dire avec le tableau par étape. C'est `/epic` qui posera la question à Nico (DEC-17, racines vivantes, ne rendrait que 2 à 3 points).
## Preuve
EX-2 des deux façons sur les trois graines, le tableau par étape avant et après, les suites vertes.

## Ajout du 2026-12-30 (rapports de Nico)
- **Référence sur son PC**, automate allumé, version à jour : semaine médiane 986 ms l'an 1, 1484 l'an 10, 1652 l'an 20, 1692 l'an 30 [une partie] ; une autre partie monte à 1996 ms l'an 22 [une partie]. Les pires semaines ont en tête `vie_macro` (13 à 24 %) et `prelevement` (13 à 21 %) [trois semaines].
- Le jardin continue de se remplir : 315, 336 et 352 plantes l'an 10, 462, 551 et 550 l'an 25 [sans automate, graines 42, 7, 2026, une partie chacune]. EX-2 se juge toujours sur dix ans, rien de plus n'est exigé ; à efforts égaux, préférer un gain par plante à un gain fixe.
- La mémoire qui monte (D206) et les pages de dessin (D205) ne sont pas de ce tronçon.
