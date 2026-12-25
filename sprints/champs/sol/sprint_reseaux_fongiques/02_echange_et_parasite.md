# 02 — L'échange et la dispute des souches (golden re-figé, annoncé)
**But** : le réseau compte pour la plante, la moutarde s'en passe, le parasite trouve à qui parler. Conception, points 4 à 6.
## À faire
1. **La plante paie** : `sim/bilan.part_racinaire` (165) suit le besoin de phosphore, sur le modèle de `part_racinaire` dans `proto_sol.py` (345). Deux appelants : `bilan()` (188) et `semaine_bilan` (253).
   - **Quel phosphore lire** : la part reçue SANS plafond et SANS le bonus du réseau, froid compris. Celle de `nutrition_sentie` ne convient pas : plafonnée à 1, le besoin ne descendrait jamais sous 0,4 au lieu de 0,1 ; bonus compris, la plante cesserait
     de payer dès que le réseau la sert. La ranger dans un champ à part de la plante ; ne pas allonger le tuple `nutrition_sentie`, il est déplié à plusieurs endroits (`prelevement.py` 169, `test_pourpre`).
   - Sans nourriture lue (pot, plante née cette semaine) : la formule d'aujourd'hui.
   - À savoir : au jardin, presque toutes les plantes manquent de phosphore en automne et en hiver (tableau de `00_etat.md`). La paie sera donc pleine la moitié de l'année ; elle ne baisse qu'au printemps et en terre riche.
2. **Le compte des sucres** : `plant.part_racinaire` reste le total payé ; ranger à côté la part du réseau ; `_apply_exudates` (`sim/engine/apports.py` 88) ne verse au microbiome que le reste. Rien ne se dépense deux fois.
   Le proto comptait double (tout au microbiome ET sa part au réseau) : ses chiffres ne disent rien de la vie du sol.
   **La vie du sol y perdrait 13 à 14 % en deux ans** [simulé, graines 42, 7, 2026, une partie chacune], et aucune décision ne le demande. Mesurer, puis recaler `EXSUD_REGIME_REF` (`apports.py` 31) dans le même re-figeage pour retrouver le microbiome
   d'avant (tableau de `00_etat.md`) : ce réglage a déjà servi à cela au « stress au bilan ». S'il reste un écart, l'écrire dans `00_etat.md` sous « À DIRE À NICO ».
3. **Le réseau rend** : `myco_effectif` reste la source unique, mais lit le réseau des RACINES. À basculer par UN seul point, une lecture de `SousSol` qui rend `mycelium` pour un pot :
   - `fields/sous_sol/cellules.py` : `chimie` (250), `richesse` (281, garder l'ordre du tuple), `facteurs` (par `facteurs_sol`, `uptake.py` 119 ; hors tuile elle rend 0 aujourd'hui, elle doit rendre le vrai réseau) ;
   - `sim/engine/boire.py` 85, `sim/engine/racines.py` 193 ; et, par ces lectures, `prelevement.py` 65, 84, 90, `nutrition_plante.py` 98 et 131, `vigueur_plante.py` 92-99.
4. **`MYCO_P_BONUS`** (`fields/ecofields/constants.py` 983) sert à la pleine terre ET aux pots : en faire deux constantes, 1,5 en pleine terre, 0,4 en pot. `plant_uptake` (`uptake.py` 236) ne sert plus qu'aux pots (`world/container.py` 311 et 321). Commentaire et source à jour.
5. **Non-hôtes** : la famille est dans la fiche du réseau (`Brassicaceae`), jamais dans le code des plantes. Une seule fonction rend le gène vu par le réseau, 0 pour un non-hôte ; l'appeler partout où l'on écrit
   `myco_effectif(…, plant.gene("mycorhization"))`, six endroits : `grep -rn myco_effectif`.
6. **Parasite** : `pression_parasite` (`sim/engine/racines.py` 112) lit le réseau du parasite et reste une pure lecture ; la mémoire de l'hôte affaibli est écrite au 01. Un arbre sain n'est jamais touché.
7. **Bois** : `mycelium` avance aussi depuis ses voisines, dans l'avancée des réseaux (cellules du monde) et pas dans `tick_mycelium`, qui ne connaît qu'une tuile. Il prend au parasite jusqu'à 70 % d'une souche.
## Avant de figer : le pommier du bord et le pourpre (DEC-44, DEC-45)
Méthode et chiffres dans `sprint_nourriture_racines/00_etat.md`, en tête. `full`, graines 42, 7, 2026.
- **Pommier de la tuile S** : nourriture au plus bas en cinq ans (0,56, 0,55 et 0,55 avant ce sprint) et `growth_factor` la cinquième année (0,71, 0,70 et 0,76) [une partie par graine]. S'il reste sous 0,6 sur une graine, l'allée passe de 0,4 à 0,6 **pour les
  minéraux seuls** : `TERRE_HORS_TUILE[ALLEE]`, `fields/sous_sol/cellules.py` 43, `(0.7, 0.4)` devient `(0.7, 0.6)`. À faire dans CE re-figeage : le golden a des cellules hors tuile. EX-5 se rejoue alors, et `test_mineraux` 219 est à relire.
- **Pourpre** : part des plantes pourpres au deuxième été, avec et sans trèfle ni bambou (51, 42 et 56 % avec, 14, 5 et 12 % sans) ; part qui le MONTRE en début de printemps (38, 33 et 54 % l'an 2, 86, 83 et 84 % l'an 3) [une partie par graine].
  Si rien ne baisse, l'écrire sous « À DIRE À NICO » ; ne rien régler.
## Avant de figer aussi : la vitesse du réseau des racines (EX-25, relevé du 01)
Au 01, une moitié de tuile vidée en mars ne revient en 40 semaines que sur 12 tuiles sur 24 [`full`, graines 42, 7, 2026, une partie chacune], en 11 à 23 semaines sur celles-là. Ailleurs, la terre sèche le retient. EX-25 veut le rang du bord à la moitié
du côté intact entre 12 et 36 semaines, et avant le troisième rang. **À partir de ce tronçon le réseau nourrit les plantes : sa vitesse entre dans le golden, elle se règle donc ICI, pas au 03.**
- Essayer d'abord l'eau : `EAU_PLEINE` (`fields/sous_sol/reseaux.py`, 0,8) ; une terre où les plantes boivent encore ne devrait pas presque arrêter les champignons. Garder « un haut sec l'endort ». Puis `BORD`. Garder 17 semaines environ au mieux (DEC-23).
- Relever sur les 24 tuiles, moitié vidée en semaine 10 à 13, plantes en place : combien reviennent, en combien de semaines, et pourquoi pas les autres. Un coin sans plante n'a pas à revenir. Ne pas toucher à l'exigence ; si une tuile plantée reste hors
  des bornes, l'écrire sous « À DIRE À NICO ».
## Golden
Il BOUGE (sucres, prise de P, bois, et l'allée si elle change). Re-figeage annoncé, le seul du sprint ; population et vigueur aussi s'ils bougent, avec leur raison.
## Preuve
Dans le moteur, trois graines : EX-28, EX-29 et EX-45 au niveau des tests (l'essai donnait 12 % de réserves en moins pour l'arbre affaibli [26 semaines, 5 arbres, graine 42]). Rejouer EX-20 : le pourpre part en terre riche **et reste en terre pauvre** la
semaine 20 ; un bonus de 1,5 pourrait l'effacer des deux côtés. Cinq ans : plantes et tick du même ordre ; et où en est le parasite sans forêt (graine 42).
Verts, ou écart expliqué : `test_mycelium`, `test_parasite` (il impose `mycelium` à 0,4 : lui faire imposer le réseau du parasite), `test_maladies_racines`, `test_inoculum`, `test_campagnol_uptake`, `test_caracteres_sol`, `test_bilan`, `test_vieillesse_cycle`,
`test_racines_donnent`, `test_racines_vivantes`, `test_genes_muets`, `test_sous_sol`, `test_mineraux`, `test_pourpre`, `test_conteneur`.
