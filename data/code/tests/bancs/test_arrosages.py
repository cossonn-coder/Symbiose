"""
SYMBIOSE — tests/bancs/test_arrosages.py
Le banc `arrosages` (nourriture et racines ④, exigence EX-22), joué par le pont.

  A. la mise en scène : deux tuiles jumelles, un plantain par parcelle, et de l'eau tant
     qu'on en verse ;
  B. ce qu'il montre : la même eau, versée d'un coup toutes les quatre semaines, fait
     descendre les racines ; versée chaque semaine, elle les laisse en haut.

Sans pluie, la graine n'y change presque rien : les trois valent UNE SEULE MESURE.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_arrosages [graine …]
(les trois graines d'EX-22 par défaut : 42 7 2026)
"""
import sys

from bancs import BANCS
from bancs.racines import SEMAINE_ARROSAGES
from tools.simserver import SimServer

SEMAINES = 20
SEUIL_EX22 = 1.05
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail != "" else ""))


def _monte(graine):
    srv = SimServer()
    premiere = SEMAINE_ARROSAGES + 1       # le ciel d'une semaine se lit au snapshot suivant
    rep = srv.cmd_init({"config": "arrosages", "seed": graine, "vigueur_infinie": True,
                        "temps_impose": {str(s): "sec" for s in
                                         range(premiere, premiere + SEMAINES)}})
    assert rep["ok"], rep
    return srv, rep


def _place(p):
    return p["tile"], p["x_cm"], p["y_cm"]


def _carres(srv):
    """Les deux moitiés de la liste des pieds, rangés par place."""
    places = sorted(_place(p) for p in srv.cmd_snapshot({})["snapshot"]["plants"])
    moitie = len(places) // 2
    return places[:moitie], places[moitie:]


def _dose(srv, place) -> bool:
    tuile, x, y = place
    return srv.cmd_action({"verb": "arroser", "params": {}, "target": {
        "tile": tuile, "x_cm": x, "y_cm": y}})["result"]["applied"]


def test_mise_en_scene():
    print("\n[A] deux tuiles jumelles")
    srv, rep = _monte(42)
    gs = srv.engine.game_state
    check("au registre des bancs", "arrosages" in BANCS)
    check("départ en mai, sans attente, ni herbes sauvages ni ceinture",
          gs["week"] == SEMAINE_ARROSAGES and rep["warmup"] == 0 and gs["feral_off"]
          and gs.get("ceinture") is None)
    champs = {nom: [v["values"] for v in srv.cmd_fields({"field": nom})["tiles"].values()]
              for nom in ("n", "p", "k", "ph", "altitude", "eau_haut", "eau_milieu", "eau_fond",
                          "n_milieu", "n_fond")}
    check("même terre, même eau, aux trois étages",
          all(a == b and len(set(a)) == 1 for a, b in champs.values()))
    un, deux = _carres(srv)
    check("deux carrés égaux, une tuile chacun, aux mêmes places",
          len(un) == len(deux) == 9 and len({t for t, *_ in un}) == 1
          and [q[1:] for q in un] == [q[1:] for q in deux] and un[0][0] != deux[0][0])
    check("un seul plantain par parcelle",
          len({(t, x // 50, y // 50) for t, x, y in un + deux}) == 18)
    check("l'eau n'est pas comptée : quarante doses de suite passent",
          all(_dose(srv, un[0]) for _ in range(40)))


def test_ex22(graine):
    print(f"\n[B] EX-22, graine {graine}, {SEMAINES} semaines sans pluie")
    srv, _ = _monte(graine)
    rare, souvent = _carres(srv)
    verse = {"rare": 0, "souvent": 0}
    for semaine in range(SEMAINES):
        for nom, carre, fois in (("rare", rare, 0 if semaine % 4 else 4), ("souvent", souvent, 1)):
            verse[nom] += sum(_dose(srv, place) for place in carre for _ in range(fois))
        snap = srv.cmd_step_week({})["snapshot"]
    pieds = {_place(p): p["racines_etages"] for p in snap["plants"] if not p["dead"]}
    check("tous vivants, et la même eau des deux côtés",
          len(pieds) == 18 and verse["rare"] == verse["souvent"] == 9 * SEMAINES, verse)
    bas = [sum(sum(pieds[q][1:]) for q in carre) / len(carre) for carre in (rare, souvent)]
    check("au moins 5 % de racines de plus au milieu et au fond avec le gros arrosage rare",
          bas[0] >= SEUIL_EX22 * bas[1], f"{bas[0]:.3f} contre {bas[1]:.3f}")


def main(graines) -> int:
    test_mise_en_scene()
    for graine in graines:
        test_ex22(graine)
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_arrosages] {n_ok}/{len(_results)} OK")
    return 0 if n_ok == len(_results) else 1


if __name__ == "__main__":
    sys.exit(main([int(a) for a in sys.argv[1:]] or [42, 7, 2026]))
