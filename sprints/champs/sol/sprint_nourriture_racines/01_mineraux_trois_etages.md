# 01 — Les minéraux sur trois étages (golden re-figé, annoncé)
**But** : ce qu'on prend à la terre se sent, ce qu'on y met aussi. Conception, points 1 à 4 et 9.
## À faire
1. `fields/sous_sol/mineraux.py` : milieu et fond, N, P, K par parcelle ; dépôt du lessivage, descente, retour lent, sortie par le fond. Valeurs : `MIN_MILIEU`, `MIN_FOND`, `deco` et `partage` dans `proto_sol.py`.
2. `matiere_organique.py` : l'azote et le potassium lessivés vont au milieu. Rien ne se crée : ce qui part du haut arrive au milieu. `RECHARGE` du haut divisée par deux, en changeant `RECHARGE_DEMI_VIE_ANS` et son commentaire.
3. Le service du sprint 1 sert N, P, K aux trois étages, selon les racines de chacun ; les freins de pH, structure et microbiome ne valent que pour le haut. `nutrition_plante` lit la même chose.
4. `becher` et `grelinette` : vérifier qu'ils n'écrivent dans aucun étage profond.
5. Pots : rien ne change, y compris leur recharge.
## Golden
Il BOUGE largement. Re-figeage annoncé ; donner les stocks avant et après.
## Preuve
Bilan de matière par parcelle. `test_nourriture`, `test_lessivage`, `test_trefle_cycle`, `test_caracteres_sol`, `test_substrat` verts ou attente mise à jour avec sa raison. Cinq ans, trois graines : part des plantes limitées en N
à la mi-juillet entre 25 et 55 % (essai : 33 à 50 [cinq ans, n=3 graines]). Au-delà, le dire : la terre serait trop pauvre.
Le nombre de vivaces peut baisser ici : la relève n'est pas encore là. Le noter, ne pas compenser.
