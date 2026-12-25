# 03 — Des racines qui s'adaptent, et qui se transmettent (golden re-figé, annoncé)
**But** : EX-19, EX-22, et EX-8 une fois l'eau et la nourriture partagées. Conception, points 7 et 8.
## Première étape : les racines vivantes, puis la mesure du tick
1. Trois nombres par plante (la part de chaque étage, en multiple de celle de l'espèce), mis à jour une fois par semaine dans le calcul de la demande. « Donner » = l'eau et le nutriment limitant offerts par l'étage. Dans l'essai, seule
   l'eau comptait (`partage`, « vers l'étage qui nourrit ») : ajouter le nutriment limitant et vérifier qu'EX-22 tient toujours.
   - Essai, `mm` = offre moyenne des étages, `y` = offre de l'étage : `u[k] = max(.5, min(1.5, u[k]*(1 + .02*max(-1, min(1, (y-mm)/mm)))))`, appliqué APRÈS la demande : la semaine suivante le lit.
   - `boire` a l'offre d'eau de chaque étage ; il y passe avant la mesure de nourriture, donc le nutriment limitant est celui de la semaine d'avant, `plant.nutrition_sentie[1]` (`None` au premier tick, ou si rien ne manque : l'eau seule).
   - Les étages permis suivent le profil de la CELLULE où est la racine, pas celui de la tuile du pied (`racines_possibles`, `sim/engine/boire.py` l. 52, lue l. 124 et 133). Cette fonction est en cache illimité, une entrée par espèce : avec trois nombres par plante, le
     cache grossirait sans fin. Garder le cache pour l'espèce seule ; calculer les parts de la plante une fois par semaine, et les partager entre l'eau, les minéraux, `nutrition_plante` et le pont. Jamais deux fois dans un tick.
2. **Mesurer le tick** avec et sans le point 1, trois graines : si l'écart dépasse 3 %, le dire dans `00_etat.md` et arrêter le tronçon là (DEC-17 : la question retourne à Nico). Le faire AVANT le gène, machine au repos.
## Seconde étape : le gène
3. `profondeur_racines`, en queue de `plants/caracteres.py`, avec sa variabilité et son coût. Il déplace la part vers le milieu et le fond ; son coût est une dépense du bilan (`sim/bilan.py`), jamais un malus direct.
   - Essai (mode `profondeur` de `epic_sous_sol/mesures/uc_dans_moteur_2.py`) : `[g0, g1·h, g2·h²]` ramené à une somme de 1 ; lignées 0,7, 1 et 1,3.
   - Registre : `Caractere(sigma_a=0.15)`, **sans `cout=`**. Ce champ-là freine la croissance (`cout_genetique`) : le gène serait payé deux fois.
   - Coût : un terme à part dans `semaine_bilan` et `bilan()`, `0,10 × (gène − 1) × production`, négatif sous 1. **Pas dans `part_racinaire()`** (`sim/bilan.py` l. 161) : sa valeur devient les exsudats (`sim/engine/apports.py` l. 119), la terre recevrait ces sucres.
4. Hérédité (graine, bouture, banque de graines, introgression) : tous ces chemins lisent le registre, le vérifier par `test_heredite` et `test_genes_muets`. Greffe : le gène reste au porte-greffe par déduction (`GENES_RACINAIRES`), c'est ce qu'il faut (`test_greffe`).
   `test_caracteres.py` : ajouter le gène à la table `_FLORAUX` (l. 45), sinon elle est rouge.
5. Voix : une phrase sur ce caractère. Aucun corpus ne nomme `mycorhization` ; les caractères hérités sont racontés à la fiche « lignée » (`sim/concept_corpus.py` l. 119, niveau 3, l. 134 à 138 : ce que « le sol, le froid et les butineurs » trient). C'est là. Libellé et groupe au 04.
6. Pots (`eco.en_pot`) : ni adaptation ni gène, un pot n'a qu'un étage. Le coût ne les touche pas : ils ne passent pas par `semaine_bilan`.
## Golden
Il BOUGE (un gène de plus dans les tirages d'hérédité et dans le bilan). Re-figeage annoncé, une seule fois, à la fin.
## Preuve
Deux carrés de plantain, même eau : un gros arrosage toutes les quatre semaines donne au moins 5 % de racines profondes de plus qu'un petit chaque semaine. Lignées : la profonde gagne sur sable sec, la courte en terre arrosée.
**Avec les valeurs du jardin**, et pas seulement sur une terre choisie (audit : EX-18 ne tenait que sur un banc gavé d'azote) :
- **EX-19** : les carrés d'essai gardent la nourriture d'ouverture de leur terre (tableau de `00_etat.md` ; sable 0,6 partout, acidité 5,7), jamais un plafond. Dire, pour chaque lignée, la part de nourriture reçue : si c'est la faim et non la soif qui les départage, l'écrire.
- **EX-22** : même terre franche à l'ouverture du jardin, N 1,0. Refaire une fois sous le ciel du jardin, sans temps imposé, l'été : l'écart sera plus petit, le noter `[une seule mesure]` s'il ne change pas d'une graine à l'autre.
- **EX-8** : le banc `pied_arbre` a déjà la terre d'une tuile ordinaire (N 1,0, P 0,8, K 0,9, acidité 6,8). Le rejouer ici aussi : une racine qui descend peut sauver le plantain sous l'arbre, ou le perdre.
- Le banc `deux_terres`, trois étages tenus (01), rejoué : le nutriment limitant y reste `None`, donc seule l'eau y fait bouger les racines. Sinon, EX-18 ne compare plus l'eau.
**Ce que le joueur perd** : rien n'est retiré. Une lignée profonde paie des sucres, et une plante arrosée peu et souvent garde ses racines en haut : elle a soif plus tôt si on arrête d'arroser. Le dire dans `00_etat.md` si la mesure le montre.
Suites : `test_soif`, `test_eau_etages`, `test_racines_donnent`, `test_caracteres`, `test_genes_muets`, `test_heredite`, `test_greffe`, `test_unites_compromis`, `test_causes_bilan`, `bancs.test_deux_terres`, `bancs.test_pied_arbre`, `test_monde_full_complet`.
