"""
SYMBIOSE — tests/test_lames_bornees.py
Sprint LAMES BORNÉES ① (D165) : les lames ont des bornes, le moteur nomme la coupe.
Kickoff : `sprints/joueur/outils/sprint_lames_bornees/01_moteur_lames.md` §6.

Couvre :
  1. Sécateur : un segment > 2 cm est REFUSÉ (code `borne`) sans dépense ni coupe.
  2. Coupe-branches : accepte ce même segment (≤ 4,5 cm).
  3. Scie : coupe le tronc d'un pommier mûr, que les deux autres lames refusent.
  4. Nom : segment fin → « tailler » (taillé), gros → « couper » ; consigné comme action.
  5. Coût : croît avec le diamètre, baisse avec un outil plus capable, borné.
  6. Usure : c'est la lame qui a servi qui s'use (les autres restent neuves).
  7. Déblocage : `couper` est su avec chacune des trois lames.
  8. Opt-in : sans outils incarnés, `couper` = le sécateur d'avant, sans borne ;
     la façade interne `tailler` (automate) n'est pas bornée.

Usage (depuis data/code/) :
  python3 -m tests.test_lames_bornees
"""
import sys

from world import Tile
from fields import init_eco
from plants import AppleTree
from sim.growth import grow_plant
from sim import vigueur as V
from sim import outils_objets as OO
from sim import outils_usure as OU
from sim.actions import deblocage as D
from sim.actions import couts as C
from sim import actions as ACT
from sim.outils import OUTILS_DU_GESTE

J = "joueur_1"
SEED = 42
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


def _monde(outils=True, lame="secateur"):
    """Pommier mûr à structure réelle (520 semaines de croissance, plein soleil) ;
    avec `outils`, monde à outils incarnés et `lame` en main."""
    tile = Tile(tile_id="T0", soil_type="terre", grid_rows=20, grid_cols=20)
    eco = init_eco("T0", 20, 20, humidite=1.0, fertilite=1.0, microbiome=0.3)
    arbre = tile.add_plant(AppleTree, 10, 10)
    arbre.age_years = AppleTree.maturity_years + 5.0
    eco.lumiere.at_plot = lambda r, c: 0.9
    for w in range(1, 521):
        grow_plant(arbre, SEED, w, None)
    gs = {"tiles": [tile], "eco": {"T0": eco}, "scores": {}, "house": None,
          "current_player": J, "week": 1, "log": [], "seed": SEED}
    V.ensure_player(gs, J)
    if outils:
        OO.init_outils_depart(gs, J)
        OO.saisir(gs, J, "secateur")
        if lame != "secateur":
            OO.livrer(gs, J, lame, "appentis")
            OO.saisir(gs, J, lame)   # le sécateur reste porté
    return gs, eco, arbre


def _seg(arbre, lo, hi):
    """Premier segment coupable (pas le collet) de diamètre dans ]lo, hi]."""
    return next(i for i, s in enumerate(arbre.segments)
                if s.parent is not None and lo < s.thickness_cm <= hi)


def _vig(gs):
    return V.ensure_player(gs, J)["courante"]


def test_bornes():
    print("\n[1-3] bornes : sécateur ≤ 2 cm, coupe-branches ≤ 4,5 cm, scie sans plafond")
    gs, eco, arbre = _monde()
    moyen = _seg(arbre, 2.0, 4.5)
    n, v0 = len(arbre.segments), _vig(gs)
    b = ACT.couper(gs, J, arbre, eco, segment_id=moyen)
    check("sécateur sur > 2 cm → refus `borne`", not b["fait"] and b["refus"] == "borne", b)
    check("… sans dépense ni coupe", _vig(gs) == v0 and len(arbre.segments) == n)
    check("… raison lisible", b["message"] == "trop gros pour le sécateur", b["message"])

    gs, eco, arbre = _monde(lame="coupe_branches")
    b = ACT.couper(gs, J, arbre, eco, segment_id=_seg(arbre, 2.0, 4.5))
    check("coupe-branches accepte le même segment", b["fait"] and b["outil"] == "coupe_branches", b)

    tronc = 1   # premier segment au-dessus du collet (pommier mûr : ~11 cm)
    for lame in ("secateur", "coupe_branches"):
        gs, eco, arbre = _monde(lame=lame)
        b = ACT.couper(gs, J, arbre, eco, segment_id=tronc)
        check(f"{lame} refuse le tronc", b["refus"] == "borne", b["diam_cm"])
    gs, eco, arbre = _monde(lame="scie")
    n = len(arbre.segments)
    b = ACT.couper(gs, J, arbre, eco, segment_id=tronc)
    check("la scie coupe le tronc d'un pommier mûr",
          b["fait"] and b["diam_cm"] > 4.5 and len(arbre.segments) < n, b)


def test_nom():
    print("\n[4] le moteur nomme : taillé (≤ 2 cm) / coupé (> 2 cm)")
    gs, eco, arbre = _monde()
    b = ACT.couper(gs, J, arbre, eco, segment_id=_seg(arbre, 0.0, 1.0))
    faites = gs["actions_faites"][J]
    check("segment fin → « tailler »", b["fait"] and b["nom"] == "tailler", b)
    check("… consigné comme action, message « taillé »",
          "tailler" in faites and b["message"].startswith("taillé"), b["message"])
    gs, eco, arbre = _monde(lame="scie")
    b = ACT.couper(gs, J, arbre, eco, segment_id=1)
    check("tronc → « couper », consigné", b["nom"] == "couper"
          and "couper" in gs["actions_faites"][J] and b["message"].startswith("coupé"), b)


def test_cout():
    print("\n[5] coût ∝ travail, borné [FAIBLE, TRÈS ÉLEVÉ]")
    ft = ACT.facteur_travail
    check("croît avec le diamètre", ft("secateur", 0.5) < ft("secateur", 1.5) < ft("secateur", 2.0))
    check("baisse avec un outil plus capable",
          ft("secateur", 2.0) > ft("coupe_branches", 2.0) > ft("scie", 2.0))
    check("plancher FAIBLE, plafond TRÈS ÉLEVÉ",
          ft("scie", 0.0) * C.MODERE == C.FAIBLE and ft("scie", 100.0) * C.MODERE == C.TRES_ELEVE)
    check("sans lame identifiée → facteur neutre", ft(None, 50.0) == 1.0)
    gs, eco, arbre = _monde(lame="scie")
    v0 = _vig(gs)
    b = ACT.couper(gs, J, arbre, eco, segment_id=1)
    check("le coût annoncé est le coût payé (avant gain)", b["cout"] > C.MODERE * 0.5, b["cout"])
    check("Vigueur dépensée", _vig(gs) < v0)


def test_usure():
    print("\n[6] la lame qui sert s'use")
    gs, eco, arbre = _monde(lame="scie")   # sécateur porté, scie en main
    objs = OO.objets(gs, J)
    check("sécateur porté, scie en main",
          objs["secateur"]["lieu"] == "porte" and objs["scie"]["lieu"] == "main")
    OO.armer(gs, J, "couper")
    check("armer `couper` garde la lame en main", OO.en_main(gs, J) == "scie")
    ACT.couper(gs, J, arbre, eco, segment_id=1)
    OU.user_au_geste(gs, J, "couper")
    check("la scie s'émousse, le sécateur reste neuf",
          objs["scie"]["pieces"]["lame"] < 1.0 and objs["secateur"]["pieces"]["lame"] == 1.0)
    check("refus_outil : une lame portée suffit", OO.refus_outil(gs, J, "couper") is None)


def test_deblocage():
    print("\n[7] `couper` su avec chacune des trois lames")
    check("trois lames servent `couper`",
          OUTILS_DU_GESTE["couper"] == ("secateur", "coupe_branches", "scie"))
    for marqueur in ("posseder_secateur", "posseder_coupe_branches", "posseder_scie"):
        gs = {}
        D.init_gestes_debloques(gs, J)
        D.marquer_action(gs, J, marqueur)
        D.evaluer_deblocages(gs, J)
        check(f"{marqueur} → couper", D.est_debloque(gs, J, "couper"))


def test_opt_in():
    print("\n[8] opt-in : sans outils incarnés, rien n'est borné")
    gs, eco, arbre = _monde(outils=False)
    b = ACT.couper(gs, J, arbre, eco, segment_id=1)
    check("couper le tronc sans outils incarnés (sécateur d'avant)",
          b["fait"] and b["outil"] is None and b["cout"] == C.MODERE, b)
    gs, eco, arbre = _monde()
    check("façade interne `tailler` sans borne (automate)",
          ACT.tailler(gs, J, arbre, eco, segment_id=1))


if __name__ == "__main__":
    test_bornes()
    test_nom()
    test_cout()
    test_usure()
    test_deblocage()
    test_opt_in()
    ko = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(ko)}/{len(_results)} OK")
    sys.exit(1 if ko else 0)
