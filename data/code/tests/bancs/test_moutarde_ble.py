"""
SYMBIOSE — tests/bancs/test_moutarde_ble.py
Les bancs `moutarde_ble` et `moutarde_ble_couvert` (réseaux fongiques ④, exigences EX-28,
EX-29 et EX-30), joués par le pont, gestes compris.

  A. la mise en scène : deux terres jumelles, une seule différence ;
  B. après la moutarde, le réseau des racines est bien plus faible qu'après le blé, et le
     plantain d'après gagne moins de sucres et rougit plus ;
  C. la moutarde semée en septembre garde l'azote que l'hiver laverait.

📖 Ce que B ne dit PAS : d'où viennent les sucres perdus. Au printemps de l'an 2, réseau rendu
égal des deux côtés, l'écart ne bouge pas ; azote rendu égal, il tombe à 4 ou 5 % [graines 42,
7, 2026, une partie chacune]. La moutarde a pris plus d'azote que le blé, voilà tout. Le
pourpre, lui, vient du réseau et du phosphore : les deux rendus égaux, il disparaît.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_moutarde_ble [graine …]
(les trois graines des exigences par défaut : 42 7 2026 ; `echange` en premier argument joue
les mêmes parties avec les deux carrés échangés, `mesure` écrit les chiffres seuls)
"""
import sys

import bancs
from bancs import BANCS
from bancs import reseaux
from bancs.reseaux import COTE, PLANTAINS, SEMAINE_COUVERT
from tools.simserver import SimServer

DU, AU = 56, 78                    # EX-29 : semaines 4 à 26 de l'an 2
SEUIL_EX28, SEUIL_EX29, SEUIL_EX30 = 0.5, 0.9, 0.8
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail != "" else ""))


def _monte(banc, graine):
    srv = SimServer()
    rep = srv.cmd_init({"config": banc, "seed": graine})
    assert rep["ok"], rep
    return srv, rep


def _moyennes(srv, champ) -> dict:
    return {tuile: sum(v["values"]) / len(v["values"])
            for tuile, v in srv.cmd_fields({"field": champ})["tiles"].items()}


def _geste(srv, verbe, tuile, x, y, **params) -> dict:
    return srv.cmd_action({"verb": verbe, "params": params, "target": {
        "tile": tuile, "x_cm": x, "y_cm": y}})["result"]


def _vivantes(snap) -> list:
    return [p for p in snap["plants"] if not p["dead"]]


def _pourpre(p) -> bool:
    return any(signe["cause"] == "pourpre" for signe in p["leaf_symptoms"])


def _changer_de_culture(srv, snap) -> list:
    """La veille du deuxième printemps : arracher ce qui vit, planter neuf plantains de
    chaque côté. Renvoie les refus."""
    refus = []
    for p in _vivantes(snap):
        fait = _geste(srv, "deraciner", p["tile"], p["x_cm"], p["y_cm"])
        refus += [] if fait["applied"] else [fait["message"]]
    for tuile in ("MOUTARDE", "BLE"):
        for r, c in PLANTAINS:
            fait = _geste(srv, "planter", tuile, c * 50.0 + 25.0, r * 50.0 + 25.0,
                          species="plantain")
            refus += [] if fait["applied"] else [fait["message"]]
    return refus


def rotation(graine) -> dict:
    """La partie d'EX-28 et EX-29. Les semaines 1 à 3 de l'an 2, où le froid rougit tout le
    monde, sont hors du compte."""
    srv, _ = _monte("moutarde_ble", graine)
    lu = {t: {"sucres": 0.0, "pourpres": 0, "ete": 0, "pieds": 0} for t in ("MOUTARDE", "BLE")}
    snap = srv.cmd_snapshot({})["snapshot"]
    for semaine in range(1, AU + 1):
        if semaine == 53:
            restes, refus = len(_vivantes(snap)), _changer_de_culture(srv, snap)
        snap = srv.cmd_step_week({})["snapshot"]
        if semaine == DU:
            reseau = _moyennes(srv, "reseau_racines")
        if semaine >= DU:
            for p in _vivantes(snap):
                carre = lu[p["tile"]]
                carre["sucres"] += p["bilan"]
                carre["pieds"] += 1
                carre["pourpres"] += _pourpre(p)
                carre["ete"] += _pourpre(p) and semaine >= 66
    return {"reseau": reseau, "restes": restes, "refus": refus, **lu}


def couvert(graine) -> dict:
    srv, _ = _monte("moutarde_ble_couvert", graine)
    while srv.engine.game_state["week"] < 52:
        srv.cmd_step_week({})
    return {champ: _moyennes(srv, champ) for champ in ("n_milieu", "n_fond")}


def test_mise_en_scene():
    print("\n[A] deux terres jumelles")
    for banc, semaine, pieds in (("moutarde_ble", 1, {"MOUTARDE": COTE ** 2, "BLE": COTE ** 2}),
                                 ("moutarde_ble_couvert", SEMAINE_COUVERT, {"MOUTARDE": COTE ** 2})):
        srv, rep = _monte(banc, 42)
        gs = srv.engine.game_state
        check(f"{banc} : au registre, semaine {semaine}, ni attente, ni herbes, ni ceinture",
              banc in BANCS and gs["week"] == semaine and rep["warmup"] == 0
              and gs["feral_off"] and gs.get("ceinture") is None)
        champs = {nom: [v["values"] for v in srv.cmd_fields({"field": nom})["tiles"].values()]
                  for nom in ("n", "p", "k", "ph", "altitude", "om_stable", "structure_sol",
                              "n_milieu", "n_fond", "p_milieu", "p_fond",
                              "reseau_racines", "reseau_parasite")}
        check("… même terre, mêmes champignons, aux trois étages",
              all(a == b for a, b in champs.values()),
              [nom for nom, (a, b) in champs.items() if a != b] or "")
        compte = {}
        for p in _vivantes(srv.cmd_snapshot({})["snapshot"]):
            compte[p["tile"]] = compte.get(p["tile"], 0) + 1
        check("… un pied par parcelle", compte == pieds, compte)


def dire_rotation(lu) -> str:
    m, b = lu["MOUTARDE"], lu["BLE"]
    return (f"réseau {lu['reseau']['MOUTARDE']:.3f} contre {lu['reseau']['BLE']:.3f} ; sucres "
            f"{m['sucres']:.0f} contre {b['sucres']:.0f} ({100 * (m['sucres'] / b['sucres'] - 1):+.0f} %) ; "
            f"pourpres {m['pourpres']} contre {b['pourpres']} pieds × semaines sur {m['pieds']} et "
            f"{b['pieds']}, dont été {m['ete']} contre {b['ete']}")


def dire_couvert(lu) -> str:
    return " ; ".join(f"{champ} {v['MOUTARDE']:.2f} contre {v['NUE']:.2f} "
                      f"({100 * (v['MOUTARDE'] / v['NUE'] - 1):+.0f} %)" for champ, v in lu.items())


def test_rotation(graine):
    print(f"\n[B] EX-28 et EX-29, graine {graine}")
    lu = rotation(graine)
    m, b = lu["MOUTARDE"], lu["BLE"]
    check("les gestes passent, et rien ne vivait plus des deux cultures",
          not lu["refus"] and lu["restes"] == 0, lu["refus"] or "")
    check("EX-28 : le réseau après la moutarde, au plus la moitié d'après le blé",
          lu["reseau"]["MOUTARDE"] <= SEUIL_EX28 * lu["reseau"]["BLE"], dire_rotation(lu))
    check("autant de plantains des deux côtés", m["pieds"] == b["pieds"])
    check("EX-29 : au moins 10 % de sucres en moins", m["sucres"] <= SEUIL_EX29 * b["sucres"])
    check("… et plus de plantains pourpres, sans que tous le soient après le blé",
          m["pourpres"] > b["pourpres"] and b["pourpres"] < b["pieds"])


def test_couvert(graine):
    print(f"\n[C] EX-30, graine {graine}, semaines {SEMAINE_COUVERT} à 52")
    lu = couvert(graine)
    milieu = lu["n_milieu"]
    check("au moins 20 % d'azote en moins au milieu sous la moutarde",
          milieu["MOUTARDE"] <= SEUIL_EX30 * milieu["NUE"], dire_couvert(lu))


def echanger() -> None:
    """Les deux carrés de chaque banc changent de côté, le temps de ce lancement."""
    bancs.BANCS["moutarde_ble"] = lambda: reseaux.moutarde_ble(("BLE", "MOUTARDE"))
    bancs.BANCS["moutarde_ble_couvert"] = lambda: reseaux.moutarde_ble_couvert(("NUE", "MOUTARDE"))


def main(args) -> int:
    if "echange" in args:
        echanger()
    graines = [int(a) for a in args if a.isdigit()] or [42, 7, 2026]
    if "mesure" in args:
        for graine in graines:
            print(graine, dire_rotation(rotation(graine)), "|", dire_couvert(couvert(graine)))
        return 0
    test_mise_en_scene()
    for graine in graines:
        test_rotation(graine)
        test_couvert(graine)
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_moutarde_ble] {n_ok}/{len(_results)} OK")
    return 0 if n_ok == len(_results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
