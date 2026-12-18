# 2026-12-18 — sprint ATELIER BÂTI (D153 ③) clos côté code

Conception `docs/joueur/outils/conception_atelier_eau.md` §4. Golden `bce813af…` intact aux trois
tronçons ; pont 0.6.41 (①) → 0.6.42 (③).

- **① moteur + pont** (`d29b7572`) : `sim/atelier_batiment.py` — lettre de Gaston après la
  première casse (désir : six perches sèches à l'appentis, condition `perches_appentis`), marqueur
  `atelier_permis` ; `poser_atelier` 6×4 plots dans une tuile, refus sans dépense (ligneux,
  structure, mare, second Atelier, sans permis/perches), herbacées arrachées en litière ;
  chantier 3 semaines ; `demonter_atelier` (moitié du bois rendue, sol tassé). Plots couverts
  (`Tile.plots_couverts`). Bug de déterminisme pré-existant corrigé (`sim/grimpe`).
- **② effets de milieu** (`a61ea447`) : `sim/atelier_milieu.py` — ombre (occulteur), mur chaud,
  abri du vent, égout du toit (pluie versée au pied de la façade), nichoirs à osmies. Nichoirs
  inertes en monde full (habitat déjà saturé) → [D177](../DETTE.md), à trancher par Nico.
- **③ vue** : pièce splat `atelier` (3 poses `chantier_1`/`chantier_2`/`bati` × 4 lacets × 4
  vues), `visuals/AtelierNode.cs` (outils rangés couchés sous l'avant-toit, ombres reçues en
  boîte), pose FANTÔME (`visuals/AtelierFantome.cs`, `world/WorldView.PoseAtelier.cs`) armée
  depuis l'onglet Atelier, jugée par le moteur (`sonder_atelier`, lecture pure, mêmes refus que
  la pose — test de balayage), Maj+molette tourne la façade ; démonter depuis l'onglet ; icône
  `poser_atelier` en grille faite main ; **debug Maj+F10** (`debug_atelier` : lettre, puis
  perches + permis) ; banc `tools/capture_vm.sh -b full --atelier`.

Écarts : la pose n'est pas un geste de palette (commande du pont, décidé au ①) ; `semaines`
exposé au pont pour choisir la pose de chantier ; la Vigueur n'est pas sondée. Reliquats de vue
en [D178](../DETTE.md). F5 attendu (§F5 de `sprints/joueur/outils/sprint_atelier_batiment/00_etat.md`).
Prochain : `/sprint-auto sprint_brouette`.
