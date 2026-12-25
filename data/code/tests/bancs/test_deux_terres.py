"""
SYMBIOSE — tests/bancs/test_deux_terres.py
Le banc `deux_terres` (trois profondeurs ⑤, exigences EX-14 et EX-18), joué par le pont.

  A. ce qui doit être PAREIL l'est : relief, richesse, vie du sol, soleil, plantes ;
  B. ce qu'il montre : quatre semaines de pluie puis du sec (quelle terre s'éclaircit la
     première) ; un printemps de pluie puis un été sec (qui gagne où).

📖 Pédagogie — la partie A est la plus importante : un banc qui laisserait la nourriture ou
la lumière différer mesurerait autre chose que l'eau, sans que rien ne le dise.

Exécutable : python3 -m tests.bancs.test_deux_terres
"""
import sys

from bancs import BANCS
from sim.nutrition_plante import NUTRITION_SEUIL_PLEIN, nutrition_plante
from tools.simserver import SimServer

TERRES = ("SABLE", "TERRE", "ARGILE")
_results: list[bool] = []


def check(nom: str, ok: bool, detail="") -> None:
    _results.append(bool(ok))
    print(f"  {'✅' if ok else '❌'} {nom}" + (f"  [{detail}]" if detail != "" else ""))


def _monte(pluie, sec, graine=42):
    srv = SimServer()
    init = srv.cmd_init({"config": "deux_terres", "seed": graine, "temps_impose": {
        **{str(s): "pluie" for s in pluie}, **{str(s): "sec" for s in sec}}})
    return srv, init["world"]


def _moyenne(srv, champ: str) -> dict:
    lu = srv.cmd_fields({"field": champ})["tiles"]
    return {t: sum(lu[t]["values"]) / len(lu[t]["values"]) for t in TERRES}


def _richesses(gs) -> set:
    """Tous les (N, P, K) qu'on lit sur les trois tuiles, à leurs trois étages."""
    lus = set()
    for eco in (gs["eco"][t] for t in TERRES):
        for n, p, k in ((eco.n.data, eco.p.data, eco.k.data), *eco.mineraux):
            lus |= {npk for rangs in zip(n, p, k) for npk in zip(*rangs)}
    return lus


def test_pareil():
    print("\n[A] trois tuiles qui ne diffèrent que par la terre")
    srv, monde = _monte((), ())
    gs = srv.engine.game_state
    check("au registre des bancs", "deux_terres" in BANCS)
    check("sable, terre, argile, chacune jusqu'au fond",
          {t["id"]: t["profil"] for t in monde["tiles"]}
          == {t: [t.lower()] * 3 for t in TERRES})
    check("départ en semaine 1, ni herbes sauvages ni ceinture",
          gs["week"] == 1 and gs["feral_off"] and gs.get("ceinture") is None)
    champs = {f: [{v for rang in gs["eco"][t].get_field(f).data for v in rang} for t in TERRES]
              for f in ("altitude", "n", "p", "k", "ph", "om_stable", "microbiome")}
    check("même relief plat, même richesse, même vie du sol",
          all(len(set.union(*vals)) == 1 for vals in champs.values()),
          {f: v for f, v in champs.items() if len(set.union(*v)) != 1} or "")
    check("même richesse aux trois étages, et pas seulement en haut", len(_richesses(gs)) == 1,
          _richesses(gs))
    haut = _moyenne(srv, "eau_haut")
    check("le haut est plein à l'ouverture", all(abs(v - 1.0) < 1e-3 for v in haut.values()))
    plantes = [sorted((p.plant_class.__name__, p.x_cm, p.y_cm, p.age_weeks, p.current_stage)
                      for p in t.plants) for t in gs["tiles"]]
    check("les neuf mêmes plantains, aux mêmes places, du même âge",
          plantes[0] == plantes[1] == plantes[2] and len(plantes[0]) == 9)
    srv.cmd_step_week({})
    soleil = _moyenne(srv, "lumiere")
    check("même soleil, à 1 % près", max(soleil.values()) < 1.01 * min(soleil.values()),
          {t: round(v, 3) for t, v in soleil.items()})


def test_pluie_puis_sec():
    print("\n[B] quatre semaines de pluie, puis huit de sec (EX-14)")
    srv, _ = _monte(range(2, 6), range(6, 14))
    # Semaines de sec avant que la terre soit moins que pleine. 0 : elle l'est déjà quand la
    # pluie s'arrête. C'est le cas du sable, qui rend tout son excès dans la semaine même.
    repasse = dict.fromkeys(TERRES)
    for semaine in range(1, 13):
        srv.cmd_step_week({})
        haut = _moyenne(srv, "eau_haut")
        if semaine == 4:
            detrempe = haut
        for terre, part in haut.items():
            if semaine >= 4 and part < 1.0 and repasse[terre] is None:
                repasse[terre] = semaine - 4
    check("l'argile garde plus d'eau que la terre, la terre plus que le sable",
          detrempe["ARGILE"] > detrempe["TERRE"] > detrempe["SABLE"],
          {t: round(v, 2) for t, v in detrempe.items()})
    check("le sable s'éclaircit le premier, l'argile au moins une semaine après",
          None not in repasse.values()
          and repasse["SABLE"] <= repasse["TERRE"] <= repasse["ARGILE"]
          and repasse["ARGILE"] >= repasse["SABLE"] + 1, repasse)


def test_printemps_ete():
    print("\n[B] printemps de pluie, été sec (EX-18)")
    srv, _ = _monte(range(2, 15), range(15, 28))
    gs = srv.engine.game_state
    gain = {t: [0.0, 0.0] for t in TERRES}
    nourries = vivantes = True
    # La nourriture est remise à niveau au début du tick, puis la pluie et les racines
    # l'entament : on la lit donc au moment où la première tuile commence sa semaine.
    ouvertures, vrai = [], srv.engine._passe_milieu

    def espion(tile, *a, **k):
        if tile.tile_id == TERRES[0]:
            ouvertures.append(_richesses(gs))
        return vrai(tile, *a, **k)

    srv.engine._passe_milieu = espion
    for semaine in range(26):
        snap = srv.cmd_step_week({})["snapshot"]
        plantes = [p for p in snap["plants"] if not p["dead"]]
        vivantes &= all(sum(p["tile"] == t for p in plantes) == 9 for t in TERRES)
        for p in plantes:
            gain[p["tile"]][semaine >= 13] += p["bilan"]
        nourries &= all(nutrition_plante(p, gs["eco"][t.tile_id])[0] == 1.0
                        for t in gs["tiles"] for p in t.plants)
    check("les neuf plantains de chaque terre tiennent 26 semaines, sans en faire d'autres",
          vivantes)
    check("de la première à la dernière semaine, les trois étages égaux sur les trois terres",
          len(ouvertures) == 26 and len(set.union(*ouvertures)) == 1, set.union(*ouvertures))
    check(f"jamais la nourriture ne freine (part ≥ {NUTRITION_SEUIL_PLEIN})", nourries)
    printemps, ete = ({t: round(g[i], 1) for t, g in gain.items()} for i in (0, 1))
    check("au printemps de pluie, le sable gagne sur l'argile",
          printemps["SABLE"] > printemps["ARGILE"], printemps)
    check("l'été sans pluie, l'argile gagne sur le sable", ete["ARGILE"] > ete["SABLE"], ete)


def main() -> int:
    test_pareil()
    test_pluie_puis_sec()
    test_printemps_ete()
    print(f"\n[test_deux_terres] {'PASS' if all(_results) else 'FAIL'} — "
          f"{sum(_results)}/{len(_results)} checks verts")
    return 0 if all(_results) else 1


if __name__ == "__main__":
    sys.exit(main())
