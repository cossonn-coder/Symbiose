"""
SYMBIOSE — tests/test_tonne.py
Test ciblé de la TONNE À EAU (sprint TONNE À EAU ①, D153 §7), sur un monde `full` monté
par le pont.

  1. Commande : catalogue, colis S+1, à poser, autant qu'on veut.
  2. Pose : murs à gouttière, refus, places qui se remplissent, Atelier (pose, démontage).
  3. Pluie : lame × toit, toit partagé, sécheresse à zéro, évaporation d'été, hook du tick.
  4. Moustiques : gîte ouvert / couvert / vide ; le sol n'est pas touché ; densité qui monte.
  5. Gel : seuil, contenance réduite, tonne vidée épargnée.
  6. Vider, puiser (plein, partiel, vide), refus sans dépense.
  7. Atelier : couvercle, cerclage. 8. Opt-in : smoke sans tonne.

Lancement (depuis data/code) :  python3 -m tests.test_tonne
"""
import contextlib
import json
import math
import sys

from fields.ecofields.constants import BASE_RAIN, HUM_CAP, PLUIE_APPORT
from fields.sous_sol.eau import DOSE_MM, bornes_haut, en_mm
from sim import abri_lieu as AL
from sim import appentis as AP
from sim import atelier_batiment as AB
from sim import catalogue as CA
from sim import eau_arrosoir as EA
from sim import outils_objets as OO
from sim import tonne as TN
from sim import tonne_murs as TM
from sim import vigueur as V
from sim.weather import weather_state
from tools.simserver.server import SimServer

J = "joueur_1"
_results: list[tuple[str, bool]] = []
_srv = SimServer()


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _monde(n=0, vig=100.0, week=10):
    """Le monde de la session sans Atelier, `n` tonnes reçues, arrosoir vide en main."""
    gs = _srv.engine.game_state
    gs.update(week=week, seed=42, outils_objets={}, atelier={}, tonnes={})
    gs["appentis"][J] = {**gs["appentis"][J], "fagots": []}
    gs["boite"][J] = {"en_route": [], "colis": [], "lues": []}
    OO.init_outils_depart(gs, J)
    OO.saisir(gs, J, "arrosoir")
    OO.objets(gs, J)["arrosoir"]["eau"] = 0
    V.ensure_player(gs, J)["courante"] = vig
    for _ in range(n):
        TN.recevoir(gs, J)
    TN.maj_gites(gs)
    return gs


def _posee(litres=0.0, mur=("maison", "nord"), **k):
    gs = _monde(1, **k)
    assert TN.poser_tonne(gs, J, *mur)[0]
    t = TN.lire(gs, J)[0]
    t["eau_l"] = litres
    TN.maj_gites(gs)
    return gs, t


def _vig(gs):
    return V.ensure_player(gs, J)["courante"]


def _bloc():
    return _srv._snapshot()["player"]["tonnes"]


def _semaine(kind=None, gel=None):
    """Première semaine de la graine 42 qui convient (événement, gel)."""
    for w in range(1, 2000):
        ev, air, _ = weather_state(42, w)
        if (kind is None or ev.kind == kind) and (gel is None or (round(air, 2) < 0) == gel):
            return w
    raise AssertionError((kind, gel))


def _batir(gs, tile_id="E", r0=2, c0=3, orientation=0):
    """Un Atelier déjà bâti, façade sud, hors des ligneux du plot de gouttière."""
    gs["atelier"][J] = {"tile": tile_id, "r0": r0, "c0": c0, "orientation": orientation,
                        "etat": "bati", "semaine_pose": 1, "masse_bois": 0.0}


def test_commande():
    print("\n[1] commande")
    gs = _monde()
    check("au catalogue, à son prix", {"objet": "tonne", "type": "a_poser", "cout_vigueur":
          TN.COUT_COMMANDE, "rachat": False} in CA.offre_objets(gs, J))
    r = _srv.cmd_commander_objet({"objet": "tonne"})["result"]
    CA.commander(gs, J, "tonne")
    check("commandée deux fois, payée", r["applied"] and math.isclose(
          _vig(gs), 100.0 - 2 * TN.COUT_COMMANDE), r)
    check("rien avant le colis", TN.lire(gs, J) == [])
    CA.livrer_colis(gs)
    pris = _srv.cmd_prendre_colis({})["result"]
    check("colis pris : deux tonnes à poser, ids distincts",
          pris["pris"] == ["tonne", "tonne"] and _bloc()["a_poser"] == 2
          and [t["id"] for t in TN.lire(gs, J)] == [1, 2], pris)
    check("trop las : refus", not CA.commander(_monde(vig=5.0), J, "tonne")[0])


def test_pose():
    print("\n[2] pose")
    gs = _monde(6)
    cote = gs["appentis_lieu"]["cote"]
    murs = {(m["batiment"], m["facade"]): m for m in _bloc()["murs"]}
    check("murs proposés : longs pans de la maison, appentis",
          set(murs) == {("maison", "nord"), ("maison", "sud"), ("appentis", cote)}
          and all(m["possible"] for m in murs.values()))
    for b, f, mot in (("maison", "est", "gouttière"), ("atelier", "sud", "atelier"),
                      ("cabane", "sud", "cabane"), ("appentis", "nord", "gouttière")):
        fait, msg = TN.poser_tonne(gs, J, b, f)
        check(f"refus {b}/{f}", not fait and mot in msg and TN.a_poser(gs, J) == 6, msg)
    r = _srv.cmd_poser_tonne({"batiment": "maison", "facade": "nord"})["result"]
    t, m = _bloc()["posees"][0], murs["maison", "nord"]
    check("posée là où le pont l'annonçait, vide et ouverte", r["applied"]
          and (t["x_cm"], t["y_cm"]) == (m["x_cm"], m["y_cm"]) and t["niveau"] == "vide"
          and not t["couvercle"] and t["cerclage"] == "bon", t)
    faits = [TN.poser_tonne(gs, J, "maison", "nord") for _ in range(4)]
    ps = TN.posees(gs, J)
    check("quatre places au pied du mur, puis refus",
          [f for f, _ in faits] == [True] * 3 + [False] and "place" in faits[3][1], faits[3][1])
    check("côte à côte sans se toucher, dans l'allée", all(
        math.dist((a["x_cm"], a["y_cm"]), (b["x_cm"], b["y_cm"])) >= 2 * TM.RAYON_CM
        for a in ps for b in ps if a is not b)
        and not any(TM.plot_proche(gs, p["x_cm"], p["y_cm"])[3] for p in ps))
    a0, a1 = sorted((gs[k]["x0_cm"], gs[k]["x1_cm"]) for k in ("appentis_lieu", AL.CLE))
    check("contre le mur, ni devant l'appentis ni devant l'abri",
          all(a0[1] + TM.RAYON_CM <= p["x_cm"] <= a1[0] - TM.RAYON_CM for p in ps))
    check("plot voisin : la tuile du nord, au ras de la maison",
          all((p["tile"], p["r"]) == ("N", 10) for p in ps))
    check("aucune à poser → refus et aucun mur proposé",
          not TN.poser_tonne(_monde(), J, "maison", "sud")[0] and _bloc()["murs"] == [])

    gs = _monde(1, vig=1000.0)
    tile = next(t for t in gs["tiles"] if t.tile_id == "E")
    plantes, tile.plants = tile.plants, []
    _batir(gs)
    fait, msg = TN.poser_tonne(gs, J, "atelier", "sud")
    t = TN.lire(gs, J)[0]
    check("Atelier bâti : sur le plot de la gouttière", fait and (t["tile"], t["r"], t["c"])
          == ("E", 6, 3) and TM.plot_proche(gs, t["x_cm"], t["y_cm"])[3], msg)
    t.update(eau_l=50.0, couvercle=True)
    eco = gs["eco"]["E"]
    eco.humidite.set(6, 3, 0.2)
    check("Atelier démonté : vidée au pied, à reposer, couvercle gardé",
          AB.demonter_atelier(gs, J)[0] and TN.a_poser(gs, J) == 1 and t["eau_l"] == 0.0
          and t["couvercle"] and eco.humidite.at_plot(6, 3) > 0.2)
    _batir(gs)
    gs["atelier"][J]["etat"] = "chantier"
    check("chantier : pas encore de toit", not TN.poser_tonne(gs, J, "atelier", "sud")[0])
    tile.plants = plantes


def test_pluie():
    print("\n[3] pluie")
    pan = 32.0
    gs, t = _posee(week=_semaine("Pluie prolongée", gel=False))
    TN.tick_tonnes(gs)
    attendu = (BASE_RAIN + PLUIE_APPORT["Pluie prolongée"]) * pan * TN.K_TONNE
    check("lame × pan × K", math.isclose(t["eau_l"], attendu, abs_tol=1e-3), t["eau_l"])
    gs, t = _posee(150.0, week=_semaine("Pluie prolongée", gel=False))
    TN.recevoir(gs, J)
    TN.poser_tonne(gs, J, "maison", "nord")
    TN.tick_tonnes(gs)
    t2 = TN.lire(gs, J)[1]
    check("bornée ; le trop-plein va à la voisine, pas compté deux fois",
          t["eau_l"] == TN.CONTENANCE_L
          and math.isclose(t2["eau_l"], attendu - 50.0, abs_tol=1e-3), (t["eau_l"], t2["eau_l"]))
    gs, t = _posee(50.0, week=_semaine("Sécheresse"))
    t["couvercle"] = True
    TN.tick_tonnes(gs)
    check("sécheresse : pas une goutte, jamais négatif", t["eau_l"] == 50.0)
    ete = next(w for w in range(14, 27) if weather_state(42, w)[0].kind == "Beau temps")
    niveaux = []
    for couvercle in (True, False):
        gs, t = _posee(50.0, week=ete)
        t["couvercle"] = couvercle
        TN.tick_tonnes(gs)
        niveaux.append(t["eau_l"])
    check("été : une tonne ouverte s'évapore", math.isclose(
          niveaux[0] - niveaux[1], TN.EVAPORATION_L), niveaux)
    gs, t = _posee(week=12)
    with contextlib.redirect_stdout(sys.stderr):
        _srv.engine.tick_semaine()
    check("branchée au pas hebdomadaire", t["eau_l"] > 0.0 and gs["week"] == 13, t["eau_l"])
    check("mots du niveau", [TN.niveau({"eau_l": x}) for x in (9.9, 10, 70, 160, 160.1)]
          == ["vide", "basse", "à moitié", "à moitié", "pleine"])


def test_moustiques():
    print("\n[4] moustiques")
    gs, t = _posee(100.0)
    eco = gs["eco"]["N"]
    champ = eco.populations["moustique"]
    tile = next(x for x in gs["tiles"] if x.tile_id == "N")
    surface = [list(l) for l in eco.eau_surface.data]

    def densite():
        champ.fill(0.0)
        for _ in range(8):
            champ.tick(eco, tile, [], [], 24)
        return champ.at_plot(t["r"], t["c"])
    eco.temperature.fill(18.0)
    ouverte = densite()
    voisin = champ.at_plot(t["r"], t["c"] + 3)
    t["couvercle"] = True
    TN.maj_gites(gs)
    couverte, gite = densite(), eco.eau_tonnes
    check("ouverte : les moustiques viennent, sur son plot ; couverte : personne",
          ouverte > 0.1 and voisin == 0.0 and couverte == 0.0 and gite is None,
          (ouverte, couverte))
    check("l'eau de surface du sol n'a pas bougé",
          surface == [list(l) for l in eco.eau_surface.data])
    gs, t = _posee(100.0)
    TN.vider_tonne(gs, J)
    check("vidée : plus de gîte", gs["eco"]["N"].eau_tonnes is None)


def test_gel():
    print("\n[5] gel")
    w = _semaine(gel=True)
    gs, t = _posee(170.0, week=w)
    TN.tick_tonnes(gs)
    check("pleine au gel : cerclage sauté, moitié perdue", not t["cerclage_ok"]
          and t["eau_l"] == 100.0 and _bloc()["posees"][0]["cerclage"] == "sauté", t["eau_l"])
    TN.tick_tonnes(gs)
    check("elle ne tient plus que la moitié", t["eau_l"] == 100.0)
    gs, t = _posee(100.0, week=w)
    TN.tick_tonnes(gs)
    check("à moitié : elle tient", t["cerclage_ok"])
    gs, t = _posee(200.0, week=_semaine("Pluie prolongée", gel=False))
    TN.tick_tonnes(gs)
    check("pleine sans gel : elle tient", t["cerclage_ok"] and t["eau_l"] == 200.0)


def test_eau():
    print("\n[6] vider, puiser")
    gs, t = _posee(20.0)
    eco = gs["eco"]["N"]
    hum = eco.humidite
    hum.set(t["r"], t["c"], 0.2)                  # terre sèche : les bancs d'avant y ont versé
    eco.mm_milieu[t["r"]][t["c"]] = eco.mm_fond[t["r"]][t["c"]] = 0.0

    def dans_la_terre():
        return (en_mm(hum.at_plot(t["r"], t["c"]), *bornes_haut(eco, t["r"], t["c"]))
                + eco.mm_milieu[t["r"]][t["c"]] + eco.mm_fond[t["r"]][t["c"]])

    avant = dans_la_terre()
    r = _srv.cmd_vider_tonne({"tonne": t["id"]})["result"]
    # Attente changée au sprint trois profondeurs ④ (DEC-10) : 20 litres ne montent plus
    # l'humidité de deux pas de 0,5, ils versent deux doses de 40 mm sur les trois étages.
    check("vidée : l'eau au plot voisin, au barème d'arroser", r["applied"] and t["eau_l"] == 0.0
          and math.isclose(dans_la_terre() - avant, 2 * DOSE_MM)
          and math.isclose(_vig(gs), 100.0 - TN.COUT_VIDER), r)
    check("déjà vide : refus sans dépense", not TN.vider_tonne(gs, J)[0]
          and math.isclose(_vig(gs), 100.0 - TN.COUT_VIDER))
    t["eau_l"] = 200.0
    TN.vider_tonne(gs, J)
    check("le sol ne boit pas plus que ses pores", hum.at_plot(t["r"], t["c"]) == HUM_CAP)

    gs, t = _posee(100.0)
    arrosoir = OO.objets(gs, J)["arrosoir"]
    r = _srv.cmd_remplir({"source": "tonne"})["result"]
    check("arrosoir plein, 40 L de moins, coût 1", r["applied"] and arrosoir["eau"] == 4
          and t["eau_l"] == 60.0 and math.isclose(_vig(gs), 99.0), r)
    check("déjà plein : refus, tonne intacte", not EA.remplir(gs, J, "tonne")[0]
          and t["eau_l"] == 60.0)
    arrosoir["eau"], t["eau_l"] = 1, 25.0
    fait, msg = EA.remplir(gs, J, "tonne")
    check("fond de tonne : remplissage partiel", fait and arrosoir["eau"] == 3
          and t["eau_l"] == 5.0 and "pas plein" in msg, msg)
    v = _vig(gs)
    fait, msg = EA.remplir(gs, J, "tonne")
    check("tonne vide : refus sans dépense", not fait and "vide" in msg and _vig(gs) == v, msg)
    check("tonne inconnue : refus", not EA.remplir(gs, J, "tonne", 99)[0]
          and not TN.vider_tonne(gs, J, 99)[0])
    TN.recevoir(gs, J)
    TN.poser_tonne(gs, J, "maison", "sud")
    TN.lire(gs, J)[1]["eau_l"] = 80.0
    check("sans désignation : celle qui a de l'eau", EA.remplir(gs, J, "tonne")[0]
          and TN.lire(gs, J)[1]["eau_l"] == 70.0)
    gs, t = _posee(100.0, vig=0.5)
    check("trop las : ni eau ni Vigueur", not EA.remplir(gs, J, "tonne")[0]
          and not TN.vider_tonne(gs, J)[0] and t["eau_l"] == 100.0 and _vig(gs) == 0.5)
    check("messages mal formés → erreur", not _srv.cmd_vider_tonne({"tonne": "a"})["ok"]
          and not _srv.cmd_poser_tonne({"batiment": "maison"})["ok"]
          and not _srv.cmd_remplir({"source": "tonne", "tonne": True})["ok"]
          and not _srv.cmd_construire({"recette": "couvercle", "tonne": "a"})["ok"])


def test_atelier():
    print("\n[7] couvercle, cerclage")
    gs, t = _posee(100.0)

    def faire(recette):
        return _srv.cmd_construire({"recette": recette, "tonne": t["id"]})["result"]
    check("sans Atelier : refus", "atelier" in faire("couvercle")["message"])
    _batir(gs)
    r, ap = faire("couvercle"), _srv._snapshot()["player"]["appentis"]
    check("sans bois : refus, et le pont le dit", not r["applied"] and "bois" in r["message"]
          and not ap["bois_couvercle"] and not ap["bois_cerclage"], r)
    AP.garder_fagot(gs, J, "frene", 3.0, 6.0, 90.0, False)
    AP.garder_fagot(gs, J, "noisetier", 2.0, 2.0, 180.0, True)
    ap = _srv._snapshot()["player"]["appentis"]
    check("bois rentré : le pont le dit", ap["bois_couvercle"] and ap["bois_cerclage"])
    v, r = _vig(gs), faire("couvercle")
    check("couvercle posé, bois et Vigueur payés, gîte fermé", r["applied"] and t["couvercle"]
          and _vig(gs) < v and sum(f["masse"] for f in gs["appentis"][J]["fagots"]) == 3.0
          and gs["eco"]["N"].eau_tonnes is None, r)
    v = _vig(gs)
    check("refus sans dépense : déjà couverte, cerclage intact", not faire("couvercle")["applied"]
          and not faire("cerclage")["applied"] and _vig(gs) == v)
    t["cerclage_ok"] = False
    r = faire("cerclage")
    check("cerclée de neuf : elle retient tout", r["applied"] and t["cerclage_ok"]
          and TN.contenance(t) == TN.CONTENANCE_L, r)


def test_opt_in():
    print("\n[8] opt-in")
    json.dumps(_monde(2)["tonnes"])
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "smoke", "seed": 42})
        srv.engine.tick_semaine()
    gs = srv.engine.game_state
    check("smoke : ni offre, ni état, ni bloc", "tonnes" not in gs
          and "tonne" not in [a["objet"] for a in CA.offre_objets(gs, J)]
          and srv._snapshot()["player"]["tonnes"] is None
          and all(e.eau_tonnes is None for e in gs["eco"].values()))


if __name__ == "__main__":
    with contextlib.redirect_stdout(sys.stderr):
        _srv.cmd_init({"config": "full", "seed": 42})
    for t in (test_commande, test_pose, test_pluie, test_moustiques, test_gel, test_eau,
              test_atelier, test_opt_in):
        t()
    ok = all(c for _, c in _results)
    print(f"\n[test_tonne] {'PASS' if ok else 'FAIL'} "
          f"({sum(c for _, c in _results)}/{len(_results)})")
    sys.exit(0 if ok else 1)
