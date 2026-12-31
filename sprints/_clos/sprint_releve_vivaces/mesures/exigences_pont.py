"""
Les exigences que la relève des vivaces peut déplacer, jouées par le pont (tronçon 05).

Depuis `data/code/` :  python3 -B <ce fichier> <ex7|ex10|ex18|ex49|deux_ans|gel> <graine>
  ex7       levées sous le pommier et en terre libre, banc `pied_arbre`, 30 semaines
  ex10      première semaine où la moitié du groupe a soif, sec des semaines 12 à 24
  ex18      sucres du plantain, printemps de pluie puis été sec, banc `deux_terres`
  ex49      plantes qui étouffent après seize semaines de pluie, sur l'argile et le sable
  deux_ans  EX-40 à l'ouverture, EX-17 et EX-31 sur 104 semaines
  gel       EX-38 et EX-39 : gel imposé la semaine affichée 1, 2 ou 3 de l'an 2. Trois jardins
            partent de la même veille : gel, gel et fraisiers paillés, beau temps (témoin)
EX-36, EX-37 et EX-29 : `tests/bancs/test_touffes_allee`, `test_menu_ravageurs`, `test_moutarde_ble`.
"""
import ast
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.getcwd())
from sim.temps_impose import lire_option
from tools.simserver import SimServer

ARBRES = {"Aulne", "Bouleau", "Cerisier", "Charme", "Chêne", "Figuier", "Frêne", "Hêtre",
          "Noisetier", "Noyer", "Pommier", "Sapin", "Saule"}
COURTES = {"Achillée millefeuille", "Fraisier", "Pissenlit", "Violette odorante", "Menthe", "Thym"}
TROIS_PIEDS = ("Thym", "Lavande", "Armoise", "Menthe", "Consoude", "Violette odorante", "Fraisier")
SOUCHES = ("Fraisier", "Menthe", "Bambou traçant")


def ouvrir(config, graine, **options):
    srv = SimServer()
    rep = srv.cmd_init({"config": config, "seed": graine, "vigueur_infinie": True, **options})
    assert rep["ok"], rep
    return srv, rep["world"]["tiles"]


def image(srv):
    return srv.cmd_snapshot({})["snapshot"]


def semaine(srv):
    return srv.cmd_step_week({})["snapshot"]


def vivantes(snap):
    return [p for p in snap["plants"] if not p["dead"]]


def signe(p, nom):
    return any(s["cause"] == nom for s in p["leaf_symptoms"])


def pied(p):
    return p["name"], p["tile"], p["x_cm"], p["y_cm"]


def ex7(graine):
    srv, _ = ouvrir("pied_arbre", graine)
    leves = {}
    for _ in range(30):
        plantes = vivantes(semaine(srv))
        tronc = next(p for p in plantes if p["name"] == "Pommier")
        for p in plantes:
            if p["name"].startswith("Plantain"):
                loin = ((p["x_cm"] - tronc["x_cm"]) ** 2 + (p["y_cm"] - tronc["y_cm"]) ** 2) ** 0.5
                leves[pied(p)] = loin < 150.0
    sous, libre = sum(leves.values()), sum(not v for v in leves.values())
    print(f"EX-7 graine {graine} : {sous} levées sous l'arbre, {libre} en terre libre "
          f"({sous / libre:.0%}, seuil 60 %)")


def ex10(graine):
    srv, _ = ouvrir("full", graine, temps_impose={
        **{str(s): "sec" for s in range(12, 25)}, "25": "pluie", "26": "pluie"})
    groupes, debut = None, {}
    snap = image(srv)
    while snap["week"] < 24:
        snap = semaine(srv)
        if snap["week"] < 12:
            continue
        soif = {pied(p): signe(p, "secheresse") for p in vivantes(snap)}
        if groupes is None:
            groupes = {nom: [k for k in soif if k[0] in especes] for nom, especes in
                       (("courtes", COURTES), ("arbres", ARBRES), ("consoude", {"Consoude"}))}
        for nom, pieds in groupes.items():                # morte pendant le sec = flétrie
            if 2 * sum(soif.get(k, True) for k in pieds) >= len(pieds):
                debut.setdefault(nom, snap["week"])
    print(f"EX-10 graine {graine} : " + ", ".join(
        f"{nom} {debut.get(nom, 'jamais')} [{len(pieds)} pieds]" for nom, pieds in groupes.items()))


def ex18(graine):
    srv, _ = ouvrir("deux_terres", graine, temps_impose={
        str(s): "pluie" if s <= 14 else "sec" for s in range(2, 28)})
    gagne = Counter()
    for s in range(1, 27):
        for p in vivantes(semaine(srv)):
            gagne[p["tile"], s <= 13] += p["bilan"]
    print(f"EX-18 graine {graine} : printemps sable/argile "
          f"{gagne['SABLE', True] / gagne['ARGILE', True]:.2f}, été argile/sable "
          f"{gagne['ARGILE', False] / gagne['SABLE', False]:.2f} (seuil 1,10)")


def ex49(graine):
    srv, tuiles = ouvrir("full", graine, temps_impose={str(s): "pluie" for s in range(11, 27)})
    snap = image(srv)
    mares = {t for t, flaques in snap["eau_surface"].items() if flaques}
    while snap["week_in_year"] < 26:
        snap = semaine(srv)
    mots = []
    for terre in ("argile", "sable"):
        ici = {t["id"] for t in tuiles if t["soil"] == terre} - mares
        plantes = [p for p in vivantes(snap) if p["tile"] in ici]
        n = sum(signe(p, "asphyxie") for p in plantes)
        mots.append(f"{terre} {n} sur {len(plantes)} ({n / max(1, len(plantes)):.0%})")
    print(f"EX-49 graine {graine} : " + ", ".join(mots) + " (seuil : argile 10 %, sable 1 plante)")


def deux_ans(graine):
    srv, _ = ouvrir("full", graine)
    snap = image(srv)
    n = Counter(p["name"] for p in vivantes(snap))
    print(f"EX-40 graine {graine} : " + ", ".join(f"{e} {n[e]}" for e in TROIS_PIEDS), flush=True)
    mares = [t for t, flaques in snap["eau_surface"].items() if flaques]
    avant, tuiles, calendrier = set(), {}, defaultdict(set)
    for s in range(104):
        snap = semaine(srv)
        ici = {(t, c[0], c[1], c[7], c[6]): c[8] for t, cs in snap["carpophores"].items()
               for c in cs}
        neufs = {k: reseau for k, reseau in ici.items() if k not in avant}
        avant = set(ici)
        if snap["season"] == "automne" and neufs:
            tuiles[s] = len({k[0] for k in neufs})
            for reseau in neufs.values():
                calendrier[reseau].add(s)
    n = Counter(p["name"] for p in vivantes(snap))
    print(f"EX-17 graine {graine} : mare {sum(len(snap['eau_surface'][t]) for t in mares)} parcelles, "
          f"sphaigne {n['Sphaigne']}, rossolis {n['Rossolis']}")
    print(f"EX-31 graine {graine} : au plus {max(tuiles.values())} tuiles sur 8 la même semaine "
          f"(seuil 4), {len(tuiles)} semaines, {len(calendrier)} réseaux, "
          f"{len({frozenset(c) for c in calendrier.values()})} calendriers")


def gel(graine):
    srv, _ = ouvrir("full", graine)
    assert srv.cmd_commander_objet({"objet": "botte_paille"})["result"]["applied"]
    snap = semaine(srv)
    assert "botte_paille" in srv.cmd_prendre_colis({})["result"]["pris"]
    for affichee in (1, 2, 3):
        while snap["week"] < 52 + affichee - 1:           # la veille
            snap = semaine(srv)
        avant = {pied(p): p["feuillage_bilan"] for p in vivantes(snap) if p["name"] in SOUCHES}
        fraisiers = [k for k in avant if k[0] == "Fraisier"]
        lus = {jardin: _branche(srv, jardin, affichee, fraisiers) for jardin in ("gel", "paille", "beau")}
        perdu = {j: 1.0 - sum(lu["juste"].get(k, 0.0) for k in avant) / sum(avant.values())
                 for j, lu in lus.items()}
        vivent = {j: sum(k in lu["apres"] for k in avant) for j, lu in lus.items()}
        ecarts = [100 * (lus["paille"]["juste"].get(k, 0.0) - lus["gel"]["juste"].get(k, 0.0))
                  for k in lus["paille"]["pailles"]]
        print(f"EX-38 graine {graine} semaine {affichee} : perdu {perdu['gel']:.0%} (témoin "
              f"{perdu['beau']:.0%}), vivants {vivent['gel']}/{len(avant)} (témoin {vivent['beau']})"
              f" | EX-39 : " + " ".join(f"{e:+.0f}" for e in ecarts) + " points", flush=True)


def _branche(srv, jardin, affichee, fraisiers):
    """Le même jardin, suivi à part : un processus par branche, qui rend ce qu'il a lu."""
    lire, ecrire = os.pipe()
    if os.fork():
        os.close(ecrire)
        with os.fdopen(lire) as f:
            lu = ast.literal_eval(f.read())
        os.wait()
        return lu
    srv.engine.game_state["temps_impose"] = lire_option(
        {str(affichee): "beau" if jardin == "beau" else "gel"})
    pailles = []
    for k in fraisiers if jardin == "paille" else ():
        if srv.cmd_action({"verb": "pailler", "params": {"nature": "paille"}, "target": {
                "tile": k[1], "r": int(k[3] // 50), "c": int(k[2] // 50)}})["result"]["applied"]:
            pailles.append(k)
    snap = semaine(srv)
    assert snap["week_in_year"] == affichee
    assert (snap["weather"]["kind"] == "Gelée tardive") == (jardin != "beau"), snap["weather"]
    juste = {pied(p): p["feuillage_bilan"] for p in vivantes(snap)}
    for _ in range(8):
        snap = semaine(srv)
    with os.fdopen(ecrire, "w") as f:
        f.write(repr({"juste": juste, "apres": {pied(p) for p in vivantes(snap)},
                      "pailles": pailles}))
    os._exit(0)


if __name__ == "__main__":
    globals()[sys.argv[1]](int(sys.argv[2]))
