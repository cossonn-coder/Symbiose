"""
SYMBIOSE — tests/bancs/test_moutarde_ble.py
Les bancs `moutarde_ble` et `moutarde_ble_couvert` (réseaux fongiques ④, exigences EX-28,
EX-29 et EX-30), joués par le pont, gestes compris.

  A. la mise en scène : deux terres jumelles, une seule différence, et aucune gelée tardive ;
  B. après la moutarde, le réseau des racines est bien plus faible qu'après le blé, et le
     plantain d'après rougit plus, qu'on en plante neuf ou qu'on en serre dix-huit, et sous un
     ciel qui gèle en mars. EX-29 se juge sur la couleur (DEC-64) et sur son seul semis, dix-huit
     pieds en trois rangs à un mètre : au moins 100 plantains × semaines pourpres de plus. Les
     sucres s'impriment, sans verdict : ils baissent autant quand les champignons n'y sont pour rien ;
  C. la moutarde semée en septembre garde l'azote que l'hiver laverait ;
  D. `moutarde_puis_plantain` s'ouvre sur la leçon déjà visible, et pour plusieurs semaines.

📖 Ce que B ne dit PAS : d'où viennent les sucres perdus, 22 / 33 / 21 % [neuf plantains, graines
42, 7, 2026, une partie chacune]. Au printemps de l'an 2, réseau rendu égal des deux côtés,
l'écart ne bouge pas ; azote rendu égal, il tombe à 8 / 16 / 7 %. Cet azote ne vient pas de ce
que la moutarde aurait pris : rendu égal à la fin des deux cultures, il laisse l'écart à 20 / 35 /
20 %. Il vient de la paille du blé : la même litière des deux côtés, et il tombe à 8 / 14 / 4 %.
Le pourpre, lui, vient du réseau : rendu égal au printemps, il passe de 112 / 101 / 112 pieds ×
semaines à 21 / 2 / 29.
Depuis la relève des vivaces ③ (chaque ravageur a son menu), les sucres perdus tombent à 11 / 15 /
15 % : une part venait des chenilles que la moutarde attire et qui mangeaient le plantain. Sans
aucune chenille, l'ancien moteur donne 14 / 17 / 13 %. Les parts citées plus haut datent d'avant.
La limace, plus nombreuse sous la paille du blé, cachait une autre part de l'écart, jusqu'à
l'inverser graine 11 ; elle ne touche plus guère au plantain (part 0,3 à son menu) : 13 / 18 / 17 %.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_moutarde_ble [graine …]
(les trois graines des exigences par défaut : 42 7 2026 ; `echange` en premier argument joue
les mêmes parties avec les deux carrés échangés, `mesure` écrit les chiffres seuls)
"""
import sys

import bancs
from bancs import BANCS
from bancs import reseaux
from bancs.reseaux import COTE, GELEE, PLANTAINS, SEMAINE_COUVERT, SEMAINE_LECON, TOUT
from sim.signes_visibles import pourpre_visible
from sim.temps_impose import temps_force
from sim.weather import weather_at, weather_state
from tools.simserver import SimServer

DU, AU = 56, 78                    # EX-29 : semaines 4 à 26 de l'an 2
SEUIL_EX28, SEUIL_EX29, SEUIL_EX30 = 0.5, 100, 0.8
# Le semis d'EX-29 : six pieds par rang, un rang par mètre. Son seuil ne vaut que pour lui : à neuf
# pieds le jeu est au bord (+99 graine 7) ; serrés, il passe même sans l'effet des champignons
# (+129 graine 42) [audit du 2026-12-31].
RANGS = [(r, c) for r in range(6) for c in (1, 3, 5)]
# Toutes les graines de la banque, coude à coude : le pire des douze semis essayés. Le réseau
# livrait alors du phosphore même aux plantes rassasiées ; serrés, les plantains d'après blé
# vidaient le haut dans l'été, et l'écart de sucres se refermait : sous 10 % à 10 graines sur 17,
# du mauvais côté à la 11. Depuis qu'il ne livre que ce qui manque (DEC-53),
# il tenait partout, mais grâce aux chenilles de la moutarde : les sucres serrés ne se jugent plus (DEC-55).
SERRES = TOUT[:2 * len(PLANTAINS)]
GRAINE_SERREE = 11                 # la pire en semis serré, avant comme après DEC-53
GRAINE_GEL = 5                     # son ciel gèle fort en semaine 3 : tout le semis y passerait
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail != "" else ""))


def _monte(banc, graine):
    srv = SimServer()
    rep = srv.cmd_init({"config": banc, "seed": graine, "vigueur_infinie": True})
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


def _changer_de_culture(srv, snap, semis) -> list:
    """La veille du deuxième printemps : arracher ce qui vit, planter les plantains, les
    mêmes places de chaque côté. Renvoie les refus."""
    refus = []
    for p in _vivantes(snap):
        fait = _geste(srv, "deraciner", p["tile"], p["x_cm"], p["y_cm"])
        refus += [] if fait["applied"] else [fait["message"]]
    for tuile in ("MOUTARDE", "BLE"):
        for r, c in semis:
            fait = _geste(srv, "planter", tuile, c * 50.0 + 25.0, r * 50.0 + 25.0,
                          species="plantain")
            refus += [] if fait["applied"] else [fait["message"]]
    return refus


def rotation(graine, semis=PLANTAINS) -> dict:
    """La partie d'EX-28 et EX-29. Les semaines 1 à 3 de l'an 2, où le froid rougit tout le
    monde, sont hors du compte."""
    srv, _ = _monte("moutarde_ble", graine)
    lu = {t: {"sucres": 0.0, "pourpres": 0, "ete": 0, "pieds": 0} for t in ("MOUTARDE", "BLE")}
    snap = srv.cmd_snapshot({})["snapshot"]
    for semaine in range(1, AU + 1):
        if semaine == 53:
            restes, refus = len(_vivantes(snap)), _changer_de_culture(srv, snap, semis)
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
    gelees, touchees = 0, set()
    for graine in range(40):
        partie = {"seed": graine}
        reseaux.post_init_moutarde_ble(partie, "")
        for semaine in range(1, 105):
            joue = weather_state(graine, semaine, temps_force(partie, semaine))[0]
            gelees += joue.kind == GELEE
            if joue != weather_at(graine, semaine):
                touchees.add((semaine - 1) % 52 + 1)
    check("aucune gelée tardive en deux printemps, et le reste de l'année au ciel de la graine",
          gelees == 0 and touchees <= set(range(2, 10)), (gelees, touchees))


def dire_rotation(lu) -> str:
    m, b = lu["MOUTARDE"], lu["BLE"]
    return (f"réseau {lu['reseau']['MOUTARDE']:.3f} contre {lu['reseau']['BLE']:.3f} ; sucres "
            f"{m['sucres']:.0f} contre {b['sucres']:.0f} ({100 * (m['sucres'] / b['sucres'] - 1):+.0f} %) ; "
            f"pourpres {m['pourpres']} contre {b['pourpres']} pieds × semaines sur {m['pieds']} et "
            f"{b['pieds']}, dont été {m['ete']} contre {b['ete']}")


def dire_couvert(lu) -> str:
    return " ; ".join(f"{champ} {v['MOUTARDE']:.2f} contre {v['NUE']:.2f} "
                      f"({100 * (v['MOUTARDE'] / v['NUE'] - 1):+.0f} %)" for champ, v in lu.items())


def test_rotation(graine, semis=PLANTAINS):
    print(f"\n[B] EX-28 et EX-29, graine {graine}, {len(semis)} plantains par carré"
          + (" en trois rangs" if semis is RANGS else " serrés" if semis is SERRES else ""))
    lu = rotation(graine, semis)
    m, b = lu["MOUTARDE"], lu["BLE"]
    check("les gestes passent, et rien ne vivait plus des deux cultures",
          not lu["refus"] and lu["restes"] == 0, lu["refus"] or "")
    check("EX-28 : le réseau après la moutarde, au plus la moitié d'après le blé",
          lu["reseau"]["MOUTARDE"] <= SEUIL_EX28 * lu["reseau"]["BLE"], dire_rotation(lu))
    if semis is PLANTAINS:                       # serrés, un pied ou deux manquent parfois
        check("autant de plantains des deux côtés", m["pieds"] == b["pieds"])
    # Les sucres ne sont que dits (DEC-55, puis DEC-64 pour tous les semis). Serrés, l'écart tenait
    # par les chenilles que la moutarde attire, et qui ne mangent plus guère de plantain ; espacés,
    # il vient de la paille du blé, et reste le même quand la moutarde nourrit les champignons.
    # Avant DEC-64, à neuf pieds : « EX-29 : au moins 10 % de sucres en moins ».
    print(f"  (dit, non vérifié) sucres {100 * (m['sucres'] / b['sucres'] - 1):+.0f} %")
    if semis is RANGS:
        check(f"EX-29 : au moins {SEUIL_EX29} plantains × semaines pourpres de plus",
              m["pourpres"] >= b["pourpres"] + SEUIL_EX29, f"{m['pourpres'] - b['pourpres']:+d}")
    # Contrôle de sens, trop large pour prouver : il reste vert sans l'effet des champignons.
    check("plus de plantains pourpres, sans que tous le soient après le blé",
          m["pourpres"] > b["pourpres"] and b["pourpres"] < b["pieds"])


def test_couvert(graine):
    print(f"\n[C] EX-30, graine {graine}, semaines {SEMAINE_COUVERT} à 52")
    lu = couvert(graine)
    milieu = lu["n_milieu"]
    check("au moins 20 % d'azote en moins au milieu sous la moutarde",
          milieu["MOUTARDE"] <= SEUIL_EX30 * milieu["NUE"], dire_couvert(lu))


def test_lecon(graine):
    print(f"\n[D] moutarde_puis_plantain, graine {graine}")
    srv, rep = _monte("moutarde_puis_plantain", graine)
    snap = srv.cmd_snapshot({})["snapshot"]
    check("ouvre au printemps de l'an 2, sans attente, plantains seuls en terre",
          snap["week"] == SEMAINE_LECON + 1 and rep["warmup"] == 0
          and {p["species"] for p in _vivantes(snap)} == {"PlantainLanceole"},
          snap["week"])
    suite = []                        # plantains que l'écran montre pourpres, semaine par semaine
    for _ in range(10):
        vus = {"MOUTARDE": 0, "BLE": 0}
        for p in _vivantes(snap):
            vus[p["tile"]] += pourpre_visible(p["leaf_symptoms"], snap["season"]) > 0.0
        suite.append((vus["MOUTARDE"], vus["BLE"]))
        snap = srv.cmd_step_week({})["snapshot"]
    check("cinq semaines au moins, tout le carré moutarde est pourpre et rien côté blé",
          suite[:5] == [(len(PLANTAINS), 0)] * 5, " ".join(f"{m}/{b}" for m, b in suite))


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
        test_rotation(graine, RANGS)
        test_rotation(graine, SERRES)
        test_couvert(graine)
        test_lecon(graine)
    if len(graines) > 1:
        test_rotation(GRAINE_GEL)
        test_rotation(GRAINE_SERREE, SERRES)
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_moutarde_ble] {n_ok}/{len(_results)} OK")
    return 0 if n_ok == len(_results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
