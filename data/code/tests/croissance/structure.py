"""
SYMBIOSE — tests/croissance/structure.py
La structure de segments elle-même : naissance, dominance, débourrement, bornage,
déterminisme ; et son aller-retour en JSON.
"""
import json

from plants import Tomato, PlantInstance
import sim.growth as G
from tests.croissance.harness import (POS, SEED, _branch_points, _fresh, _grow, _height, _n_apex,
                                      _signature, check)


# --- 1. Naissance : 1 segment apex au collet -------------------------------

def test_naissance():
    p = _fresh()
    segs = p.segments
    check("naissance: 1 seul segment", len(segs) == 1, f"len={len(segs)}")
    s = segs[0]
    check("naissance: apex actif", s.is_apex)
    check("naissance: collet (parent None)", s.parent is None)
    check("naissance: ancré au sol (z=0)", s.base[2] == 0.0,
          f"base={s.base}")
    check("naissance: vertical", s.dir == (0.0, 0.0, 1.0))


# --- 2. Croissance libre : grandit + dominance apicale ---------------------

def test_croissance_dominance():
    p = _fresh()
    h0 = _height(p)
    _grow(p, 20)
    check("croissance: nb segments ↑", len(p.segments) > 1,
          f"len={len(p.segments)}")
    check("croissance: hauteur ↑", _height(p) > h0,
          f"h={_height(p):.1f} (h0={h0:.1f})")
    # Dominance apicale : tant que l'auxine est haute, un seul apex et aucune
    # ramification (la flèche file droit).
    check("dominance: un seul apex", _n_apex(p) == 1, f"n_apex={_n_apex(p)}")
    check("dominance: aucune ramification précoce", _branch_points(p) == 0,
          f"branch={_branch_points(p)}")


# --- 3. Débourrement : décapitation → latéraux → dominance rétablie ---------

def test_debourrement():
    p = _fresh()
    _grow(p, 24)
    n_before = len(p.segments)
    check("débourrement: dominance avant décap", _n_apex(p) == 1)
    # Décapitation directe (l'apex perd son statut → chute d'auxine en aval).
    # (Pas encore `tailler`/le seam — tronçon 3.)
    for s in p.segments:
        if s.is_apex:
            s.is_apex = False
    G.grow_plant(p, SEED, 25)
    check("débourrement: des latéraux naissent", len(p.segments) > n_before,
          f"{n_before}→{len(p.segments)}")
    check("débourrement: apex relancés", _n_apex(p) >= 1,
          f"n_apex={_n_apex(p)}")
    n1 = _n_apex(p)
    _grow(p, 6, week0=26)
    # Dominance rétablie : chaque latéral redevient une flèche dominante dans son
    # sous-arbre → le nombre d'apex n'explose pas tick après tick.
    check("débourrement: dominance se rétablit (apex non croissants)",
          _n_apex(p) <= n1, f"{n1}→{_n_apex(p)}")
    check("débourrement: ramification présente", _branch_points(p) >= 1,
          f"branch={_branch_points(p)}")


# --- 4. Bornage : saturation + chute du vieux bois, jamais 0 ---------------

def test_bornage():
    p = _fresh()
    lens = []
    for k in range(500):
        G.grow_plant(p, SEED, 1 + k)
        lens.append(len(p.segments))
    check("bornage: plafonné ≤ MAX_SEGMENTS", max(lens) <= G.MAX_SEGMENTS,
          f"max={max(lens)} (MAX={G.MAX_SEGMENTS})")
    check("bornage: du vieux bois tombe (len décroît)",
          any(lens[i] < lens[i-1] for i in range(1, len(lens))))
    check("bornage: jamais éteint (run éternel, ≥1)", min(lens) >= 1,
          f"min={min(lens)}")
    check("bornage: a réellement poussé (pic > naissance)", max(lens) > 5,
          f"max={max(lens)}")


# --- 5. Déterminisme : même seed + position → mêmes structures -------------

def test_determinisme():
    p1, p2 = _fresh(), _fresh()
    for k in range(80):
        G.grow_plant(p1, SEED, 1 + k)
        G.grow_plant(p2, SEED, 1 + k)
    check("déterminisme: structures identiques (80 ticks)",
          _signature(p1) == _signature(p2),
          f"len {len(p1.segments)} vs {len(p2.segments)}")


def test_serialisation_structure():
    """Tronçon 6 (§J) : la structure de segments est sérialisable en JSON et
    round-trip FIDÈLE (sérialise → JSON → désérialise = structure identique), et
    une structure restaurée **continue de pousser à l'identique** (l'état complet
    du bois est restitué). Les organes (régénérés) ne sont PAS stockés."""
    p = PlantInstance(plant_class=Tomato, position=POS)
    p.growth_factor = 1.0
    for k in range(60):
        G.grow_plant(p, SEED, 1 + k)
    check("sérial: structure non triviale", len(p.segments) > 5, f"len={len(p.segments)}")

    # Round-trip JSON : sérialise → texte → recharge dans une instance NEUVE.
    blob = json.dumps(p.structure_to_dict())            # doit être JSON-sérialisable
    data = json.loads(blob)
    q = PlantInstance(plant_class=Tomato, position=POS)
    q.restore_structure(data)
    check("sérial: même nombre de segments", len(q.segments) == len(p.segments))
    check("sérial: round-trip FIDÈLE (segments identiques)", q.segments == p.segments)
    check("sérial: base/dir restitués en tuples",
          all(isinstance(s.base, tuple) and isinstance(s.dir, tuple) for s in q.segments))
    check("sérial: cache d'empreinte invalidé au chargement", q.footprint is None)

    # Allègement §J : les organes (régénérés par le rendu) ne sont PAS sérialisés.
    check("sérial: organes exclus du dict (allègement §J)",
          all("organs" not in d for d in data))
    check("sérial: organes restaurés vides", all(s.organs == [] for s in q.segments))

    # Continuation déterministe : la structure restaurée pousse comme l'originale.
    q.growth_factor = 1.0
    for k in range(40):
        G.grow_plant(p, SEED, 61 + k)
        G.grow_plant(q, SEED, 61 + k)
    check("sérial: restaurée pousse à l'identique (len)", len(q.segments) == len(p.segments),
          f"p={len(p.segments)} q={len(q.segments)}")
    check("sérial: restaurée pousse à l'identique (structure)", q.segments == p.segments)
    check("sérial: empreinte dérivée identique après reprise",
          abs(Tomato.height_at(q) - Tomato.height_at(p)) < 1e-9)
