"""
SYMBIOSE — tests/test_gestes_de_main.py
Sprint GESTES DE MAIN ① (D165 sprint B) : la main pince (aimantée) et tire (force F).
Kickoff : `sprints/joueur/gestes/sprint_gestes_de_main/01_moteur_main.md` §4.

Couvre :
  1. Pissenlit, même F : sol humide → déraciné ; sol sec → la tige casse au collet
     (la racine reste, la plante vit).
  2. Chêne mûr : refus `borne` sans dépense (ni en tirant la plante, ni sur une charpentière).
  3. F croissante sur une branche : indemne → plié (seam DOUX, rien retiré) → arrachée.
  4. Casse au collet d'un ligneux à racine forte et tige fine : tout l'aérien part, la
     perte de couronne est notée (rejet émergent), la plante n'est pas morte.
  5. Pincer aimanté : clic près d'une pointe tendre → l'apex est pincé ; pointe ligneuse
     → refus `borne` sans dépense ; herbacée sans squelette → pincée.
  6. Coût ∝ F, consignation sous les verbes existants, déterminisme.

Usage (depuis data/code/) :
  python3 -m tests.test_gestes_de_main
"""
import sys

from world import Tile
from fields import init_eco
from plants import AppleTree
from plants.species.adventices import Taraxacum
from plants.perennials.forestiers import OakTree
from sim.growth import grow_plant
from sim import vigueur as V
from sim.actions import couts as C
from sim import actions as ACT

J = "joueur_1"
SEED = 42
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


def _monde(humidite=1.0, structure=0.7):
    tile = Tile(tile_id="T0", soil_type="terre", grid_rows=20, grid_cols=20)
    eco = init_eco("T0", 20, 20, humidite=humidite, fertilite=1.0, microbiome=0.3)
    eco.structure_sol.fill(structure)
    eco.lumiere.at_plot = lambda r, c: 0.9
    gs = {"tiles": [tile], "eco": {"T0": eco}, "scores": {}, "house": None,
          "current_player": J, "week": 1, "log": [], "seed": SEED}
    V.ensure_player(gs, J)
    return gs, eco, tile


def _pissenlit(humidite, structure):
    gs, eco, tile = _monde(humidite, structure)
    p = tile.add_plant(Taraxacum, 10, 10)
    for w in range(1, 53):
        grow_plant(p, SEED, w, None)   # un an : collet aoûté
    p.current_stage = 1   # rosette : pivot profond
    return gs, eco, p


def _arbre(cls, semaines, age_years=None):
    gs, eco, tile = _monde()
    a = tile.add_plant(cls, 10, 10)
    if age_years is not None:
        a.age_years = age_years
    for w in range(1, semaines + 1):
        grow_plant(a, SEED, w, None)
    return gs, eco, a


def _vig(gs):
    return V.ensure_player(gs, J)["courante"]


def test_pissenlit():
    print("\n[1] pissenlit : même force, sol humide vs sol sec")
    gs, eco, p = _pissenlit(humidite=3.0, structure=0.9)
    b = ACT.tirer(gs, J, p, eco, force=0.4)
    check("sol humide et meuble → déraciné", b["nom"] == "deracine" and p.morte, b)
    check("… couché au sol, consigné `deraciner`",
          p.stade_mort == "couchee" and "deraciner" in gs["actions_faites"][J])
    gs, eco, p = _pissenlit(humidite=0.3, structure=0.1)
    b = ACT.tirer(gs, J, p, eco, force=0.4)
    check("sol sec et compact → casse au collet", b["nom"] == "casse_collet", b)
    check("… la racine reste : plante vivante", not p.morte and p.vitalite > 0.0)
    check("… consigné `arracher`", "arracher" in gs["actions_faites"][J])


def test_chene():
    print("\n[2] chêne mûr : hors de portée de la main")
    gs, eco, chene = _arbre(OakTree, 520, age_years=30)
    v0, n = _vig(gs), len(chene.segments)
    b = ACT.tirer(gs, J, chene, eco, force=1.0)
    check("tirer le chêne → refus `borne`", b["refus"] == "borne" and not b["fait"], b["resistance"])
    check("… sans dépense ni dégât", _vig(gs) == v0 and len(chene.segments) == n and not chene.morte)
    grosse = next(i for i, s in enumerate(chene.segments)
                  if s.parent is not None and s.thickness_cm > 3.0)
    b = ACT.tirer(gs, J, chene, eco, segment_id=grosse, force=1.0)
    check("charpentière → refus `borne`", b["refus"] == "borne" and _vig(gs) == v0, b["resistance"])


def test_branche():
    print("\n[3] branche : indemne → plié → arrachée")
    gs, eco, a = _arbre(AppleTree, 520, age_years=AppleTree.maturity_years + 5.0)
    br = next(i for i, s in enumerate(a.segments)
              if s.is_apex and s.parent is not None and s.thickness_cm < 1.0)
    _, r, _ = ACT.resistance(eco, a, br)
    check("branche fine à portée", 0.0 < r < 1.0, r)
    n, aux = len(a.segments), a.segments[br].auxin
    b = ACT.tirer(gs, J, a, eco, segment_id=br, force=0.3 * r)
    check("F faible → indemne, rien ne bouge",
          b["nom"] == "indemne" and len(a.segments) == n and a.segments[br].auxin == aux, b)
    b = ACT.tirer(gs, J, a, eco, segment_id=br, force=0.8 * r)
    check("F moyenne → plié (DOUX : auxine ↓, rien retiré)",
          b["nom"] == "plie" and len(a.segments) == n and a.segments[br].auxin < aux, b)
    check("indemne/plié non consignés", "arracher" not in gs.get("actions_faites", {}).get(J, set()))
    b = ACT.tirer(gs, J, a, eco, segment_id=br, force=min(1.0, r * 1.01))
    check("F ≥ R → branche arrachée", b["nom"] == "arrache" and len(a.segments) < n, b)
    check("… consigné `arracher`", "arracher" in gs["actions_faites"][J])


def test_casse_collet_ligneux():
    print("\n[4] casse au collet d'un ligneux à tige fine")
    gs, eco, a = _arbre(AppleTree, 60)   # jeune pommier : collet ~3 cm, une pousse
    a.segments[0].thickness_cm = 0.6     # tige fine (pose d'état), racine inchangée
    _, r, cede = ACT.resistance(eco, a, None)
    check("maillon faible = la tige", cede == "casse_collet", (ACT.tige(a), ACT.ancrage(eco, a)))
    n = len(a.segments)
    b = ACT.tirer(gs, J, a, eco, force=1.0)
    check("tout l'aérien part, le collet reste",
          b["nom"] == "casse_collet" and n > 1 and len(a.segments) == 1, b)
    check("perte de couronne notée (rejet émergent), plante vivante",
          a.perte_couronne > 0.0 and not a.morte, a.perte_couronne)


def test_pincer():
    print("\n[5] pincer aimanté")
    gs, eco, a = _arbre(AppleTree, 60)   # une pousse de 3 semaines
    pousse = next(i for i, s in enumerate(a.segments) if s.parent is not None)
    s = a.segments[pousse]
    pointe = tuple(b + d * s.length_cm for b, d in zip(s.base, s.dir))
    clic = (pointe[0] + 5.0, pointe[1] - 3.0)   # à côté de la pointe, en (x, y)
    aux = s.auxin
    b = ACT.pincer_aimante(gs, J, a, eco, point=clic)
    check("aimanté sur l'apex tendre", b["fait"] and b["segment"] == pousse, b)
    check("… auxine baissée, consigné `pincer`",
          a.segments[pousse].auxin < aux and "pincer" in gs["actions_faites"][J])
    b = ACT.pincer_aimante(gs, J, a, eco, point=(clic[0] + 100.0, clic[1]))
    check("loin de toute pointe → refus `borne`", b["refus"] == "borne", b)
    gs, eco, a = _arbre(AppleTree, 80)   # pousse de 23 semaines : ligneuse
    v0 = _vig(gs)
    b = ACT.pincer_aimante(gs, J, a, eco, segment_id=1)
    check("pointe ligneuse → refus `borne` sans dépense", b["refus"] == "borne" and _vig(gs) == v0, b)
    gs, eco, p = _pissenlit(1.0, 0.7)
    b = ACT.pincer_aimante(gs, J, p, eco)
    check("herbacée sans squelette → pincée", b["fait"] and p.semaine_pince == 1, b)


def test_cout_determinisme():
    print("\n[6] coût ∝ F, déterminisme")
    couts = []
    for f in (0.0, 0.5, 1.0):
        gs, eco, p = _pissenlit(3.0, 0.9)
        couts.append(ACT.tirer(gs, J, p, eco, force=f)["cout"])
    check("coût croissant avec F, de FAIBLE à ÉLEVÉ",
          couts[0] == C.FAIBLE and couts[0] < couts[1] < couts[2] == C.ELEVE, couts)
    etats = []
    for _ in range(2):
        gs, eco, a = _arbre(AppleTree, 520, age_years=AppleTree.maturity_years + 5.0)
        br = next(i for i, s in enumerate(a.segments) if s.is_apex and s.parent is not None)
        b = ACT.tirer(gs, J, a, eco, segment_id=br, force=0.9)
        etats.append((b["nom"], b["cout"], len(a.segments), _vig(gs),
                      [round(s.auxin, 9) for s in a.segments]))
    check("deux appels identiques → même état", etats[0] == etats[1], etats[0][:4])


if __name__ == "__main__":
    test_pissenlit()
    test_chene()
    test_branche()
    test_casse_collet_ligneux()
    test_pincer()
    test_cout_determinisme()
    ko = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(ko)}/{len(_results)} OK")
    sys.exit(1 if ko else 0)
