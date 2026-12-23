"""
SYMBIOSE — fields/sous_sol (paquet)
Le sous-sol commun : une seule terre pour tout le jardin. Les racines ne s'arrêtent
pas au bord d'une tuile ; elles passent sous l'allée, chez la voisine, dans la ceinture.
Conception : `docs/champs/sol/conception_sous_sol_commun.md`.

  - `cellules.py` — les cellules du monde et les racines d'une plante, en cellules ;
  - `service.py`  — le partage : une écriture par cellule, au prorata des demandes.

Couche `fields` : n'importe jamais `sim`. Ce que CHAQUE plante demande se calcule
dans `sim/engine/prelevement.py`.
"""

from .cellules import SousSol, racines_de, sous_sol_du_monde
from .service import RESSOURCES, servir
