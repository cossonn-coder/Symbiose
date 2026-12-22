# CONCEPTION — L'eau du sol : réserve, drainage, rivière, flétrissement

> **Statut : FIGÉE le 2026-12-23** (skill `/conception`, D187 1er volet ; modèle validé par Nico
> le 2026-12-22). Sprint : `sprints/champs/eau/sprint_eau_du_sol/`. Le 2e volet de D187 (relève
> des vivaces) vient APRÈS : `sprints/vegetal/sante/sprint_jardin_perenne/00_etat.md`.
> Complète `conception_hydrologie_marecage.md` (relief, flaques, marais), qui reste valable.

## §1 — Le problème mesuré

Le jardin `full` perd ses vivaces en 10 ans. L'eau du sol y contribue par quatre défauts :

1. **Le sol se gorge** : le drainage n'enlève qu'une fraction fixe et minuscule de l'eau (0,7 %/sem
   en terre), que le sol soit détrempé ou presque sec. Rien n'évacue l'excès.
2. **L'humus et la profondeur FABRIQUENT de l'eau** (`SOIL_RETENTION`, `EPAISSEUR_RETENTION`
   ajoutent de l'humidité chaque semaine) au lieu d'agrandir la réserve.
3. **La rivière en creux aspire sans limite** : flux fixe jusqu'à 0. Seed 7 : −0,60 à −0,80 par plot
   en 26 semaines sur les tuiles touchées, contre −0,03 à −0,42 pour les plantes [n=1 run].
4. **Les plantes vident le sol jusqu'à 0**, et l'effet de famille des Poacées retire 0,06/sem PAR
   plante sans regarder le stock : la tuile NO (bambou) est à sec dans tous les runs.

## §2 — Les mécanismes (à étudier)

- **Capacité au champ** : après une pluie, l'eau des gros pores descend en quelques jours ; celle des
  petits pores reste, tenue par capillarité. L'argile (petits pores) en garde beaucoup, le sable peu.
  L'humus et un sol profond agrandissent cette réserve : ils ne créent pas d'eau.
- **Drainage gravitaire** : seul l'EXCÈS au-dessus de la capacité descend, vite dans le sable,
  lentement dans l'argile. Il s'arrête si une nappe affleure dessous : l'eau n'a nulle part où aller.
- **Rivière en creux** : elle rabat la nappe, donc draine l'excès. Elle n'arrache pas l'eau capillaire.
- **Point de flétrissement** : la dernière eau est tenue plus fort que les racines ne tirent.

## §3 — Le modèle

`cap(plot) = CAPACITE_CHAMP[sol] + 0,2·min(1, om_stable/5) + 0,1·min(1, epaisseur_sol/20)`

| Sol | Capacité au champ | Part de l'excès évacuée par semaine |
|---|---|---|
| terre | 1,9 | 0,8 |
| argile | 2,2 | 0,5 |
| sable | 1,3 | 1,0 |
| roche | 1,5 | 0,8 |

1. **Drainage** : le suintement lent actuel (`DRAINAGE_PAR_SOL`) reste ; s'y ajoute
   `max(0, h − cap) × part`. Les deux rétentions qui créaient de l'eau disparaissent sur les tuiles.
2. **Nappe** : pas de drainage gravitaire sur un plot en marais, sous une flaque
   (`eau_surface > SEUIL_FLAQUE`), sur une source, ou poussé cette semaine par une berge haute.
3. **Rivière en creux** : elle ne prend que `h − cap` au plus.
4. **Flétrissement = 0,10**, tous sols : ni l'absorption ni l'effet des Poacées ne descendent dessous.
   Valeur unique et non par texture : le stress « sec » du bilan naît à 0,15 (`sim/bilan.f_eau`) ;
   au-dessus, une plante d'argile n'aurait jamais soif.
5. **Pots et bacs inchangés** (`drainage_override` fourni → ancien calcul exact).
6. **Lessivage** : la perte gravitaire entre dans `drainage_last`, donc emporte N et K (plafonds actuels).

**Plantes de tourbe** (accord de Nico, même sprint). La tolérance à la noyade seule ne change rien à leur
date de mort. Elles mouraient d'ombre (placement), puis de faim l'hiver (arrêt sous 5 °C), puis de gel à
−8 °C. Réglages : tronçon ③.

## §4 — Philosophie et couplages

Flux du milieu → contrainte → réponse des plantes (#1, #2) ; zéro RNG (#3) ; chaque sol garde son
caractère (#7) : le sable pardonne l'excès et punit la sécheresse, l'argile l'inverse. Le joueur agit
par le milieu : enrichir en humus agrandit la réserve. Lecteurs touchés sans modification : asphyxie,
embolie, mycélium, décomposition, faune de sol, craquelé.

## §5 — Validation (copie du moteur, monde `full`, automate OFF, 10 ans)

| Seed [n=1 run chacun] | Plots < 0,15, pire tuile, étés 1, 2, 5, 10 | Plots > 2,6 hors mare, pire tuile | Vivaces sur 36 | CPU (min) |
|---|---|---|---|---|
| 42, avant → après | 28 % → 2 % (été 1 seul) | 62 % → 0 % | 28 → 28 | 13,5 → 13,9 |
| 7, avant → après | 58 % → 0 % | 0 % → 0 % | 26 → 29 | 11,8 → 13,0 |
| 2026, avant → après | 38 % → 0 % | 72 % → 0 % | 27 → 28 | 11,7 → 13,3 |

- **L'eau seule ne sauve pas les vivaces** (0 à 3 espèces de plus) : c'est le rôle du sprint relève.
- CPU : une part vient du nombre de plantes (seed 2026 : 172 → 291). À re-mesurer sur le tick isolé.
- Azote moyen par tuile : du même ordre, le lessivage ne vide pas le sol. Exception, tuile NO (1,71 →
  0,75 en seed 42 à l'an 10) : l'azote s'y accumulait parce que rien n'y buvait ni n'y drainait.

**Plantes de tourbe**, eau + réglages ③, 10 ans [n=1 run par seed] : sphaignes fondatrices vivantes 3/3, 1/3, 3/3
(seeds 42, 7, 2026 ; les 2 pertes de seed 7 en semaine 164, chaleur), contre 0/3 partout avant. Aulnes vivants
partout. Rossolis : 2 sur 2 morts, entre les semaines 162 et 315, réserves épuisées. Sa longévité est de 8 ans et il se
ressème peu : sa présence à 10 ans dépend de la relève, mais il meurt AVANT 8 ans. À reprendre dans ce sprint-là.
CPU de ces runs, machine plus calme : 11,9 / 10,8 / 11,2 min.

## §6 — Hors sujet

Relève par graines et rhizomes, propagation du bambou et de l'achillée, « une racine n'occupe pas un
plot », placements des autres plantes d'ombre : sprint relève (D187, 2e volet).
