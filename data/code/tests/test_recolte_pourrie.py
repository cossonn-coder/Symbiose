"""
SYMBIOSE — tests/test_recolte_pourrie.py
DEC-33 : une récolte gâtée que personne ne porte au compost pourrit un an sur l'étagère, puis
disparaît.

  1. Un an, pas une semaine de moins ni de plus ; les autres lots ne bougent pas.
  2. D'ici là, on la porte encore au bac ; une fois partie, rien n'est versé au sol.
  3. La chair d'un fruit ouvert sans bac a son année entière, elle aussi.
  4. Au pont : la bulle le dit, et le plus vieux du contenant est désigné.
  5. Dix ans sans bac : la réserve cesse de grossir.

Lancement (depuis data/code) :  python3 -m tests.test_recolte_pourrie
"""
import copy
import sys

from sim import actions as A, reserve
from sim.recolte_fiches import FICHES
from tests.test_reserve import ETE, J, _garni, _semaines
from tools.simserver.reserve_pont import bloc_reserve

AN = 52
_results: list[tuple[str, bool]] = []


def check(nom, cond, detail=""):
    _results.append((nom, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {nom}" + (f" — {detail}" if detail else ""))


def _sols(gs):
    """Tout ce que portent les terres et les bacs."""
    return copy.deepcopy([{nom: getattr(champ, "data", None) for nom, champ in vars(eco).items()}
                          | {"bacs": [repr(s.contenu) for s in eco.structures]}
                          for eco in gs["eco"].values()])


def _gate(cle="tomate", **options):
    """Un lot qui vient de se gâter."""
    gs, lot = _garni(cle, **options)
    _semaines(gs, FICHES[cle].garde)
    assert lot["etat"] == reserve.GATE
    return gs, lot


def test_un_an():
    print("\n[1] un an")
    gs, lot = _gate()
    frais = reserve.ajouter(gs, J, {**{k: v for k, v in lot.items() if k != "id"},
                                    "espece": "noyer", "etat": reserve.SECHE,
                                    "depuis": gs["week"] + AN - 1})
    sols = _sols(gs)
    _semaines(gs, AN - 1)
    check("la veille de l'an, elle est là", lot in reserve.lots(gs, J))
    lignes = _semaines(gs, 1)
    check("au bout d'un an, elle n'y est plus ; le lot voisin reste",
          reserve.lots(gs, J) == [frais], reserve.lots(gs, J))
    check("rien au sol ni au bac", _sols(gs) == sols)
    check("aucune note en double au carnet", lignes == [])


def test_bac():
    print("\n[2] le bac, jusqu'au bout")
    gs, lot = _gate()
    _semaines(gs, AN - 1)
    masse = lot["masse"] * lot["nombre"]
    fait = A.porter_au_compost(gs, J, lot["id"])
    contenu = gs["eco"]["T1"].structures[0].contenu
    check("la dernière semaine, toute la masse va encore au bac", fait.refus is None
          and abs(sum(x.masse for x in contenu) - masse) < 1e-9 and not reserve.lots(gs, J))


def test_chair():
    print("\n[3] la chair d'un fruit ouvert")
    gs, lot = _garni("tomate", bacs=())
    A.extraire_graines(gs, J, lot["id"])
    _semaines(gs, 2)
    A.extraire_graines(gs, J, lot["id"])           # même pied : s'ajoute à la première
    chair = reserve.lots(gs, J)[-1]
    check("elle se gâte du jour où on l'ouvre", chair["nombre"] == 2
          and chair["depuis"] == ETE + 2, chair)
    _semaines(gs, AN - 1)
    encore = chair in reserve.lots(gs, J)
    _semaines(gs, 1)
    check("un an aussi", encore and chair not in reserve.lots(gs, J))


def test_bulle():
    print("\n[4] au pont")
    gs, lot = _gate()
    vieux = reserve.ajouter(gs, J, {**{k: v for k, v in lot.items() if k != "id"},
                                    "semaine": ETE - 9, "depuis": lot["depuis"] - 9})
    caisse, = bloc_reserve(gs, J)
    check("la bulle dit qu'elle pourrit et se change en compost",
          "pourrir" in caisse["texte"] and "compost" in caisse["texte"], caisse["texte"])
    check("le plus vieux est désigné, le bac est proposé",
          caisse["id"] == vieux["id"] and caisse["verbes"] == ["compost"])


def test_dix_ans():
    print("\n[5] dix ans sans bac")
    gs, lot = _garni("tomate", bacs=())
    modele = {k: v for k, v in lot.items() if k != "id"}
    tailles = []
    for an in range(10):
        for _ in range(AN):
            _semaines(gs, 1)
            reserve.ajouter(gs, J, {**modele, "semaine": gs["week"], "depuis": gs["week"]})
        tailles.append(len(reserve.lots(gs, J)))
    check("un lot par semaine : la réserve plafonne", tailles[1:] == [AN + FICHES["tomate"].garde] * 9,
          tailles)


def main() -> int:
    print("=== test_recolte_pourrie (DEC-33) ===")
    for t in (test_un_an, test_bac, test_chair, test_bulle, test_dix_ans):
        t()
    rates = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(rates)}/{len(_results)} ok" + (f" — KO : {rates}" if rates else ""))
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
