"""
SYMBIOSE — tests/test_profils_terrain.py
UN TERRAIN PAR JARDIN (sprint trois profondeurs ①) : la graine du monde donne le
relief, la richesse de départ et ce qu'il y a sous chaque tuile.
Conception : `docs/champs/sol/conception_trois_profondeurs.md`, point 1.

  A. Fiches     : les parts font 1, toute surface du jardin a ses fiches.
  B. EX-3, EX-4 : trois graines, trois terrains ; la nature du dessus ne bouge pas.
  C. Même graine: deux ouvertures du monde `full` donnent le même terrain.
  D. Sans graine: terrain d'avant ce sprint, au bit près, et profil uniforme.
  E. La mare    : même cuvette quelle que soit la graine.

Lancement (depuis data/code/) :  python3 -m tests.test_profils_terrain
"""
import hashlib
import sys
from itertools import combinations

from bancs import BANCS
from fields import init_eco
from fields.sous_sol import PROFILS, tirer_profil
from main import SECTORS, build_world_full
from sim.mare_initiale import ALT_BERGE, ALT_FOND, MARE_BERGE, MARE_FOND
from tools.sim_server import SimServer

GRAINES = (42, 7, 2026)
CHAMPS = ("altitude", "om_stable", "epaisseur_sol", "ph", "n", "p", "k",
          "structure_sol", "microbiome", "humidite")
# Empreinte de `terrain_sans_graine()` prise sur le commit d'avant le sprint (cfaaf208).
TERRAIN_D_AVANT = "55bb71423efa93be8293e0a8c463d3c6c89f32bb184b9b6e61252006539b4d36"

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def terrain(ecos) -> dict:
    """Tout ce que la graine décide, tuile par tuile (copie, comparable avec ==)."""
    return {tid: (e.profil, {c: [list(l) for l in getattr(e, c).data] for c in CHAMPS})
            for tid, e in ecos.items()}


def terrain_sans_graine() -> str:
    h = hashlib.sha256()
    for sol in ("terre", "argile", "sable"):
        for het in (False, True):
            e = init_eco("REF", 11, 16, humidite=1.5, fertilite=1.0, microbiome=0.3,
                         soil_type=sol, heterogene=het)
            for c in CHAMPS:
                h.update(repr(getattr(e, c).data).encode())
    return h.hexdigest()


def test_fiches() -> None:
    print("A. Fiches")
    for surface, fiches in PROFILS.items():
        check(f"{surface} : les parts font 1", abs(sum(p for *_, p in fiches) - 1) < 1e-9)
    check("toute surface du jardin a ses fiches",
          {sol for _, sol, *_ in SECTORS} <= set(PROFILS))
    vus = {tirer_profil(sol, i, g) for g in range(2000)
           for i, (_, sol, *_) in enumerate(SECTORS)}
    attendus = {(s, m, f) for s, fiches in PROFILS.items() for m, f, _ in fiches}
    check("chaque fiche finit par sortir, et aucune autre", vus == attendus,
          f"{len(vus)} profils sur 2000 graines")


def test_deux_graines(mondes) -> None:
    print("B. EX-3 et EX-4")
    for a, b in combinations(GRAINES, 2):
        for champ in ("altitude", "om_stable", "n"):
            n = sum(getattr(mondes[a][1][t], champ).data != getattr(mondes[b][1][t], champ).data
                    for t in mondes[a][1])
            check(f"{champ} : graines {a} et {b}, au moins 6 tuiles sur 8 diffèrent",
                  n >= 6, f"{n}")
    profils = {e.profil for g in GRAINES for e in mondes[g][1].values()}
    check("au moins 5 profils différents en tout", len(profils) >= 5, f"{len(profils)}")
    dessus = [(nom, sol) for nom, sol, *_ in SECTORS]
    check("EX-4 : les huit natures du dessus", dessus == [
        ("NO", "argile"), ("N", "terre"), ("NE", "sable"), ("O", "terre"),
        ("E", "argile"), ("SO", "sable"), ("S", "terre"), ("SE", "argile")])
    for g in GRAINES:
        tiles, ecos = mondes[g][:2]
        check(f"graine {g} : tuile, champs et profil disent la même surface",
              [(t.tile_id, t.soil_type) for t in tiles] == dessus
              and all(e.soil_type == e.profil[0] == t.soil_type
                      for t, e in ((t, ecos[t.tile_id]) for t in tiles)))


def test_meme_graine(mondes) -> None:
    print("C. Même graine, même jardin")
    ouvertures = []
    for _ in range(2):
        srv = SimServer()
        srv.cmd_init({"config": "full", "seed": 7})
        ouvertures.append(terrain(srv.engine.game_state["eco"]))
    check("deux ouvertures de la graine 7 identiques", ouvertures[0] == ouvertures[1])
    check("le serveur donne bien SA graine au terrain",
          all(ouvertures[0][t][1]["altitude"] == e.altitude.data and ouvertures[0][t][0] == e.profil
              for t, e in mondes[7][1].items()))


def test_sans_graine() -> None:
    print("D. Sans graine")
    check("terrain d'avant le sprint, au bit près", terrain_sans_graine() == TERRAIN_D_AVANT)
    ecos = build_world_full(graine=None)[1]
    check("monde sans graine : profils uniformes",
          all(e.profil == (e.soil_type,) * 3 for e in ecos.values()))
    for nom in ("pluie_continue", "allee"):
        ecos = BANCS[nom]()[1]
        check(f"banc {nom} : profils uniformes",
              all(e.profil == (e.soil_type,) * 3 for e in ecos.values()))


def test_mare(mondes) -> None:
    print("E. La mare")
    for g in GRAINES:
        alt = mondes[g][1]["NE"].altitude
        check(f"graine {g} : fond et berge à leur place",
              all(alt.at_plot(r, c) == ALT_FOND for r, c in MARE_FOND)
              and all(alt.at_plot(r, c) == ALT_BERGE for r, c in MARE_BERGE))


if __name__ == "__main__":
    test_fiches()
    MONDES = {g: build_world_full(graine=g) for g in GRAINES}
    test_deux_graines(MONDES)
    test_meme_graine(MONDES)
    test_sans_graine()
    test_mare(MONDES)
    rates = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(rates)}/{len(_results)} vérifications OK")
    sys.exit(1 if rates else 0)
