# 02 — Les touffes qui courent
**But** : EX-36. Conception, points 4 et 5.
## À faire
1. `emettre_ramets` : une fois par an, au printemps, dans une semaine propre à chaque touffe (hash). Vitesse en cm par an, trait de chaque fiche ; une touffe lente en fait une tous les deux ou trois ans, à 40 cm au moins. Modèle : `touffes`
   dans `releve_vraie_vitesse.py`. Remplace la cadence en semaines ; garder l'ancien code en commentaire.
2. Conditions : mère en place depuis un an (`age_years`), feuillage d'au moins 0,3, place en surface, besoin de lumière ou de phosphore du tronçon 01, aucune plante de la même espèce à moins de 32 cm.
3. **Traverser** : bambou, ortie, menthe et framboisier ressortent sur la tuile d'en face, au plus 1 m plus loin ; trait de la fiche, pas liste dans le code. Rien sous la maison.
4. **Couper** : `becher` au bord coupe les pousses qui passent par là dans l'année. Garder la semaine de coupe par parcelle ; pas de nouveau geste.
5. Stolons par pied : trois pour le fraisier, quatre pour le trèfle. Rossolis : rosettes filles.
   Ces nombres viennent d'un essai d'avant le sprint 1. Depuis, le trèfle est tombé de 193 à 117 pieds en l'an 5 [n=6 graines, 1 partie chacune] et la menthe s'éteint à la graine 1 [n=1 partie], cause non cherchée ; la pression des
   herbes sauvages est passée de 0,30 à 0,07. Compter trèfle et menthe AVANT de régler (EX-33, EX-35).
   **Le bambou, lui, a explosé au sprint 2** : 97, 118 et 101 pieds à cinq ans, contre 68, 13 et 0 au départ de ce sprint [graines 42, 7, 2026, 1 partie chacune] ; EX-35 en permet 100. Beaucoup ont soif : 64 sur 96 [graine 42, an 4].
   En soif à la mi-juillet, tout le jardin : 20, 14 et 7 % des plantes en moyenne, 1 à 29 % selon l'année [cinq ans, mêmes graines], pour 2 à 6 % dans l'essai [cinq ans, n=3 graines], qui freinait déjà bambou et trèfle. Lien probable, pas isolé :
   relever pieds et soif avant et après ce tronçon.
   **Depuis le sprint de la nourriture** (tri du 2026-12-25, EX-35) : 630, 481 et 528 plantes à cinq ans [graines 42, 7, 2026, une partie chacune]. Au deuxième hiver, 466, 521 et 501 en feuilles contre 448, 480 et 424 si la terre froide ne
   retenait pas son phosphore, surtout du trèfle [mêmes graines], cause non cherchée. Tous les comptes ci-dessus sont d'avant : les refaire avant de régler.
   **Et depuis les champignons** (réseaux 02, 2026-12-25) : 413, 333 et 381 plantes à cinq ans, dont 192, 128 et 222 trèfles et bambous [mêmes graines, une partie chacune]. Le frein est peut-être déjà fait en partie : ne régler que ce qui dépasse encore EX-35.
6. `clonal_mode` et `clonal_interval` sont lus ailleurs (`plants/base/instance.py` 419, outils) : les passer en revue avant de retirer quoi que ce soit. Le figuier garde ses rejets de souche.
## Golden
Annoncé re-figé si une traçante vit dans le smoke ; sinon inchangé.
## Preuve
Cinq ans, trois graines : bambou, ortie, menthe et framboisier passent au moins une fois ; aucune fois avec une bêche au bord chaque printemps ; aucune espèce au-dessus de 100 pieds. `test_dormance_clonale`, `test_rejets_souche`,
`test_figuier_realiste`, `test_trefle_cycle` verts ou écart expliqué.
