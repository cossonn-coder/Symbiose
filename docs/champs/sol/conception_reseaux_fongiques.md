# Conception — quatre réseaux de champignons
**Figée le 2026-12-23** (accord de Nico sur l'epic Sous-sol). Sprint : `sprints/champs/sol/sprint_reseaux_fongiques/`. Prolonge `conception_mycelium_interconnexions.md`.
Décisions : DEC-19 à DEC-23, DEC-30, DEC-53 (`epic_sous_sol/dossiers/05_champignons.md`, sources comprises). Exigences : EX-23 à EX-31, EX-45 ; EX-20 à rejouer.

## Ce que ça change
Un seul champ faisait tout. Il y a maintenant quatre réseaux, qui avancent de proche en proche : celui des racines, celui du bois, celui de l'humus, et le parasite. La plante paie le sien quand elle manque de phosphore, et il
lui en rend. La moutarde ne le nourrit pas. La bêche le coupe, et il revient depuis le bord intact. Chaque champignon visible montre SON réseau, à son moment.

## Le modèle (essayé dans `epic_sous_sol/mesures/proto_sol.py`, `pousser_reseaux`, `part_racinaire`, `pression_parasite`)
1. **Une fiche par réseau** : ce qu'il mange, qui ne l'héberge pas, sa vitesse, contre qui il se bat, ses moments de sortie. En ajouter un = ajouter une fiche.
   | Réseau | Mange | Se bat contre |
   |---|---|---|
   | racines | les sucres versés par les plantes hôtes | personne |
   | bois | le bois mort (champ `mycelium` actuel, qui garde ses effets) | le parasite |
   | humus | `om_active` | personne |
   | parasite | les racines d'un hôte affaibli, un temps ; les souches et le bois mort | le bois |
2. **Avancée** par semaine et par cellule, en lisant l'état de la semaine d'avant : `+ 0,25 × nourriture × eau × chaleur × (1 − m) × (m + 0,15 × meilleure voisine + 0,0005)`, `− 0,03 × m × (1 − nourriture) × (0,3 + 0,7 × chaleur)`.
   Une parcelle bêchée est regagnée en 17 semaines au mieux [n=3 graines], dans la fourchette de DEC-23. Le dernier terme est celui des spores [durée supposée].
   **Réglé au tronçon 02** : 0,10 au lieu de 0,15 pour la voisine, et l'eau ne freine plus au-dessus de 0,3 d'humidité au lieu de 0,8. Regagnée en 20 semaines au mieux [calcul]. Mesures dans `sprint_reseaux_fongiques/00_etat.md`.
3. **Partout où il y a des racines** : allées et ceinture comprises, en cellules du monde. Haut du sol seulement (0-20 cm).
4. **L'échange** : la plante verse la moitié de sa part racinaire quoi qu'il arrive ; l'autre moitié suit son besoin de phosphore (pleine sous 0,6 de l'équilibre, un dixième au-dessus de 1,2) et la présence du réseau.
   En retour, la prise de P monte jusqu'à × 2,5 (`MYCO_P_BONUS` 0,4 → 1,5), **à la mesure de ce qui manque encore** (DEC-53, correction 1) : × (1 + 1,5 × réseau × part de phosphore que la plante n'a pas trouvée la semaine d'avant, réseau compris). Rassasiée, elle prend son besoin et rien de plus ; les mains vides, elle est servie comme avant. Une plante jamais mesurée, tout juste née ou sortie de son pot, reçoit toute l'aide une semaine.
   La paie et la livraison ne lisent donc pas le même nombre, et c'est voulu. La plante **paie** selon ce que la terre SEULE lui donne : si l'aide comptait, elle cesserait de payer dès qu'on la sert et perdrait son réseau. Le réseau **livre** selon ce qui manque une fois son aide comptée : réglé lui aussi sur la terre seule, il livrait encore à des plantes déjà servies, et des plantains serrés vidaient le dessus en un été. Tant qu'il manque du phosphore, la plante offre au moins 0,4 de la paie pleine ; au-dessus de l'équilibre, elle ne reçoit plus rien et garde un petit reste de paie.
   Les pots n'ont pas ce réglage, ni un bac dont les racines sont descendues dans la terre.
5. **Moutarde et toute sa famille** : ne versent rien au réseau, n'en reçoivent rien (DEC-21).
6. **Le parasite** ne mord qu'un hôte affaibli. La forêt de la ceinture le garde toujours. Les champignons du bois lui prennent jusqu'à 70 % des souches (DEC-22).
7. **Sorties** (DEC-30) : chaque fiche dit la chaleur, l'eau, le délai après la pluie et la réserve qu'il faut. Une sortie vide la réserve. Le délai varie d'un coin à l'autre du jardin, par hash de la graine.
   **Réglé au tronçon 03** (`fields/sous_sol/sorties.py`) : le jardin a trois côtés, vus de son centre ; chacun sort une semaine sur trois, s'il a plu depuis la dernière fois, soit 0 à 2 semaines de délai. C'est donc l'endroit qui a son délai, pas la fiche. La réserve se compte par réseau et par coin de 3 m. **La bêche la vide aussi**, là où elle coupe et là seulement (correction 1) : la réserve est dans les fils. La parcelle la refait au rythme d'une sortie, 90 semaines pour l'humus, 104 pour les arbres.
   Un délai tiré au sort coin par coin ne suffisait pas : après trois semaines de pluie, tout sortait ensemble.
8. **Qui montre quoi** : pleurote, hypholome, collybie = bois ; coprin, rosé des prés, clitocybe, psilocybe = humus ; cèpe, amanites, morille = racines des arbres ; armillaire, polypore = parasite. Le réseau des herbes ne se voit jamais.

## Coût
Estimé à 3 à 6 % de tick [jamais isolé, compris dans le total de l'essai]. À mesurer au tronçon 01 ; au-delà de 6 %, ne parcourir que les cellules vivantes et leur bord.

## Ce qui n'est PAS ici
Écrans et textes du carnet (`sprint_lire_sous_terre`), parasite à dix ans (EX-32, `sprint_releve_vivaces`).
