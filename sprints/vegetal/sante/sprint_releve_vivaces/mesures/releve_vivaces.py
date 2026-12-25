"""
La relève des vivaces, mesurée : monde `full`, sans jardiner, une graine par processus.

Depuis un `data/code/` (celui du dépôt, ou une copie du moteur d'avant) :
  python3 -B <ce fichier> <graine> <semaines> <sortie.jsonl> [reglage...]
Un `reglage` change une valeur en mémoire, pour essayer : `trefle.stolons_par_an=3` (trait d'une
fiche) ou `sim.releve:PAS_CM=50` (constante d'un module).

Une ligne est écrite et vidée à chaque relevé, donc un essai coupé laisse ce qu'il a vu :
  mi-avril, mi-juillet, mi-octobre, fin d'année (semaine 52), et chaque anniversaire de
  l'ouverture (elle est en semaine 10, donc après la semaine 9).
`faune` : ce que le jardin entier porte de chaque bête, somme des densités de toutes les parcelles,
moyenne des semaines écoulées depuis le relevé d'avant.
`tapis` : couverture moyenne du sol par les plantes basses ; `sous_feuilles` : part des parcelles sous
au moins une plante. `attente` : graines sauvages en terre, par origine. `levees` : jeunes nés d'une
graine depuis le relevé d'avant, `<qui a semé> <espèce>` (« directe » = la ligne 🌰 du journal).
`sans_jeune` : vivaces basses de l'ouverture (EX-34) qui n'ont aucun pied de moins de trois ans.
`lasse` : somme de la terre lasse du jardin. `ms_max` et `ms_39` : la pire semaine, et celle des graines. Les causes de mort sont dans la dernière
ligne, année par année.
Lecture seule : le moteur tourne en direct, sans l'image envoyée à Godot. Les temps ne se comparent
qu'avec une référence lancée EN MÊME TEMPS.
"""
import importlib
import json
import os
import re
import sys
import time
from collections import Counter

sys.path.insert(0, os.getcwd())
from calendrier import wiy_de
from plants import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from sim import semiologie as S
from sim.monde_complet import SEMAINE_OUVERTURE
from tools.simserver.chronique import Chronique, _cle
from tools.simserver.server import SimServer

QUAND = {5: "mi-avril", 18: "mi-juillet", 31: "mi-octobre", 52: "fin d'année",
         SEMAINE_OUVERTURE - 1: "anniversaire"}
CAT = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}


def regler(texte):
    ou, valeur = texte.split("=")
    valeur = json.loads(valeur)
    if ":" in ou:
        module, nom = ou.split(":")
        cible = importlib.import_module(module)
    else:
        cle, nom = ou.split(".")
        cible = CAT[cle]
    assert hasattr(cible, nom), f"{ou} n'existe pas"
    setattr(cible, nom, tuple(valeur) if isinstance(valeur, list) else valeur)


def moyenne(valeurs):
    valeurs = list(valeurs)
    return round(sum(valeurs) / len(valeurs), 3) if valeurs else 0.0


def terre(gs):
    """N, P, K du haut, du milieu et du fond, en moyenne par nature de terre."""
    sols = {}
    for t in gs["tiles"]:
        e = gs["eco"][t.tile_id]
        etages = [[g.data for g in (e.n, e.p, e.k)], *e.mineraux]
        sols.setdefault(t.soil_type, []).append(
            [[moyenne(x for ligne in g for x in ligne) for g in etage] for etage in etages])
    return {sol: [[moyenne(z[i][j] for z in liste) for j in range(3)] for i in range(3)]
            for sol, liste in sols.items()}


def faune(gs):
    """Total du jardin pour chaque bête : somme des densités de toutes les parcelles."""
    total = Counter()
    for e in gs["eco"].values():
        for nom, champ in (*e.populations.items(), ("chenille", e.larvae["chenille"])):
            total[nom] += sum(map(sum, champ.data))
    return total


def sol_vu(gs):
    """Ce que couvrent les plantes, les graines sauvages en terre, et la terre lasse."""
    tapis, couvertes, n, attente, lasse = 0.0, 0, 0, Counter(), 0.0
    for t in gs["tiles"]:
        e = gs["eco"][t.tile_id]
        tapis += sum(map(sum, e.couverture_sol.data))
        lasse += sum(map(sum, e.autotox.data))
        n += t.grid_rows * t.grid_cols
        couvertes += len({rc for p in t.plants if p.is_alive for rc in p.foliar_plots
                          if t.is_valid_plot(*rc)})
        attente.update(g.origine for lot in t.grains_en_attente.values() for g in lot
                       if g.origine != "joueur")
    return dict(tapis=round(tapis / n, 3), sous_feuilles=round(couvertes / n, 3),
                attente=dict(attente), lasse=round(lasse, 2))


def photo(gs, ms):
    vus = [(p, gs["eco"][t.tile_id]) for t in gs["tiles"] for p in t.plants if p.is_alive]
    saison = None
    signes = Counter()
    for p, eco in vus:
        for nom, signe in (("soif", S.secheresse), ("pourpre", S.pourpre), ("asphyxie", S.asphyxie)):
            signes[nom] += signe(p, eco, saison) > 0.0
        signes["pourpre_pauvre"] += S.cause_pourpre(p) == "pauvre"
    jeunes = Counter(_cle(p) for p, _ in vus if p.age_years < 3.0)
    parasite = moyenne(x for e in gs["eco"].values() for ligne in e.reseaux["parasite"] for x in ligne)
    return dict(plantes=len(vus), especes=dict(Counter(_cle(p) for p, _ in vus).most_common()),
                jeunes=dict(jeunes), **{f"part_{k}": round(v / max(1, len(vus)), 3) for k, v in signes.items()},
                parasite=parasite, terre=terre(gs), ms=round(moyenne(ms)),
                ms_max=round(max(ms, default=0)), **sol_vu(gs))


def main():
    graine, n, sortie = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    for texte in sys.argv[4:]:
        regler(texte)
    serveur = SimServer()
    assert serveur.cmd_init({"config": "full", "seed": graine})["ok"]
    moteur, gs, suivi = serveur.engine, serveur.engine.game_state, Chronique()
    posees = {_cle(p) for t in gs["tiles"] for p in t.plants if p.plant_class.life_cycle == "perennial"}
    basses = {_cle(p) for t in gs["tiles"] for p in t.plants
              if p.plant_class.life_cycle == "perennial"
              and p.stage.strate in ("sol", "basse", "moyenne")}
    ms, passages, pousses, betes = [], Counter(), Counter(), Counter()
    levees, ms_39 = Counter(), 0
    with open(sortie, "w") as f:
        def ecrire(**d):
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
            f.flush()
        ecrire(graine=graine, reglages=sys.argv[4:], quand="ouverture", sem=0, posees=sorted(posees),
               basses=sorted(basses), **photo(gs, []))
        for i in range(1, n + 1):
            semaine = gs["week"]
            suivi.avant_tick(moteur)
            t0 = time.process_time()
            log = moteur.tick_semaine()
            ms.append(1000 * (time.process_time() - t0))
            if wiy_de(semaine) == 39:
                ms_39 = round(ms[-1])
            suivi.apres_tick(moteur, log)
            for ligne in log:
                m = re.search(r"Ramet \((.*?)\) : (.*?) @", ligne)
                if m:
                    pousses[m[2]] += 1
                    passages[m[2]] += "sous l'allée" in ligne
                m = re.search(r"(?:semé par (\w+)\)|Reproduction) : (.*?) @", ligne)
                if m:
                    levees[f"{m[1] or 'directe'} {m[2]}"] += 1
            gs["log"].clear()
            betes.update(faune(gs))
            quand = QUAND.get(wiy_de(semaine))
            if quand or i == n:
                p = photo(gs, ms)
                ecrire(quand=quand or "fin", sem=i, pousses=dict(pousses), passages=dict(+passages),
                       perdues=sorted(posees - set(p["especes"])), levees=dict(levees), ms_39=ms_39,
                       sans_jeune=sorted(basses - set(p["jeunes"])),
                       faune={k: round(v / len(ms), 2) for k, v in betes.items()}, **p)
                ms, pousses, betes, levees = [], Counter(), Counter(), Counter()
        ecrire(quand="chronique", **suivi.brut())


main()
