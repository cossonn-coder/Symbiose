# 2026-12-25 — Sprint RÉSEAUX FONGIQUES, codé, vérification à venir (epic sous-sol, 5 sur 7)

`/sprint-auto` dans `/epic sous-sol`, 5 tronçons, sans Nico. Golden → `4babb180…` (②, seul re-figeage, annoncé). Population `3540e405…`. Vigueur 137/137. Pont 0.6.56.

## Livré
- ① Quatre réseaux de champignons vivent sous terre et avancent de proche en proche : racines, bois, humus, parasite.
- ② Les plantes nourrissent le réseau de leurs racines, qui leur rend du phosphore. La moutarde n'y a pas part. L'allée est un peu moins pauvre (DEC-44).
- ③ La bêche vide les réseaux. Chaque champignon montre le sien et sort à son moment, un côté du jardin après l'autre (DEC-48).
- ④ Le pont montre les quatre réseaux et ce que la bêche a tranché. Bancs `moutarde_ble`, `moutarde_ble_couvert`, `souches`, `souches_arbres`.
- ⑤ Des fils blancs dans la motte, deux secondes ; l'info-bulle dit de quoi vit le réseau ; quatre cartes F6.

## Mesuré par les codeurs (le testeur juge à part) [graines 42, 7, 2026, une partie chacune, sauf mention]
- Trèfle et bambou de moitié à cinq ans, les autres espèces un peu plus nombreuses.
- Champignons des arbres dix fois plus nombreux, armillaires presque deux fois moins [neuf graines, deux ans] (DEC-49).
- Bêché en mars, le réseau revient sur 47 essais sur 48 ; fin mai, sur 37.
- Après la moutarde, le plantain perd 12 à 25 % de sucres, à cause de l'azote pris (⚠ faux, corrigé le même jour : surtout la paille du blé, qui rend le sien tout l'automne) ; l'absence de champignons le rend pourpre (DEC-50).
- Une souche occupée à fond laisse au parasite 0,38 de sa place, 0,55 si elle l'est à 0,6 ; le jardin plafonne vers 0,5 la première année (DEC-51).

## Appris
- « En mars » se vérifie : le jeu ouvre fin mai par défaut, et deux tronçons ont mesuré la bêche au mauvais moment. Une conclusion fausse a été dite à Nico, puis corrigée.
- Un tirage au sort par coin ne tient pas une promesse sur l'ensemble : trois graines la tenaient par chance, neuf non.
- Rendre une seule cause égale des deux côtés dit d'où vient un effet : la bonne exigence tenait pour une autre raison que prévu.
- Un signe compté par le moteur n'est pas un signe vu : 9 pourpres sur 9 en juillet, presque invisibles à l'écran.

## Reste
Vérification par le testeur, tri des découvertes (`sprint_reseaux_fongiques/00_etat.md`), DEC-48 à DEC-51 à confirmer à la recette.

## Correction 1 (2026-12-25) : EX-23 et EX-29
- **La bêche vide aussi la réserve qui fait les champignons** (DEC-52) : une parcelle bêchée n'en montre plus pendant 90 semaines, 104 pour ceux des arbres.
- **Le réseau ne livre à une plante que le phosphore qui lui manque** (DEC-53) : golden `b15789df…` (avant `4babb180…`), population `cd64e005…` (avant `3540e405…`). La terre s'épuise moins ; le phosphore épargné va au bambou et au trèfle, 130, 220 et 195 bambous au troisième été contre 93, 138 et 130 [sans jardiner, graines 42, 7, 2026, une partie chacune].
- Deuxième vérification : 35 exigences sur 36, EX-26 attend Nico. Sprint conforme.
