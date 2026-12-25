"""
SYMBIOSE — tests/bancs/test_souches.py
Les bancs `souches` et `souches_arbres` (réseaux fongiques ④, exigences EX-24 et EX-45),
joués par le pont.

  A. la mise en scène ;
  B. sur la souche déjà prise par les champignons du bois, le parasite prend au plus la
     moitié de ce qu'il prend sur l'autre, deux ans après ;
  C. il vide un pommier affaibli de ses réserves, et laisse un pommier sain tranquille.

📖 La souche libre se peuple toute seule de champignons du bois, et les deux se valent dès la
deuxième année. L'écart de B est donc une AVANCE prise les premiers mois, qui se referme.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_souches [graine …]
(les trois graines des exigences par défaut : 42 7 2026 ; `echange` en premier argument joue
les mêmes parties avec les tuiles échangées, `mesure` écrit les chiffres seuls)
"""
import sys

import bancs
from bancs import BANCS
from bancs import reseaux
from bancs.reseaux import COTE, SEMAINE_ARBRES, SOUCHE
from tools.simserver import SimServer

SEMAINES_SOUCHES, SEMAINES_ARBRES = 104, 26
SEUIL_EX24, SEUIL_AFFAIBLI, ECART_SAIN = 0.5, 0.95, 0.001
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail != "" else ""))


def _monte(banc, graine):
    srv = SimServer()
    rep = srv.cmd_init({"config": banc, "seed": graine})
    assert rep["ok"], rep
    return srv, rep


def _sur_la_souche(srv, champ) -> dict:
    return {tuile: sum(v["values"][r * COTE + c] for r, c in SOUCHE) / len(SOUCHE)
            for tuile, v in srv.cmd_fields({"field": champ})["tiles"].items()}


def _arbres(srv) -> dict:
    return {p["tile"]: p for p in srv.cmd_snapshot({})["snapshot"]["plants"]}


def souches(graine) -> dict:
    srv, _ = _monte("souches", graine)
    for _ in range(SEMAINES_SOUCHES):
        srv.cmd_step_week({})
    return {champ: _sur_la_souche(srv, champ) for champ in ("reseau_parasite", "reseau_bois")}


def arbres(graine) -> dict:
    """Réserves des quatre pommiers en fin de partie ; un arbre mort n'en a plus."""
    srv, _ = _monte("souches_arbres", graine)
    for _ in range(SEMAINES_ARBRES):
        srv.cmd_step_week({})
    return {tuile: 0.0 if p["dead"] else p["reserves"] for tuile, p in _arbres(srv).items()}


def test_mise_en_scene():
    print("\n[A] la mise en scène")
    srv, rep = _monte("souches", 42)
    gs = srv.engine.game_state
    check("souches : au registre, semaine 1, sans attente, ni herbes ni ceinture",
          "souches" in BANCS and gs["week"] == 1 and rep["warmup"] == 0 and gs["feral_off"]
          and gs.get("ceinture") is None)
    bois, parasite = _sur_la_souche(srv, "reseau_bois"), srv.cmd_fields(
        {"field": "reseau_parasite"})["tiles"]
    check("… une souche prise, l'autre pas ; le même parasite au bord des deux, pas dessus",
          bois == {"OCCUPEE": 1.0, "LIBRE": 0.0}
          and parasite["OCCUPEE"]["values"] == parasite["LIBRE"]["values"]
          and max(parasite["LIBRE"]["values"]) > 0.0
          and set(_sur_la_souche(srv, "reseau_parasite").values()) == {0.0}, bois)
    check("… et le même bois", len({repr([p.masse for r, c in SOUCHE for p in eco.litiere[r][c]])
                                    for eco in gs["eco"].values()}) == 1)
    srv, rep = _monte("souches_arbres", 42)
    gs, pieds = srv.engine.game_state, _arbres(srv)
    check("souches_arbres : au registre, en juin, sans attente, ni herbes ni ceinture",
          "souches_arbres" in BANCS and gs["week"] == SEMAINE_ARBRES and rep["warmup"] == 0
          and gs["feral_off"] and gs.get("ceinture") is None)
    check("… quatre pommiers du même âge, deux affaiblis",
          len(pieds) == 4 and len({(p["name"], p["age_years"]) for p in pieds.values()}) == 1
          and [pieds[t]["reserves"] for t in ("SAIN", "SAIN_PARASITE", "AFFAIBLI",
                                              "AFFAIBLI_PARASITE")] == [1.0, 1.0, 0.1, 0.1])


def dire_souches(lu) -> str:
    p, b = lu["reseau_parasite"], lu["reseau_bois"]
    return (f"parasite {p['OCCUPEE']:.3f} contre {p['LIBRE']:.3f} (rapport "
            f"{p['OCCUPEE'] / p['LIBRE']:.2f}) ; champignons du bois {b['OCCUPEE']:.2f} "
            f"contre {b['LIBRE']:.2f}")


def dire_arbres(r) -> str:
    return (f"affaibli {r['AFFAIBLI']:.3f} seul, {r['AFFAIBLI_PARASITE']:.3f} avec le parasite ; "
            f"sain {r['SAIN']:.3f} et {r['SAIN_PARASITE']:.3f}")


def test_souches(graine):
    print(f"\n[B] EX-24, graine {graine}, {SEMAINES_SOUCHES} semaines")
    lu = souches(graine)
    parasite = lu["reseau_parasite"]
    check("le parasite a gagné la souche libre", parasite["LIBRE"] > 0.1, dire_souches(lu))
    check("sur la souche occupée, au plus la moitié",
          parasite["OCCUPEE"] <= SEUIL_EX24 * parasite["LIBRE"])


def test_arbres(graine):
    print(f"\n[C] EX-45, graine {graine}, {SEMAINES_ARBRES} semaines")
    r = arbres(graine)
    check("affaibli : au moins 5 % de réserves en moins avec le parasite",
          r["AFFAIBLI_PARASITE"] <= SEUIL_AFFAIBLI * r["AFFAIBLI"], dire_arbres(r))
    check("… et les quatre arbres vivent encore", min(r.values()) > 0.0)
    check("sain : aucun écart", abs(r["SAIN_PARASITE"] - r["SAIN"]) < ECART_SAIN)


def echanger() -> None:
    """Chaque tuile et son témoin changent de place, le temps de ce lancement."""
    bancs.BANCS["souches"] = lambda: reseaux.souches(("LIBRE", "OCCUPEE"))
    bancs.BANCS["souches_arbres"] = lambda: reseaux.souches_arbres(
        ("AFFAIBLI_PARASITE", "AFFAIBLI", "SAIN_PARASITE", "SAIN"))


def main(args) -> int:
    if "echange" in args:
        echanger()
    graines = [int(a) for a in args if a.isdigit()] or [42, 7, 2026]
    if "mesure" in args:
        for graine in graines:
            print(graine, dire_souches(souches(graine)), "|", dire_arbres(arbres(graine)))
        return 0
    test_mise_en_scene()
    for graine in graines:
        test_souches(graine)
        test_arbres(graine)
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_souches] {n_ok}/{len(_results)} OK")
    return 0 if n_ok == len(_results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
