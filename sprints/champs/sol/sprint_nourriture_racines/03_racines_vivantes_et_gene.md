# 03 — Des racines qui s'adaptent, et qui se transmettent (golden re-figé, annoncé)
**But** : EX-19, EX-22, et EX-8 une fois l'eau et la nourriture partagées. Conception, points 7 et 8.
## À faire
1. Trois nombres par plante (la part de chaque étage, en multiple de celle de l'espèce), mis à jour une fois par semaine dans le calcul de la demande. « Donner » = l'eau et le nutriment limitant offerts par l'étage. Dans l'essai, seule
   l'eau comptait (`partage`, « vers l'étage qui nourrit ») : ajouter le nutriment limitant et vérifier qu'EX-22 tient toujours.
   Depuis le sprint 2, les étages permis suivent le profil de la CELLULE où est la racine, pas celui de la tuile du pied (`racines_possibles`, `sim/engine/boire.py`).
   Cette fonction est en cache illimité, une entrée par espèce : avec trois nombres par plante, le cache grossirait sans fin, à revoir.
2. Gène `profondeur_racines`, en queue de `plants/caracteres.py`, avec sa variabilité et son coût. Il déplace la part vers le milieu et le fond ; son coût est une dépense du bilan (`sim/bilan.py`), jamais un malus direct.
   Modèle : mode `profondeur` de `epic_sous_sol/mesures/uc_dans_moteur_2.py`.
3. Le gène suit les chemins de l'hérédité (graine, bouture, banque de graines, introgression) : ils lisent tous le registre, le vérifier par `test_heredite` et `test_genes_muets`.
4. Voix : une phrase sur ce caractère là où les autres caractères sont racontés (`grep -rn mycorhization sim/*corpus* sim/voix*`).
5. Pots : ni adaptation ni gène, un pot n'a qu'un étage.
## Golden
Il BOUGE (un gène de plus dans les tirages d'hérédité et dans le bilan). Re-figeage annoncé.
## Preuve
Deux carrés de plantain, même eau : un gros arrosage toutes les quatre semaines donne au moins 5 % de racines profondes de plus qu'un petit chaque semaine. Lignées : la profonde gagne sur sable sec, la courte en terre arrosée.
Tick mesuré avec et sans le point 1, trois graines : si l'écart dépasse 3 %, le dire dans `00_etat.md` et arrêter le tronçon là (DEC-17 : la question retourne à Nico).
