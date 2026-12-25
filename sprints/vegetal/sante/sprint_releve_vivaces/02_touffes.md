# 02 — Les touffes qui courent (joué EN PREMIER ; golden re-figé, annoncé)
**But** : EX-36, et le frein d'EX-35. Conception, points 3 (la part des pousses), 4 et 5.
## À faire
0. **Le script de mesure** (voir « Mesurer » de `00_etat.md`), puis la photo du départ : trois ans, trois graines.
1. **Découper les fiches** : `plants/species/cultivees.py` (394) et `sauvages.py` (391) sont au ras des 400 lignes de code. Les scinder d'abord, sans rien changer : golden identique, à part.
2. **Traits neufs des fiches**, neutres par défaut, avec leur source ou « supposé » : vitesse en cm par an, stolons par an, « passe sous l'allée », lumière qu'il faut au sol, phosphore qu'il faut. Les deux derniers servent aussi aux graines (01).
   - **La vitesse est un trait à part, pas `clonal_mode`.** Ortie, achillée, armoise, lierre, thym, myrtille, sphaigne et rossolis ont `clonal_mode = "none"`, et EX-36 fait courir l'ortie. Changer `clonal_mode` toucherait `taux_graines`
     (`instance.py` 455), le signe des rejets (`sim/signes_caracteres.py` 81) et une clé du pont (`serialize.py` 205). Le laisser ; `clonal_radius_cm` et `clonal_interval` gardés pour mémoire.
   - Vitesses de l'essai : table `VITESSE` de `releve_vraie_vitesse.py`, plus trèfle 30, fraisier 60, violette 15, rossolis 15. Stolons : trois pour le fraisier, quatre pour le trèfle.
   - Lumière : table `SOLEIL`, trèfle compris. Phosphore : ortie, rien sous 0,6, plein à 1,1.
3. **Le clair au sol** : une moyenne par parcelle de la lumière d'avril à octobre (**semaines 3 à 32**, la semaine 1 est le 20 mars), la saison passée comptant pour un tiers. Une lecture par semaine de `eco.lumiere`, déjà en mémoire.
   **L'essai s'est trompé de saison** : il lisait les semaines 14 à 40, du 20 juin à Noël. Ses seuils `SOLEIL` sont donc à revérifier sur la vraie saison.
   Première saison : l'ouverture est en semaine 10, tant que rien n'est relevé la graine passe, comme dans l'essai.
4. **`emettre_ramets`** : une fois par an, au printemps, dans une semaine propre à chaque touffe (hash). Une touffe lente en fait une tous les deux ou trois ans, à 40 cm au moins. Modèle : `touffes` dans `releve_vraie_vitesse.py`.
   Remplace la cadence en semaines ; garder l'ancien code en commentaire. Nouveau fichier `sim/releve.py` si `clonal.py` gonfle ; le 01 y mettra les graines.
5. **Conditions** : mère en place depuis un an (`age_years`), feuillage d'au moins 0,3, place en surface, besoin de lumière ou de phosphore, aucune plante de la même espèce à moins de 32 cm.
   Le feuillage remplace la porte `CLONAL_VIGUEUR_SEUIL` ; la bouture lit la même constante (`sim/actions/bouture.py` 48), à ne pas retirer.
   Phosphore : `eco.p`, l'étage du haut. À l'ouverture il vaut environ 1,2 sur l'argile, 1,0 sur la terre, 0,6 sur le sable, et tombe à 0,79-0,83 de cela au troisième été [graines 42, 7, 2026] : l'ortie se resserre avec les années, à vérifier.
6. **Traverser** : bambou, ortie, menthe et framboisier ressortent sur la tuile d'en face, au plus 1 m plus loin ; trait de la fiche, pas liste dans le code. Rien sous la maison : `SousSol.sous_maison(x_cm, y_cm)`.
   La pousse qui change de tuile passe par le **tampon du monde** (`00_etat.md`). La comparer aussi aux pieds de la même espèce de la tuile d'arrivée.
7. **Couper** : `becher` au bord coupe les pousses qui passent par là dans l'année. Pas de nouveau geste. La date est déjà gardée : `eco.coupes[r][c]`, semaines depuis le dernier coup de bêche, `None` si jamais
   (`fields/sous_sol/reseaux.couper`, vieilli par `sorties.sortir`). La lire, ne pas en créer une seconde.
   - **Condition `<= 52`, pas `< 52`** : le compteur vieillit d'un cran à l'étape 8d, avant les pousses (9e). Avec `< 52`, bêcher chaque année à la même semaine laisserait un trou d'une semaine.
   - Regarder toutes les parcelles que traverse le trait mère → pousse, celle de la mère comprise, **sur les deux tuiles**, pas seulement celle d'arrivée.
8. **Rossolis** : rosettes filles, 15 cm par an [supposé]. Le figuier garde ses rejets de souche (`sim/souche.py`).
9. **Régler sur deux ou trois ans**, contre la photo du départ : au plus 100 pieds et un tiers des plantes par espèce à la fin de chaque année (EX-35), trèfle et menthe toujours là (EX-33), soif à la mi-juillet.
   - Le bambou monte depuis les trois profondeurs, et il a soif : 64 pieds sur 96 [graine 42, an 4, avant les champignons]. L'essai, qui le freinait, ne donnait que 2 à 6 % de plantes en soif [cinq ans, n=3 graines].
   - Le phosphore que le réseau épargne va au trèfle et au bambou, pas aux autres (DEC-53) : tout le frein est à faire ici.
   - **Freiner le trèfle sans le perdre** : dans un essai il est tombé à 2 à 7 pieds [dix ans, n=3 graines] ; seul et sans graines, sa colonie ne tient que 7 fois sur 12 à six ans [une partie par graine]. Sa recrue directe reste en place jusqu'au 01.
## Golden
**Re-figé, certain** : le smoke a un trèfle, qui y fait 142 pousses et finit à 94 pieds. Population : possible, par l'achillée qui se met à courir. Le découpage des fiches et le script, eux, ne changent rien.
## Preuve
Trois ans, trois graines, et cinq ans pour les traversées : bambou, ortie, menthe et framboisier passent au moins une fois ; aucune fois avec une bêche au bord chaque printemps. Test neuf : même résultat si on renverse l'ordre des tuiles.
`test_dormance_clonale`, `test_rejets_souche`, `test_figuier_realiste`, `test_trefle_cycle` (quatre ans, trois mondes, DEC-54), `test_bouture` verts ou écart expliqué.
`test_dormance_clonale` compte des framboisiers sur une plante sans âge : lui donner un an (`age_years`), pas relâcher la règle.
