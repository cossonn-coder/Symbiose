"""
SYMBIOSE — tests/simserver/cycle.py
Section 37 : le CYCLE DE VIE au pont (relève des vivaces ⑤, protocole 0.6.60).

`plants[].cycle`, toujours. On vérifie que chaque plante du jardin complet porte celui de sa
fiche, arbres et plantes mortes compris, en format complet comme en delta.
"""
from plants.catalogue import PERENNIAL_CATALOGUE, PLANT_CATALOGUE

from .harness import check, ServerProc

_FICHES = {cls.__name__: cls for cls in (*PLANT_CATALOGUE.values(), *PERENNIAL_CATALOGUE.values())}
_MOTS = {"vivace": "perennial", "annuelle": "annual", "bisannuelle": "biennial"}


def _juste(snap) -> bool:
    return all(_MOTS.get(p.get("cycle")) == _FICHES[p["species"]].life_cycle
               for p in snap["plants"])


def test_cycle_pont():
    print("[cycle de vie au pont — relève des vivaces ⑤, 0.6.60]")
    s = ServerProc()
    s.send(cmd="init", seed=42, config="full")
    snap = s.send(cmd="snapshot")["snapshot"]
    cycles = {p["species"]: p["cycle"] for p in snap["plants"]}
    check("chaque plante porte le cycle de sa fiche", _juste(snap))
    check("les trois cycles sont au jardin", set(cycles.values()) == set(_MOTS))
    check("un arbre est une vivace", cycles["AppleTree"] == "vivace")
    vivaces = {e for e, cycle in cycles.items() if cycle == "vivace"}
    check("toutes les vivaces du catalogue sont posées à l'ouverture",
          vivaces == {e for e, cls in _FICHES.items() if cls.life_cycle == "perennial"},
          f"{len(vivaces)} espèces")
    pommier = next(p for p in snap["plants"] if p["species"] == "AppleTree")
    s.send(cmd="action", verb="deraciner", target={k: pommier[k] for k in ("tile", "x_cm", "y_cm")})
    delta = [s.send(cmd="step_week", delta=True)["snapshot"] for _ in range(2)]
    check("en delta aussi, chaque semaine", all(_juste(d) for d in delta))
    s.send(cmd="quit")
    s.close()
