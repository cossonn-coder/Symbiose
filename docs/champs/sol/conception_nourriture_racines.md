# Conception — la nourriture et les racines vivantes
**Figée le 2026-12-23** (accord de Nico sur l'epic Sous-sol). Sprint : `sprints/champs/sol/sprint_nourriture_racines/`.
Décisions : DEC-7, DEC-33 (`epic_sous_sol/dossiers/02_terre.md`), DEC-17, DEC-24 (`04_racines.md`), DEC-28 (`07_ce_qu_on_voit.md`). Exigences : EX-8, EX-19 à EX-22. Sources : ces dossiers.

## Ce que ça change
La terre nourrit sur trois étages. Vidée, elle se refait deux fois moins vite : compost, trèfle et feuilles mortes comptent. Au printemps froid les feuilles sont pourpres, puis reverdissent. Les racines vont peu à peu vers
l'étage qui nourrit, et leur profondeur se transmet aux graines.

## Le modèle (essayé dans `epic_sous_sol/mesures/proto_sol.py`)
1. **Minéraux** : le haut garde les champs `n`, `p`, `k`. Milieu et fond : deux réserves par parcelle, au départ 0,5 / 0,6 / 1,0 et 0,25 / 0,4 / 1,2 fois l'équilibre du haut pour N / P / K [supposé].
2. **Lessivage** : l'azote et le potassium emportés du haut vont au milieu, puis au fond, au lieu de disparaître. Du fond, ils sortent.
3. **Retour** : `RECHARGE` du haut divisée par deux (DEC-33). Le milieu et le fond reviennent encore plus lentement.
4. **Prise** : chaque étage nourrit selon la part de racines qui y vit. `nutrition_plante` lit les trois.
5. **Froid** (DEC-28) : dans le haut seul, la prise du phosphore est freinée sous 13 °C de terre : rampe de 0,3 à 5 °C jusqu'à 1 à 13 °C [plancher supposé], sur `temperature_sol`.
6. **Feuilles pourpres** : signe calculé sur le phosphore VRAIMENT reçu ; il a donc deux causes, terre froide ou terre pauvre.
7. **Racines vivantes** (DEC-17) : chaque semaine, la part d'un étage glisse de 2 % au plus vers celui qui donne le plus, bornée entre 0,5 et 1,5 fois la part de l'espèce [supposé].
8. **Gène `profondeur_racines`** (DEC-24) : 1 = l'espèce ; plus haut, les racines descendent et coûtent des sucres, 10 % de la production par unité [supposé, essayé]. Aucune lignée ne doit gagner partout.
9. **La bêche** ne touche que 0-20 cm (DEC-7).

## Ce que l'essai a donné
Plantes qui manquent d'azote en juillet : 34 à 48 % ; de phosphore 18 à 22 % ; de potassium 1 à 2 % [dix ans, n=3 graines]. Vivaces 32 à 36 sur 36 AVEC la relève, qui vient deux sprints plus tard.
Sur sable en été sec, 9 pieds sur 9 restent avec des racines profondes, 3 à 8 avec des courtes ; en terre arrosée les courtes gagnent 13 à 16 % de sucres de plus [n=3 graines].

## Coût
Compris dans les 79 à 85 ms du prélèvement complet [serveur, essai de cinq ans, n=3 graines]. Si DEC-17 fait dépasser +8 % de tick : le mesurer sans elle et le dire, la question retourne à Nico (il l'a prévu).
