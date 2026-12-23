"""
SYMBIOSE — sim/effects/mutations.py
Vocabulaire des MUTATIONS — les ordres élémentaires produits par la résolution
d'effets et consommés par `apply_mutations`.

Aucune mutation ne touche directement « en bonus/malus » une plante : ce sont
des intentions typées (poser/retirer une rondelle, réduire une santé via une
voie écologique, injecter dans un champ, propager une maladie, notifier). Types
PURS (dataclasses), sans logique — isolés ici pour que `resolution.py` et
`perturbations.py` partagent le même vocabulaire. Identique à l'ancien effects.py.
"""

from __future__ import annotations
from dataclasses import dataclass

from plants import PlantInstance


@dataclass
class AddRondelle:
    tile_id: str; variable: str; amount: int; source: str = ""
    def __repr__(self): return f"+{self.amount} {self.variable} [{self.source}]"

@dataclass
class RemoveRondelle:
    tile_id: str; variable: str; amount: int; source: str = ""
    def __repr__(self): return f"-{self.amount} {self.variable} [{self.source}]"

@dataclass
class ReduceHealth:
    # `reason` = chaîne de LOG humaine, jamais stockée. `cause` = enum CANONIQUE
    # de symptôme foliaire ("maladie"/"gel"/"grele", "" = aucune marque) consommé
    # par la sémiologie ② : à la résolution, une cause non vide laisse sur la plante
    # une `symptom_mark` décroissante (cf. resolution.py / sim.semiologie). Les deux
    # champs sont DISTINCTS : reason pour l'humain, cause pour la machine.
    plant: PlantInstance; amount: int; reason: str = ""; cause: str = ""
    def __repr__(self): return f"Santé {self.plant.name}@{self.plant.position} -{self.amount} [{self.reason}]"

@dataclass
class PerteTissus:
    # Perte de TISSUS (D140 G ③, herbivorie par atteinte) : ce qu'un ravageur a
    # réellement mangé — une part de `feuillage` et, pour le puceron, une part des
    # `reserves` (sucres pompés). Pas un « coup de santé » : la plante meurt ensuite
    # par le bilan si elle ne refait pas ses feuilles, ou ici si ses réserves sont
    # vidées. Le `repr` garde le format « Santé <Nom>@pos … [raison] » que lit la
    # chronique (`sim/evenements._RE_MORT_SANTE`, cause « herbivorie »).
    # Stress au bilan ② : `cause` = symptôme foliaire (gel/froid/brulure, sémiologie,
    # comme `ReduceHealth.cause`) ; `destruction` = bourgeons et collet tués (gel
    # profond) → `vitalite = 0` (la souche garde ses réserves, setter de l'instance).
    plant: PlantInstance; feuillage: float; reserves: float = 0.0; reason: str = ""
    cause: str = ""; destruction: bool = False
    def __repr__(self):
        return (f"Santé {self.plant.name}@{self.plant.position} "
                f"-{self.feuillage:.3f} feuillage -{self.reserves:.3f} réserves [{self.reason}]")

@dataclass
class Oidium:
    # Oïdium (stress au bilan ③) : le champignon COUVRE les feuilles d'un feutrage
    # blanc sans les tuer — il ne retire aucun tissu, il en baisse le RENDEMENT.
    # `couverture` s'ajoute à `PlantInstance.oidium` ∈ [0,1], lue par le bilan
    # (`sim/bilan.py`, production × (1 − OIDIUM_RENDEMENT × oidium)). `cause` = marque
    # foliaire (sémiologie « maladie »), même échelle qu'un `ReduceHealth`.
    plant: PlantInstance; couverture: float; reason: str = ""; cause: str = ""
    def __repr__(self):
        return (f"Oïdium {self.plant.name}@{self.plant.position} "
                f"+{self.couverture:.3f} couverture [{self.reason}]")

@dataclass
class AddScore:
    player_id: str; axis: str; amount: int; source: str = ""
    def __repr__(self): return f"+{self.amount} {self.axis} [{self.source}]"

@dataclass
class InjectField:
    """Injection directe dans un champ continu. `tile_id` = la tuile qui REÇOIT : une
    racine dépose aussi chez la voisine. None = terre hors tuile, `(row, col)` étant alors
    la cellule du MONDE."""
    tile_id: str | None; variable: str; amount: float
    row: int | None = None; col: int | None = None
    source: str = ""
    def __repr__(self):
        loc = f"@({self.row},{self.col})" if self.row is not None else "global"
        return f"~{self.amount:+.3f} {self.variable} {loc} [{self.source}]"

@dataclass
class PropagateDisease:
    source_plant: PlantInstance; target_plant: PlantInstance
    disease_name: str = "pathogène"
    probability: float = 1.0
    def __repr__(self):
        return (f"Propagation {self.disease_name} "
                f"{self.source_plant.name}→{self.target_plant.name} "
                f"p={self.probability:.2f}")

@dataclass
class Notification:
    message: str; severity: str = "info"; plant: PlantInstance | None = None
    def __repr__(self): return f"[{self.severity.upper()}] {self.message}"

Mutation = (AddRondelle | RemoveRondelle | ReduceHealth | PerteTissus | Oidium |
            AddScore | InjectField | PropagateDisease | Notification)
