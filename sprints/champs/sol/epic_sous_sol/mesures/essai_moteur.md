# Essai complet DANS une copie du moteur — plan (2026-12-23), codé le même jour
**Lu le 2026-12-23 : voir `00_epic.md`, « Dix ans, tout ensemble ».** Option `suivi=espèce,…` : journal par plante, par trimestre.
**Codé** : `mesures/proto_sol.py` (terre, eau, partage, minéraux, froid, réseaux) et les options `sol reseaux fiches allee` de `releve_vraie_vitesse.py`.
Lancer depuis la copie : `python3 -B releve_vraie_vitesse.py <graine> <semaines> riche soleil menu rossolis calme places fiches sol reseaux allee` (référence : `ref`).
**Écarts au plan** : profondeur de racines héritée (DEC-24) PAS dans l'essai ; relief propre à chaque monde = option `terrain`, pas lancée ; réseau du bois = champ actuel du moteur ;
sortie des champignons décalée (DEC-30) et arrosoir de 40 mm (DEC-10) PAS dans l'essai ; pluie d'averse infiltrée à 50 % + 50 % × structure [supposé].
Réglage trouvé pour les réseaux : `AVANCE` 0,25, `BORD` 0,15 ; paie pleine sous 0,6 × l'équilibre en P, un dixième au-dessus de 1,2.
But : vérifier les 30 décisions ENSEMBLE avant de figer. Dix ans, automate éteint, monde `full`, graines 42 / 7 / 2026, un cœur par essai, tous en parallèle.
**À mesurer** : morts de soif des vivaces ; vivaces encore là sur 36 (référence 22 à 25, relève seule 29 à 33 [dix ans, n=3 graines]) ; pieds de trèfle, bambou, achillée, ortie ;
arbres ; semaines gorgées et sèches par nature de sol ; part des plantes limitées en N, P, K ; calcul total contre la référence (DEC-3 : +20 % au plus).

## Copie de travail
`git archive 7a3bf107 data/code | tar -x -C <copie>`, puis dans la copie `patch -p0 < sprints/champs/eau/sprint_eau_du_sol/mesures/prototype.diff` (chemins sans `a/ b/`, donc `-p0`).
Le jeu actuel (HEAD) a 47 fichiers de plus (vigueur), même golden. Pas de numpy dans le moteur. Lancer avec `setsid nohup nice`, un guetteur de fin en arrière-plan.
Écrire un seul module `proto_sol.py` (remplacements à chaud), chargé par une option `sol` de `releve_vraie_vitesse.py`, qui porte déjà toute la relève.

## Ce que fait `proto_sol.py`
1. **Cellules** en coordonnées monde (`origin_*_cm // 50 + r, c`) : tuiles, allées, ceinture créées à la demande, maison interdite. Modèle : `racines()` et `hors()` de
   `sprint_racines_sous_terre/prototype/essai_partage.py` (racines denses au pied, poids `max(.05, 1 - d/r)`, liste gardée tant que la plante ne grandit pas).
2. **Eau en mm** (`mesures/colonne_eau.py`, partie E, rythme 0,5) : `eco.humidite` RESTE l'état du haut (échelle 0 à 3), convertie par une droite en deux morceaux :
   0,10 = 0 mm ; `capacite_champ(r, c)` = réserve utile du haut ; 3,0 = réserve × (1 + gros pores). Ce que le reste du moteur ajoute ou retire est donc repris.
   Milieu et fond : deux tableaux neufs en mm. Profil par tuile (surface, milieu, fond) tiré de la graine du monde (DEC-5, DEC-6).
   - Remplacer `tick_hydrology` des tuiles (pots inchangés : `drainage_override` non nul). Pluie : 35 mm si `pluie_event > 0`, 0 si négatif, 7 sinon ; relief, structure, toit et égout gardés
     (égout × 35/0,146). Excès : descend d'étage en étage, jamais sous une nappe (`sous_nappe` : mare, source, rive), où milieu et fond sont pleins. Trop-plein du haut → `eau_surface`, comme aujourd'hui.
   - Évaporation de la terre : `etp(semaine)` × 0,5 × (0,15 + 0,85 × terre nue éclairée), freinée par couverture et paillis, sans descendre sous 40 % de la réserve du haut (l'air n'assèche que 10 à 15 cm).
   - `drainage_last` = eau descendue, ramenée à l'échelle actuelle : le lessivage d'azote la lit. L'azote lessivé va au milieu au lieu de disparaître.
3. **Prélèvement partagé** (remplace `CroissanceMixin._apply_uptake`, une seule fois par semaine) : demande d'une plante = `etp` × 0,5 × 0,85 × surface de feuillage (partagée si les couronnes se
   recouvrent) × lumière × `facteur_transpiration`. Offre d'un étage = min(1, eau / moitié de la réserve). Part servie = min(1, somme / 0,5). Toutes les demandes d'abord, puis service au prorata.
   La satisfaction `s` (0 à 1) est gardée sur la plante.
4. **Ce que la plante ressent** : `eau_percue` (`sim/engine/racines.py`) rend une humidité équivalente tirée de `s`, puis × racines restantes. Lue par `bilan.f_eau` (rampe de 0,15 à 0,30 / tolérance),
   `embolie` (seuil 0,075 / tolérance), `feuille.HUM_CONFORT` (0,5), `drought_memory`. L'excès d'eau continue de lire `hum_sol` du haut (`HUM_NOYE` 2,6).
   ATTENTION : aujourd'hui une plante n'a soif que sous 0,30, soit presque sol vide ; avec `s` elle a soif dès la moitié de la réserve (FAO 56).
5. **Racines par étage** : table de l'étude §6 (31 espèces), herbe 69/28/3 et arbre 50/38/12 par défaut, consoude 40/35/25. Adaptation (DEC-17) : +2 % par semaine vers l'étage qui donne, borné à
   ×0,5 et ×1,5 [supposé]. Étage gorgé ou roche : pas de racines pour qui ne tolère pas.
6. **Minéraux** : haut = champs actuels ; milieu et fond = réserves neuves, pauvres en azote, mieux pourvues en potassium [supposé]. `nutrition_plante` lit les trois étages au prorata des racines
   (patron `nut()` de `essai_partage.py`).
7. **Froid et phosphore** (DEC-28) : prise du P × rampe de 0,3 à 5 °C jusqu'à 1 à 13 °C [plancher supposé], sur `temperature_sol`.
8. **Quatre réseaux** (DEC-19 à 23) : une grille monde chacun. Racines : payées selon le besoin de P (`essai_paie_selon_besoin.py`, `MYCO_P_BONUS` 1,5), rien des Brassicacées, extension de
   proche en proche en 17 à 28 semaines par parcelle. Bois et parasite se disputent les souches ; humus à part. Les lecteurs actuels de `mycelium` : `uptake.py`, `racines.pression_parasite`,
   `perception.sample_carpophores`, liant et décomposition.
9. **Relève** : options `riche soleil menu rossolis calme places` + âge des premières graines PAR ESPÈCE (l'essai a mis un an à toutes) + besoin de lumière du trèfle + stolons du fraisier.
Les places d'arbres : la levée lit déjà `couverture_sol` (tapis bas), jamais la couronne.

## Ordre conseillé (chaque pas se mesure seul, essai court de deux ans d'abord)
1 à 4 (terre et eau) → 5 et 6 → relève par-dessus → 7 et 8 → dix ans × 3 graines avec tout, contre `releve_dix_ref_*.txt`.
Si le calcul dépasse +20 % : d'abord regrouper les étages (une seule passe par plante), ensuite reposer DEC-17 à Nico, comme elle le prévoit.
