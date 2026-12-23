# Le temps de calcul
Enrichir le sous-sol sans ralentir le jeu.

## Le jeu aujourd'hui
- Une semaine : 843 ms de calcul la 4e année [serveur, n=3 graines].
- La faune prend 22 % du temps [même mesure], l'eau et les champignons 1 % chacun [même mesure].
- Tout tourne sur un seul cœur.

## Plusieurs cœurs : ce que dit la mesure
- Le découpage par tuile est bien réparti : deux cœurs feraient au mieux ×1,8 à ×1,9 [borne idéale, graines 42 et 7].
- Le Python actuel l'interdit : deux fils ensemble font ×0,86 [serveur, n=1 essai], donc plus lent.
- Le Python 3.14 « sans verrou » y arrive : ×1,36 avec 2 fils, ×1,77 avec 4, contre le jeu d'aujourd'hui [mondes indépendants, borne haute, graine 42].
- Cet essai ne mesure pas les tuiles qui se parlent, ni un PC à 2 cœurs dont Godot occupe déjà une part.

## Effets sur les autres thèmes
- Les racines passent d'une tuile à l'autre : les tuiles ne sont plus indépendantes.
- Remède : chaque tuile calcule ses demandes sur un sol figé, puis tout est servi ensemble, dans un ordre fixe.
- C'est déjà la méthode retenue pour le partage entre racines ; elle convient aussi à plusieurs cœurs.

## Le conseil
- Écrire tout le neuf de cet epic ainsi, prêt pour plusieurs cœurs.
- Passer le reste du moteur sur plusieurs cœurs dans un chantier à part, après l'epic.

## Décisions
### DEC-1 — La terre de la tuile est au centre, comme milieu de tout le reste
- **État** : prise le 2026-12-23

### DEC-2 — Le sous-sol se voit surtout par ses signes en surface ; la vue dans le trou creusé vient en dernier
- **État** : prise le 2026-12-23

### DEC-3 — Au plus +20 % pour tout l'epic, avec le droit d'accélérer l'existant
- **État** : prise le 2026-12-23
- **Pourquoi** : mesuré sur un seul cœur ; la faune, première dépense, est la première à accélérer, sans changer son comportement.

### DEC-4 — Le neuf est écrit prêt pour plusieurs cœurs ; le reste du moteur dans un chantier après l'epic
- **État** : prise le 2026-12-23
- **Pourquoi** : le PC de jeu a 2 cœurs, et Godot en occupe déjà une part.
