"""
SYMBIOSE — tests/bancs/test_touffes_allee.py
Le banc `touffes_allee` (relève des vivaces ⑤, exigence EX-36), joué par le pont, gestes compris.

  A. la mise en scène : quatre mères, une voisine vide, une allée entre les deux ;
  B. en cinq ans, des pousses ressortent en face ; bêché chaque printemps, le bord n'en laisse
     passer aucune.

📖 Un pied compte dès qu'il se montre en face, même s'il meurt ensuite.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_touffes_allee [graine …]
(les trois graines des exigences par défaut : 42 7 2026)
"""
import sys

from bancs import BANCS
from bancs.releve import COLS, EN_FACE, MERES, PLACES_MERES, RANGS
from sim.clonal import AGE_MIN
from tools.simserver import SimServer

SEMAINES = 260
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail != "" else ""))


def _monte(graine):
    srv = SimServer()
    rep = srv.cmd_init({"config": "touffes_allee", "seed": graine, "vigueur_infinie": True})
    assert rep["ok"], rep
    return srv, rep


def _becher_le_bord(srv) -> None:
    for r in range(RANGS):
        fait = srv.cmd_action({"verb": "becher", "params": {},
                               "target": {"tile": MERES, "r": r, "c": COLS - 1}})["result"]
        assert fait["applied"], fait


def traversees(graine, beche: bool) -> dict:
    """{espèce: semaine de sa première pousse en face}, cinq ans durant."""
    srv, _ = _monte(graine)
    snap, vues = srv.cmd_snapshot({})["snapshot"], {}
    for semaine in range(SEMAINES + 1):
        if semaine:
            snap = srv.cmd_step_week({})["snapshot"]
        for p in snap["plants"]:
            if p["tile"] == EN_FACE:
                vues.setdefault(p["name"], semaine)
        if beche and snap["week_in_year"] == 1:
            _becher_le_bord(srv)
    return vues


def test_mise_en_scene():
    print("\n[A] la mise en scène")
    srv, rep = _monte(42)
    gs, pieds = srv.engine.game_state, srv.cmd_snapshot({})["snapshot"]["plants"]
    check("au registre, semaine 1, sans attente, ni herbes ni ceinture",
          "touffes_allee" in BANCS and gs["week"] == 1 and rep["warmup"] == 0 and gs["feral_off"]
          and gs.get("ceinture") is None)
    a, b = rep["world"]["tiles"]
    check("deux tuiles, une allée de 50 cm",
          b["origin_x_cm"] - a["origin_x_cm"] - 50 * a["cols"] == 50
          and a["origin_y_cm"] == b["origin_y_cm"])
    check("quatre mères du même côté, rien en face, rien sur le rang du bord",
          len(pieds) == len(PLACES_MERES) and {p["tile"] for p in pieds} == {MERES}
          and all(p["x_cm"] < 50 * (COLS - 1) for p in pieds),
          ", ".join(p["name"] for p in pieds))
    check("… en âge de courir", all(p["age_years"] > max(1.0, AGE_MIN) for p in pieds))
    champs = {nom: [v["values"] for v in srv.cmd_fields({"field": nom})["tiles"].values()]
              for nom in ("n", "p", "k", "ph", "altitude")}
    check("la même terre riche des deux côtés", all(x == y for x, y in champs.values()))


def test_traversees(graine):
    print(f"\n[B] EX-36, graine {graine}, {SEMAINES} semaines")
    libre, bechee = (traversees(graine, beche) for beche in (False, True))
    check("au moins une traversée sans bêche", libre, libre)
    check("aucune quand le bord est bêché chaque printemps", not bechee, bechee or "")


def main(args) -> int:
    test_mise_en_scene()
    for graine in [int(a) for a in args] or [42, 7, 2026]:
        test_traversees(graine)
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_touffes_allee] {n_ok}/{len(_results)} OK")
    return 0 if n_ok == len(_results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
