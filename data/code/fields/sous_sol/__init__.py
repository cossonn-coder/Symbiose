"""
SYMBIOSE — fields/sous_sol (paquet)
Le sous-sol commun : une seule terre pour tout le jardin. Les racines ne s'arrêtent
pas au bord d'une tuile ; elles passent sous l'allée, chez la voisine, dans la ceinture.
Conception : `docs/champs/sol/conception_sous_sol_commun.md`.

  - `cellules.py` — les cellules du monde et les racines d'une plante, en cellules ;
  - `racines_vivantes.py` — la part de chaque étage, qui glisse vers celui qui nourrit ;
  - `service.py`  — le partage : une écriture par cellule, au prorata des demandes ;
  - `depots.py`   — l'inverse : ce que les racines donnent, une écriture par cellule ;
  - `presence.py` — qui a des racines dans chaque cellule, pour tout le jardin ;
  - `eau.py`      — l'eau d'une tuile sur trois étages : pluie, air, descente, arrosage, fossé ;
  - `mineraux.py` — N, P et K sous le haut : ce que l'eau y descend, ce que la roche rend ;
  - `reseaux.py`  — les champignons, qui avancent de proche en proche ; `fiches_reseaux.py`
    dit ce que mange chacun, `voisinage.py` quelles cellules se touchent ;
  - `sorties.py`  — quelle semaine, et où, chacun montre ses champignons ;
  - `profils.py`  — la nature de la terre sous chaque tuile, tirée de la graine du monde.

Couche `fields` : n'importe jamais `sim`. Ce que CHAQUE plante demande se calcule
dans `sim/engine/` : `prelevement.py` (minéraux), `boire.py` (eau).
"""

from .cellules import (PH_HORS, SousSol, moyenne_racines, racines_de, reseau_sous_racines,
                       sous_sol_du_monde)
from .depots import Depots, recoit, teneur
from .eau import DOSE_MM, eau_en_trop, ouvrir_haut, part_reserve, ressuyer, verser
from .fiches_reseaux import gene_du_reseau
from .presence import figer, jardin_du_monde, releve_de, relever
from .profils import PROFILS, tirer_profil
from .racines_vivantes import etages_de, glisser, racines_possibles
from .service import RESSOURCES, lire_eau, servir, servir_eau
