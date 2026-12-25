"""
Le menu des ravageurs et le gel de printemps (EX-37, EX-38, EX-39), mesurés dans le moteur.

Depuis un `data/code/` (celui du dépôt, ou une copie du moteur d'avant) :
  python3 -B <ce fichier> menu <graine> [reglage...]
  python3 -B <ce fichier> gel <graine> <semaine affichée> <force> [reglage...]

`menu` : ortie, thym, lavande et basilic adultes, chacun sur sa parcelle, terre riche et humide ;
une tuile où seules les chenilles mangent, une où seules les limaces mangent, la même quantité
partout, tenue 26 semaines à partir de la fin mai (le basilic gèle avant). Rend la part de feuillage mangée, semaines
additionnées, et le feuillage qui manque en moyenne.

`gel` : monde `full` sans jardiner, jusqu'à la veille de la semaine dite, l'an 2. Puis deux jardins
partent du même point : le gel imposé, et un TÉMOIN où il fait beau cette semaine-là. Huit paires
de fraisiers voisins, posées à l'ouverture, une moitié paillée la veille (une dose), jugent la
paille : points de feuillage perdus par le pied nu, moins ceux du pied paillé.
`<force>` : 1 = −9 °C, 2 = −18 °C.
Un `reglage` s'écrit comme pour `releve_vivaces.py` (`module:nom=valeur`).
"""
import importlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from dataclasses import replace

sys.path.insert(0, os.getcwd())
from plants import PLANT_CATALOGUE as CAT
from sim.monde_complet import _mettre_adulte

DENSITE = 0.15
DEPART = 10
BASSES = ("fraisier", "menthe", "bambou")
CLE = {cls: cle for cle, cls in CAT.items()}


def regler(textes):
    for texte in textes:
        ou, valeur = texte.split("=")
        module, nom = ou.split(":")
        setattr(importlib.import_module(module), nom, json.loads(valeur))


def menu(graine):
    from bancs.base import build_banc_tile
    from sim.engine import Engine
    quatre = {"ortie": (2, 2), "thym": (2, 7), "lavande": (7, 2), "basilic": (7, 7)}
    tuiles, ecos = [], {}
    for i, nom in enumerate(("chenille", "limace")):
        tuile, eco = build_banc_tile(nom, "terre", 10, 10, ox=2000.0 * i, humidite=1.6,
                                     fertilite=1.4, microbiome=1.0)
        for cle, (r, c) in quatre.items():
            _mettre_adulte(tuile.add_plant(CAT[cle], r, c), graine, DEPART)
        eco.germination_candidates = lambda *a, **k: []
        tuiles.append(tuile)
        ecos[nom] = eco
    gs = {"tiles": tuiles, "eco": ecos, "scores": {}, "seed": graine, "current_player": "j1",
          "week": DEPART, "log": []}
    moteur = Engine(gs)
    pied = {(t.tile_id, cle): next(p for p in t.plants if CLE[p.plant_class] == cle)
            for t in tuiles for cle in quatre}
    mange, manque, semaines = Counter(), defaultdict(list), Counter()
    for _ in range(26):
        for nom, eco in ecos.items():
            for bete in ("puceron", "limace", "doryphore"):
                eco.populations[bete].fill(DENSITE if bete == nom else 0.0)
            eco.larvae["chenille"].fill(DENSITE if nom == "chenille" else 0.0)
        vivants = [k for k, p in pied.items() if p.is_alive]
        tuile = None
        for ligne in moteur.tick_semaine():
            tete = re.match(r"\s*\[(\w+)\]", ligne)
            tuile = tete[1] if tete else tuile
            m = re.search(r"Santé (.+?)@\((\d+), (\d+)\).*herbivorie feuillage -([\d.]+)", ligne)
            if m:
                cle = next((k for k, v in quatre.items() if v == (int(m[2]), int(m[3]))), None)
                mange[tuile, cle] += float(m[4])
        for k in vivants:
            semaines[k] += 1
            manque[k].append(1.0 - pied[k].feuillage)
        gs["log"].clear()
    for t in ecos:
        print(f"menu graine {graine} {t:8s} " + " | ".join(
            f"{cle} mangé {mange[t, cle]:.2f} manque {sum(manque[t, cle]) / len(manque[t, cle]):.3f}"
            f" [{semaines[t, cle]} sem]" for cle in quatre), flush=True)


def gel(graine, affichee, force):
    from sim import temps_impose as TI
    from tools.simserver.server import SimServer
    serveur = SimServer()
    assert serveur.cmd_init({"config": "full", "seed": graine})["ok"]
    moteur, gs = serveur.engine, serveur.engine.game_state
    paires = []
    for t in gs["tiles"]:
        eco, prises = gs["eco"][t.tile_id], {p.position for p in t.plants}
        libre = lambda r, c: ((r, c) not in prises and t.is_valid_plot(r, c)
                              and eco.eau_surface.at_plot(r, c) <= 0.0)
        cases = [(r, c) for r in range(1, eco.rows - 1) for c in range(1, eco.cols - 2)
                 if libre(r, c) and libre(r, c + 1)]
        if not cases:
            continue
        r, c = max(cases, key=lambda rc: eco.lumiere.at_plot(*rc) + eco.lumiere.at_plot(rc[0], rc[1] + 1))
        a, b = t.add_plant(CAT["fraisier"], r, c), t.add_plant(CAT["fraisier"], r, c + 1)
        for p in (a, b):
            _mettre_adulte(p, graine, 10)
        paires.append((t, a, b))
    vise = 52 + affichee - 1                    # la semaine que le moteur simule, l'an 2
    while gs["week"] < vise:
        moteur.tick_semaine()
        gs["log"].clear()
    for t, a, b in paires:
        gs["eco"][t.tile_id].poser_mulch(*b.position, "paille", 0.6)
    poses = {id(p) for _, a, b in paires for p in (a, b)}
    pieds = [(CLE[p.plant_class], p) for t in gs["tiles"] for p in t.plants
             if p.is_alive and CLE.get(p.plant_class) in BASSES]
    sys.stdout.flush()
    for jardin, genre in (("gel", "gel"), ("témoin", "beau")):
        if os.fork():
            os.wait()
            continue
        TI.GENRES["gel"] = replace(TI.GENRES["gel"], intensity=force)
        gs["temps_impose"] = {TI.wiy_de(vise): genre}
        avant = {id(p): p.feuillage for _, p in pieds}
        moteur.tick_semaine()
        gs["temps_impose"] = {}
        # Les pieds du jeu et ceux posés pour la paille, comptés à part.
        groupes = {"du jeu": [kp for kp in pieds if id(kp[1]) not in poses],
                   "posés": [kp for kp in pieds if id(kp[1]) in poses]}
        perdu = {g: 1.0 - sum(p.feuillage for _, p in l) / max(1e-9, sum(avant[id(p)] for _, p in l))
                 for g, l in groupes.items()}
        # Points de feuillage sauvés : perte du pied nu moins perte du pied paillé.
        sauves = [100 * ((avant[id(a)] - a.feuillage) - (avant[id(b)] - b.feuillage))
                  for _, a, b in paires if id(a) in avant and id(b) in avant]
        for _ in range(8):
            moteur.tick_semaine()
        print(f"graine {graine:4d} sem {affichee} force {force} {jardin:6s} "
              + " | ".join(f"{g} perdu {perdu[g]:4.0%} vivants à 8 sem {sum(p.is_alive for _, p in l)}/{len(l)}"
                           for g, l in groupes.items())
              + f" | paille {sum(sauves) / max(1, len(sauves)):+.0f} points [{len(sauves)} paires : "
              + " ".join(f"{x:.0f}" for x in sauves) + "]", flush=True)
        os._exit(0)


mode, graine = sys.argv[1], int(sys.argv[2])
if mode == "menu":
    regler(sys.argv[3:])
    menu(graine)
else:
    regler(sys.argv[5:])
    gel(graine, int(sys.argv[3]), float(sys.argv[4]))
