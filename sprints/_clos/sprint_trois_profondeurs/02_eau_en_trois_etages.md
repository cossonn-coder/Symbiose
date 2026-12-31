# 02 — L'eau en trois étages (golden re-figé, annoncé)
**But** : la terre garde l'eau, l'excès descend et sort par le fond. EX-9, EX-13, EX-14, EX-16 (jugées après le 03 et le 05, préparées ici).
- EX-9 : sans pluie des semaines 12 à 24, le haut passe sous 0,3 avant que le milieu passe sous 0,6 ; le fond reste au-dessus de 0,7. (1 = réserve pleine.)
- EX-13 : en juin, juillet et août des ans 2 et 3, au plus 10 % des parcelles ont le haut au-dessus de 1,2, hors tuile de la mare et hors profils à roche.
- EX-14 : après quatre semaines de pluie, le haut repasse sous 1 : sable ≤ terre ≤ argile, l'argile au moins une semaine après le sable.
- EX-16 : les deux rangs côté rivière gardent au moins 90 % de l'eau du haut du reste de leur tuile, moyenne de l'an 2 (graines 7 et 2026).

## D'abord : rallumer les deux tests qui gardent la terre gorgée et la sécheresse (D199)
`tests/bancs/test_edaphique.py` et `test_climatique.py` s'arrêtent avant de vérifier : le basilic du banc meurt de froid en semaine 3. Changer SEULEMENT la semaine de départ passée à `run_banc` (`week_depart=`) : `asphyxie_argile` 10, `ombre_dense` 10,
`secheresse_sable` 40, `acclimatation` 41 (au lieu de 42), `carence_npk` 10. Aucune attente ne change : tout passe, sauf une vérification de `carence_npk` (`n < 0,3`), qui reste rouge (voir `00_etat.md`) [essayé le 2026-12-24, graine des bancs].
Fenêtres étroites : 39 à 41 pour `secheresse_sable`, 41 seule pour `acclimatation`. À faire et à lancer AVANT de toucher à l'eau, résultat noté dans `00_etat.md` (le codeur ne commite pas). Si l'eau neuve les refait tomber, dire pourquoi ; `secheresse_sable` sera remis en scène au 03.

## À faire
1. **`fields/sous_sol/eau.py`** : conversions, réserves, descente. Constantes en tête, avec leur source ou « supposé » :
   ```
   RYTHME = 0.5                                                  # DEC-9, le SEUL réglage de vitesse
   EPAISSEUR_CM = (20, 40, 140)
   MM_PAR_CM = terre 1.40, argile 1.24, sable .88, roche .10     # table AFES ; roche supposée
   PART      = terre .8,  argile .5,  sable 1.0, roche .5        # part de l'excès qui descend par semaine [supposé]
   TROUS     = terre .6,  argile .35, sable 1.0, roche 1.0       # gros pores, part de la réserve [supposé]
   CAPACITE_CHAMP = terre 1.9, argile 2.2, sable 1.3, roche 1.5  # réserve pleine, sur l'échelle 0-3. N'EXISTE PAS au moteur : à créer
   etp(s) = 16.9 - 13.6*cos(2π(s-43)/52) - 2.0                   # mm par semaine, s = semaine de l'année ; × RYTHME
   ```
   Le haut, par parcelle : `cc = CAPACITE_CHAMP[sol] + 0,2·min(1, om_stable/5) + 0,1·min(1, epaisseur_sol/EPAISSEUR_NORM_REF)` ; réserve `R = 20·MM_PAR_CM[sol]·cc/CAPACITE_CHAMP[sol]` ; gros pores `T = R·TROUS[sol]`.
   `en_mm(h)` = 0 si h ≤ 0,1 ; `(h-0,1)/(cc-0,1)·R` si h ≤ cc ; sinon `R + (h-cc)/(3-cc)·T`. `en_h` = l'inverse, plafond 3,0.
   Milieu et fond : réserve `K = MM_PAR_CM·EPAISSEUR_CM`, plafond `M = K·(1+TROUS)`.
2. **Une semaine d'eau, par parcelle**, dans cet ordre (`w`, `w1`, `w2` en mm) :
   ```
   pluie  : 7·RYTHME de fond (0 si "Sécheresse") + 28·RYTHME·(1 - RELIEF_APPORT_COEF·topo)·(0,5 + 0,5·structure) si averse ; 0 sous un toit ; égout du toit : apport·35/0,146·RYTHME
            averse = "Pluie prolongée", "Orage" ou "Neige" ; topo = (altitude - ALT_BASE)/ALT_AMPLITUDE
   air    : nu = etp·RYTHME·(0,15 + 0,85·(1-couverture)·lumière)·(1 - 0,7·paillage)·min(1, w/(0,5·R)) ; w -= min(nu, max(0, w - 0,4·R))
   nappe  : (source, rive poussée, marais) w1 = M1, w2 = M2, rien ne descend. Sinon, du bas vers le haut :
            w2 -= max(0, w2-K2)·v2 ; q = min(max(0, w1-K1)·v1, M2-w2) passe du milieu au fond ; q0 = min(max(0, w-R)·v0, M1-w1) passe du haut au milieu
            v2 = PART[fond], v1 = min(PART[milieu], PART[fond]), v0 = min(PART[haut], PART[milieu])
   trop   : si w > R+T : eau_surface += (w-R-T)/T·(3-cc), et w = R+T
   ```
   - **Décider de l'averse sur le NOM de l'événement**, pas sur le signe de `pluie_event` : Tempête et Grêle ont un petit apport positif dans `PLUIE_APPORT`, la Neige n'en a pas.
   - `tick_hydrology` ne reçoit aujourd'hui ni ce nom ni la semaine de l'année : deux paramètres à ajouter, passés par `sim/engine/passe_milieu.py` (étape 3).
   - `soil_memory` et l'épaisseur ne retiennent plus d'eau à part (l'humus et l'épaisseur sont dans `cc`) ; ciel, vent et température du sol ne pèsent plus sur l'évaporation des tuiles : `etp` porte la saison, comme dans l'essai.
3. **`tick_hydrology` des tuiles l'appelle.** `drainage_override` non nul (pots, bacs) : ancien calcul, au bit près. Garder l'ancien code des tuiles en commentaire, pour mémoire.
4. **`drainage_last`** = `q0/10·DRAINAGE_PERTE_REF` (10 mm = lessivage plein) : `matiere_organique.py` la lit sans changement. L'azote emporté reste perdu jusqu'au sprint suivant.
5. **Bornes à changer** :
   - `tick_berge` (`fields/ecofields/bordure.py`) : quand la rivière tire (`delta < 0`), elle ne prend que l'eau au-dessus de `cc` (DEC-11). Quand elle pousse, noter la parcelle dans `eco.nappe_berge` (vidé à chaque passage).
   - Nappe = `eco.sources`, `eco.nappe_berge`, et `eco.marais_etat` SEULEMENT sur une tuile qui a une source (corrigé le 2026-12-24 : la conception ne cite que mare, source et rive ; ailleurs un marais n'est qu'une terre trop pleine, elle se vide).
   - `BASE_RAIN` et `PLUIE_APPORT` alimentent encore la tonne (`sim/tonne.py`) et l'égout (`sim/atelier_milieu.py`) : garder leurs unités, convertir à l'entrée du sol.
6. **Milieu et fond** : deux grilles par tuile, en mm, pleines (`K`) à l'ouverture. Des listes simples, PAS des `GridField` : `cmd_fields` expose d'office tout `GridField` sous son nom, en mm, alors que le pont doit rendre une part de réserve.
   À l'ouverture de `full` et `propre`, le haut part à `cc` ; tuile de la mare : l'eau d'aujourd'hui, plafonnée à `cc` hors marais. Golden et bancs gardent l'eau qu'ils demandent.
7. **Terre hors tuile** (`fields/sous_sol/cellules.py`) : part de réserve = moyenne des tuiles reliées, étage par étage, × `f` en haut et `(1+f)/2` dessous (`f` = part d'eau de `TERRE_HORS_TUILE`), plafond 1,6 ; réserves 28, 56 et 196 mm.
   Recalculée chaque semaine par `avancer_semaine`, comme `h["eau"]` aujourd'hui : une cellule née d'une simple lecture (voix, champignon) vaut alors la même chose que les autres, et regarder le jardin ne le change pas (EX-1).
   `h["eau"]` reste le haut, sur l'échelle 0-3 : `facteurs`, `service.py` et `depots.py` le lisent ainsi.
8. Les plantes boivent encore en haut seulement dans ce tronçon : elles auront soif plus tôt ou plus tard qu'il ne faut. Ne RIEN recalibrer pour cela.

## Golden
Il BOUGE largement (eau de chaque parcelle). Re-figeage annoncé, population et vigueur aussi si elles bougent ; donner l'eau moyenne avant et après.

## Preuve
- Bilan du calcul d'eau seul (les autres écrivains de l'eau du haut sont listés dans `00_etat.md`) : ce qui entre = ce qui sort + ce qui reste, à 0,001 mm près par parcelle.
- Sable, terre et argile gorgés quatre semaines : le sable s'égoutte d'abord, l'argile en dernier. Terre sur roche : jamais gorgée toute l'année.
- `test_eau`, `test_ruissellement`, `test_marais`, `test_mare_vivante`, `test_peripherie_eau_roche`, `test_rosee`, `test_lessivage`, `test_tonne`, `test_sous_sol` verts, ou attente mise à jour avec sa raison.
- Appellent `tick_hydrology` en direct ou jugent l'évaporation, à relancer aussi : `test_substrat`, `test_couplage` (lit les pertes rendues), `test_paillage`, `test_couvertures`, `test_vent`, `test_meteo_heterogene`, `test_atelier_batiment`, `test_atelier_milieu`, `test_peripherie`.
  `test_peripherie` est déjà rouge d'une vérification (70 sur 71, D199).
- Deux tests passent de peu et l'eau peut les faire tomber : `test_place_en_surface` (EX-7 : 61 % pour 60 exigés [graine 42]) et `test_parasite` (0,09 pour moins de 0,10 [n=1]). Rejouer EX-7 par le pont avant de conclure (banc `pied_arbre` ; il
  donnait 85, 92 et 78 % [graines 42, 7, 2026]) ; ne pas déplacer le seuil.
