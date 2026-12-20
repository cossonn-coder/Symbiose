# Sprint NIDS POLLINISATEURS (D177) — état partagé

Conception **FIGÉE le 2026-12-20** (`/conception D177`, Nico) : `docs/faune/pollinisation/conception_nids_pollinisateurs.md`.
6 tronçons. Golden de départ `bce813af…` ; **re-figé annoncé** au ① et au ② (au ③ seulement si dérive, sur les
canaux nommés). Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`. Le sprint `sprint_interieur_appentis`
avance en parallèle : version du pont = +1 patch sur celle **sur disque** au moment du tronçon.

## Décisions clés (Nico, 2026-12-20 ; détail §3 du doc)
- N1 osmie + bourdon seulement, autres guildes bit-identiques ; N2 rondelle pollinisateur inchangée.
- N3-N4 hampe sèche = entité DISTINCTE (pas `stade_mort == "seche"`, déjà lu par lumière et caches), née à la mort
  des herbacées à tige creuse/moelle (carotte, molène, chanvre), au repli d'hiver (armoise), cannes de framboisier,
  chaume mort de bambou ; debout jusqu'à la sortie des osmies, puis litière.
- `capacité = min(capacité nourriture, nid)` (Liebig) via un `nid_fn` optionnel de spec.
- N5 couvain d'hiver (option B) : couper l'hiver tue la génération suivante ; même mécanique pour les chrysalides.
- N6 bambou coupé → cannes → nichoir en cannes (Atelier), bouchons de terre = indice visuel.
- N7 contre-coûts : inoculum par famille, limaces. N8 parasites des nids + espèces absentes → dettes.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_hampe_seche.md` — entité, naissance, chute, graines gardées, ombre/perchoir dosés | à faire |
| ② | `02_nid_couvain.md` — terme NID osmie/bourdon, couvain d'osmie, migration nichoirs/pile | à faire |
| ③ | `03_hotes_hiver_couts.md` — chrysalides, hivernage auxiliaires, contre-coûts, couper une hampe | à faire |
| ④ | `04_bambou_nichoir_cannes.md` — cannes, recette Atelier, pose, pont | à faire |
| ⑤ | `05_voix.md` — ledger, carnet `nidification`, encyclopédie, page secrète | à faire |
| ⑥ | `06_vue_godot.md` — hampes, bouchons de terre, nichoir, overlay F6, banc, §F5 | à faire |

## Constat de départ (vérifié au code)
Capacité additive `0,80·ressource + 0,45·habitat` (`fields/population/field.py`) ; habitat des pollinisateurs =
rondelle posée par les floraisons (cliquet 3/3 dès ~sem. 10 en `full`) → nichoirs, pile, ruche écrêtés. Une herbacée
morte est retirée au tick même (`sim/engine/decompo.py`). Mulot = champ de population lisible.

## Mesures / verdicts
(remplis par les tronçons)

## REPRISE
`/sprint-auto sprint_nids_pollinisateurs` (① → ⑥).
