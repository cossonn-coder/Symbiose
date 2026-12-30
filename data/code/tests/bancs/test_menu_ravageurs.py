"""
SYMBIOSE — tests/bancs/test_menu_ravageurs.py
Le banc `menu_ravageurs` (relève des vivaces ⑤, exigence EX-37), joué par le pont.

  A. la mise en scène : mêmes plantes, même terre, une seule bête par tuile, tenue 26 semaines ;
  B. la chenille va à l'ortie, la limace laisse le thym ;
  C. sans ravageur, il ne manque presque rien : le ravageur est bien la seule cause.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_menu_ravageurs [graine …]
(les trois graines des exigences par défaut : 42 7 2026 ; `echange` en premier argument joue
les mêmes parties avec les deux tuiles échangées)
"""
import sys
from collections import defaultdict

import bancs
from bancs import BANCS, releve
from bancs.releve import MENU, QUANTITE, RAVAGEURS, SEMAINE_MENU
from tools.simserver import SimServer

SEMAINES = 26
SEUIL_CHENILLE, SEUIL_LIMACE = 4.0, 3.0
SANS_RAVAGEUR = 0.01             # feuillage manquant toléré quand rien ne mange
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail != "" else ""))


def _monte(graine):
    srv = SimServer()
    rep = srv.cmd_init({"config": "menu_ravageurs", "seed": graine})
    assert rep["ok"], rep
    return srv, rep


def _quantites(srv) -> dict:
    """{tuile: {bête: densités lues}}, toute la faune du banc, larves comprises."""
    return {t: {nom: {v for rang in champ.data for v in rang}
                for nom, champ in {**eco.populations, **eco.larvae}.items()}
            for t, eco in srv.engine.game_state["eco"].items()}


def _tenue(srv) -> bool:
    """Chaque tuile porte sa bête, à la quantité du banc partout, et aucune autre."""
    return all(lu == {releve.QUANTITE if nom == RAVAGEURS[t] else 0.0}
               for t, betes in _quantites(srv).items() for nom, lu in betes.items())


def manque(graine) -> tuple[dict, bool]:
    """Feuillage qui manque, moyenne des semaines vécues, par (tuile, plante) ; et la quantité
    de bêtes a-t-elle tenu chaque semaine ?"""
    srv, _ = _monte(graine)
    lu, tenue = defaultdict(list), True
    for _ in range(SEMAINES):
        for p in srv.cmd_step_week({})["snapshot"]["plants"]:
            lu[p["tile"], p["name"]].append(1.0 if p["dead"] else 1.0 - p["feuillage_bilan"])
        tenue &= _tenue(srv)
    return {cle: sum(v) / len(v) for cle, v in lu.items()}, tenue


def test_mise_en_scene():
    print("\n[A] la mise en scène")
    srv, rep = _monte(42)
    gs, pieds = srv.engine.game_state, srv.cmd_snapshot({})["snapshot"]["plants"]
    check("au registre, fin mai, sans attente, ni herbes ni ceinture",
          "menu_ravageurs" in BANCS and gs["week"] == SEMAINE_MENU and rep["warmup"] == 0
          and gs["feral_off"] and gs.get("ceinture") is None)
    par_tuile = {t: sorted((p["name"], p["x_cm"], p["y_cm"], p["age_years"], p["feuillage_bilan"])
                           for p in pieds if p["tile"] == t) for t in RAVAGEURS}
    check("les quatre mêmes plantes sur les deux tuiles, mêmes places, même âge",
          par_tuile["CHENILLES"] == par_tuile["LIMACES"]
          and len(par_tuile["LIMACES"]) == len(MENU) and len({p["age_years"] for p in pieds}) == 1)
    limaces = {t: sum(v["values"]) for t, v in srv.cmd_fields({"field": "limace"})["tiles"].items()}
    check("une seule bête par tuile, partout pareille, et aucune autre", _tenue(srv), limaces)


def dire(m) -> str:
    return " ; ".join(f"{t.lower()} : " + ", ".join(
        f"{nom.lower()} {m[t, nom]:.1%}" for nom in ("Ortie", "Thym", "Lavande", "Basilic"))
        for t in RAVAGEURS)


def test_menu(graine):
    print(f"\n[B] EX-37, graine {graine}, {SEMAINES} semaines")
    m, tenue = manque(graine)
    ortie, thym = m["CHENILLES", "Ortie"], m["CHENILLES", "Thym"]
    basilic, thym_limace = m["LIMACES", "Basilic"], m["LIMACES", "Thym"]
    check("la quantité de bêtes tient toute la partie", tenue)
    check("la chenille : au moins 4 fois plus à l'ortie qu'au thym",
          ortie >= SEUIL_CHENILLE * thym > 0.0, f"{ortie / thym:.1f} fois")
    check("la limace : au moins 3 fois plus au basilic qu'au thym",
          basilic >= SEUIL_LIMACE * thym_limace > 0.0, f"{basilic / thym_limace:.1f} fois")
    print(f"      feuillage manquant, {dire(m)}")


def test_sans_ravageur(graine):
    print(f"\n[C] le même banc sans une bête, graine {graine}")
    releve.QUANTITE = 0.0
    try:
        m, _ = manque(graine)
    finally:
        releve.QUANTITE = QUANTITE
    pire = max(m.values())
    check("il ne manque presque rien", pire < SANS_RAVAGEUR, f"{pire:.2%} au plus")


def main(args) -> int:
    if "echange" in args:
        bancs.BANCS["menu_ravageurs"] = lambda: releve.menu_ravageurs(("LIMACES", "CHENILLES"))
    test_mise_en_scene()
    for graine in [int(a) for a in args if a.isdigit()] or [42, 7, 2026]:
        test_menu(graine)
        test_sans_ravageur(graine)
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_menu_ravageurs] {n_ok}/{len(_results)} OK")
    return 0 if n_ok == len(_results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
