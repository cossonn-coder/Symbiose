"""
SYMBIOSE — tests/bancs/tonne_eau.py
MESURE de la TONNE À EAU en jeu (sprint TONNE À EAU ①, D153 §7) : monde `full`, un an.

Même graine jouée deux fois : tonnes OUVERTES, puis COUVERTES. Une tonne au nord et une au
sud de la maison (grands pans), une à l'appentis (petit toit). On n'y puise rien. Imprime
semaine par semaine l'événement, l'air, les litres, les moustiques du plot de chaque tonne
(densité et sprites dessinés), puis le bilan. Lecture seule, hors suite de tests (long).

Lancement (depuis data/code) :  python3 -m tests.bancs.tonne_eau [graine] [semaines]
"""
import sys

from sim import tonne as TN
from sim import tonne_murs as TM
from sim import vigueur as V
from sim.weather import weather_state
from tools.simserver.server import SimServer

J = "joueur_1"


def _moustiques(gs, t):
    champ = gs["eco"][t["tile"]].populations["moustique"]
    return champ.at_plot(t["r"], t["c"])


def jouer(seed: int, semaines: int, couvercle: bool, murs=True) -> list[dict]:
    srv = SimServer()
    srv.cmd_init({"config": "full", "seed": seed})
    gs = srv.engine.game_state
    V.ensure_player(gs, J)["courante"] = 1000.0
    for b, f in [m for m in TM.murs(gs, J)] if murs else []:
        TN.recevoir(gs, J)
        assert TN.poser_tonne(gs, J, b, f)[0]
    for t in TN.posees(gs, J):
        t["couvercle"] = couvercle
    lignes = []
    for _ in range(semaines):
        w = gs["week"]
        ev, air, _ = weather_state(seed, w)
        srv.engine.tick_semaine()
        lignes.append({"w": w, "ev": ev.kind, "air": air,
                       "t": [(t["batiment"], t["facade"], t["eau_l"], t["cerclage_ok"],
                              _moustiques(gs, t)) for t in TN.posees(gs, J)],
                       "total": sum(sum(map(sum, e.populations["moustique"].data))
                                    for e in gs["eco"].values()),
                       "libellules": sum(sum(map(sum, e.populations["libellule"].data))
                                         for e in gs["eco"].values())})
    return lignes


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 42
    semaines = int(sys.argv[2]) if len(sys.argv) > 2 else 52
    ouvertes, couvertes = (jouer(seed, semaines, c) for c in (False, True))
    temoin = jouer(seed, semaines, False, murs=False)
    print(f"graine {seed} — litres ouverte/couverte (x = cerclage sauté), "
          "moustiques au plot ouverte/couverte")
    print("murs :", [x[:2] for x in ouvertes[0]["t"]])
    for o, c in zip(ouvertes, couvertes):
        cols = [f"{a[2]:5.0f}/{b[2]:<4.0f}{' ' if a[3] else 'x'}{a[4]:.2f}/{b[4]:.2f}"
                for a, b in zip(o["t"], c["t"])]
        print(f"S{(o['w'] - 1) % 52 + 1:02d} {o['ev'][:16]:16s} {o['air']:5.1f}  " + "  ".join(cols))
    for nom, run in (("ouvertes", ouvertes), ("couvertes", couvertes), ("sans tonne", temoin)):
        print(f"{nom:10s} moustiques cumulés {sum(x['total'] for x in run):8.2f}  "
              f"libellules {sum(x['libellules'] for x in run):8.2f}")


if __name__ == "__main__":
    main()
