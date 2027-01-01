"""
SYMBIOSE — tests/bancs/test_sans_herbivorie.py
`bancs.base.sans_herbivorie` tient sa promesse (D199 e) : dans un banc infesté, les neuf
mâches perdent leurs feuilles sans elle, et pas une avec elle. Les bêtes, elles, restent là :
leurs champs vivent et se dessinent.

Deux semaines de juin, toutes les bêtes qui mordent posées à 0,6 partout, et du beau temps
imposé : une grêle abîme aussi les feuilles [graine 7]. Ce test rougit si
l'herbivorie se met à lire les bêtes par un autre chemin que celui que le banc ferme.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_sans_herbivorie
"""
import sys

from bancs.base import build_banc_tile, sans_herbivorie
from fields.population import peindre_presence
from plants import CornSalad
from sim.effects.herbivorie import RAVAGEURS
from sim.engine import Engine
from sim.semiologie import leaf_symptoms

PLACES = [(r, c) for r in (1, 4, 6) for c in (1, 4, 6)]
DENSITE, SEMAINE, DUREE = 0.6, 12, 2
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail != "" else ""))


def _champs(eco) -> dict:
    """Les vrais champs des bêtes qui mordent, guildes et larves."""
    tous = {**eco.populations, **eco.larvae}
    return {rav.nom: tous[rav.nom] for rav in RAVAGEURS}


def jouer(graine: int, protege: bool) -> dict:
    tile, eco = build_banc_tile("INFESTE", "terre", 8, 8, humidite=1.3, fertilite=1.1,
                                microbiome=1.0)
    maches = [tile.add_plant(CornSalad, *place) for place in PLACES]
    if protege:
        sans_herbivorie(eco)
    for champ in _champs(eco).values():
        champ.fill(DENSITE)
    moteur = Engine({"tiles": [tile], "eco": {"INFESTE": eco}, "scores": {},
                     "current_player": "j", "week": SEMAINE, "log": [], "seed": graine,
                     "feral_off": True,
                     "temps_impose": dict.fromkeys(range(1, 53), "beau")})
    signes = {s["cause"] for p in maches for s in leaf_symptoms(p, eco, "printemps")}
    for _ in range(DUREE):
        moteur.tick_semaine()
    return {"feuilles": sum(p.feuillage for p in maches if p.is_alive) / len(maches),
            "signes": signes,
            "bêtes": {nom: champ.total() for nom, champ in _champs(eco).items()},
            "dessinées": {nom: len(list(peindre_presence(eco.populations[nom], graine)))
                          for nom in eco.populations if nom in _champs(eco)},
            "lu": eco.populations.get("limace").data is eco.populations["limace"].data}


def main() -> int:
    print("=== test_sans_herbivorie ===")
    for graine in (42, 7, 2026):
        nu, garde = jouer(graine, False), jouer(graine, True)
        print(f"\n[graine {graine}]")
        check("sans protection, les feuilles sont mangées", nu["feuilles"] < 0.8,
              f"reste {nu['feuilles']:.2f}")
        check("avec elle, pas une feuille perdue", garde["feuilles"] == 1.0,
              f"reste {garde['feuilles']:.2f}")
        check("le signe « ravageurs » suit les morsures",
              "ravageurs" in nu["signes"] and "ravageurs" not in garde["signes"])
        check("les bêtes vivent toujours", all(v > 0.0 for v in garde["bêtes"].values()),
              {nom: round(v, 1) for nom, v in garde["bêtes"].items()})
        check("… et se dessinent", garde["dessinées"]["limace"] > 0, garde["dessinées"])
        check("qui lit le champ par `.get` voit le vrai champ", garde["lu"])
    rates = [n for n, ok in _results if not ok]
    print(f"\n=== test_sans_herbivorie : {len(_results) - len(rates)}/{len(_results)} OK ===")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
