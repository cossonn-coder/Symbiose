"""
SYMBIOSE — tests/croissance/harness.py
Harness partagé des suites CROISSANCE : compteur de résultats `check`/`_results`, graine, place
et petites mesures de la structure. Tous les modules du paquet écrivent dans le MÊME
accumulateur, que l'entrée `tests/test_croissance.py` agrège.
"""
from collections import Counter

from plants import Tomato, PlantInstance
import sim.growth as G

SEED = 0x5AB1057E
POS = (2, 2)
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


# --- helpers ---------------------------------------------------------------

def _fresh():
    return PlantInstance(plant_class=Tomato, position=POS)


def _grow(plant, n, week0=1):
    for k in range(n):
        G.grow_plant(plant, SEED, week0 + k)


def _n_apex(plant):
    return sum(1 for s in plant.segments if s.is_apex)


def _branch_points(plant):
    c = Counter(s.parent for s in plant.segments if s.parent is not None)
    return sum(1 for v in c.values() if v >= 2)


def _height(plant):
    return max(s.base[2] + s.dir[2] * s.length_cm for s in plant.segments)


def _signature(plant):
    """Empreinte exacte de la structure (pour le déterminisme)."""
    return [(s.parent, round(s.length_cm, 5),
             round(s.dir[0], 5), round(s.dir[1], 5), round(s.dir[2], 5),
             s.is_apex, s.has_bud) for s in plant.segments]


def _apex_meneur(plant):
    """Index de l'apex à la cime la plus haute (= ce que `_segment_cible('apex')` vise)."""
    segs = plant.segments
    apex = [i for i, s in enumerate(segs) if s.is_apex]
    return max(apex, key=lambda i: segs[i].base[2] + segs[i].dir[2] * segs[i].length_cm)


def _grow_tree(cls, n=520):
    p = PlantInstance(plant_class=cls, position=POS)
    p.growth_factor = 1.0
    hs, lens = [], []
    for k in range(n):
        G.grow_plant(p, SEED, 1 + k)            # cycle saisonnier réel
        hs.append(cls.height_at(p))
        lens.append(len(p.segments))
    return p, hs, lens
