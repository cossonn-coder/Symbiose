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

AJOUTS DU 04 (dix ans). Le réglage spécial `pont` joue chaque semaine par `cmd_step_week` et met
l'image en JSON, comme le jeu : c'est le temps que juge EX-2 (`ms_pont`, le tick restant dans `ms`).
Il donne aussi `rouge` : le pourpre PORTÉ et MONTRÉ (règle de `PlantRenderer.Pourpre.cs`), en début de
printemps (semaines 1 à 8) et l'été (14 à 26), en part des plantes-semaines.
`parasite_plots` : parcelles à plus de 0,05 et de 0,2, et la plus dense. `bois_pris` : densité des
champignons du bois, puis du parasite, sur les parcelles à 1 de bois mort ou plus [moyenne de l'an, plus
haute semaine]. `profondeur` : gène `profondeur_racines` moyen par terre. `pommiers` : leur nourriture
[moyenne de l'an, le plus mal nourri]. `arbres` : ceux qui vivent. Une ligne `arbre mort` par arbre
perdu : vitalité 4 et 8 semaines avant (sain au-dessus de 0,833), racines pourries, air manqué, pression
du parasite. Un moteur trop vieux pour une lecture la laisse vide.
"""
import importlib
import json
import os
import re
import sys
import time
from collections import Counter, deque

sys.path.insert(0, os.getcwd())
from calendrier import wiy_de
from plants import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from sim import semiologie as S
from sim.causes_bilan import cause_amont
from sim.engine.racines import pression_parasite
from sim.monde_complet import SEMAINE_OUVERTURE
from tools.simserver.chronique import Chronique, _cle
from tools.simserver.server import SimServer

QUAND = {5: "mi-avril", 18: "mi-juillet", 31: "mi-octobre", 52: "fin d'année",
         SEMAINE_OUVERTURE - 1: "anniversaire"}
CAT = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
SIGNES = {"soif": S.secheresse, "asphyxie": S.asphyxie,
          **({"pourpre": S.pourpre} if hasattr(S, "pourpre") else {})}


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
        etages = [[g.data for g in (e.n, e.p, e.k)],
                  *getattr(e, "mineraux", ())]
        sols.setdefault(t.soil_type, []).append(
            [[moyenne(x for ligne in g for x in ligne) for g in etage] for etage in etages])
    return {sol: [[moyenne(z[i][j] for z in liste) for j in range(3)] for i in range(len(liste[0]))]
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


def est_arbre(p):
    return hasattr(p.plant_class, "age_curve")


class Arbres:
    """Suit chaque arbre semaine après semaine, pour dire dans quel état il était AVANT de mourir."""

    def __init__(self):
        self.suivis = {}

    def semaine(self, gs):
        """À appeler après le tick : note les vivants, rend les morts de la semaine."""
        vus, morts = {}, []
        for t in gs["tiles"]:
            eco = gs["eco"][t.tile_id]
            for p in t.plants:
                if est_arbre(p) and p.is_alive:
                    passe = self.suivis.get(id(p), (p, t, deque(maxlen=9), 0.0))[2]
                    passe.append(round(p.vitalite, 3))
                    vus[id(p)] = (p, t, passe, round(pression_parasite(p, eco), 3))
        for cle, (p, t, passe, pression) in self.suivis.items():
            if cle not in vus:
                avant = list(passe)
                morts.append(dict(
                    espece=_cle(p), tuile=t.tile_id, terre=t.soil_type, ans=round(p.age_years, 1),
                    vitalite_4=avant[-4] if len(avant) >= 4 else avant[0],
                    vitalite_8=avant[-8] if len(avant) >= 8 else avant[0], derniere=avant[-1],
                    cause=cause_amont(p, gs["eco"][t.tile_id]), pourri=round(p.pourriture_memory, 3),
                    air=round(p.asphyxie_memory, 3), parasite=pression))
        self.suivis = vus
        return morts


def bois_pris(gs):
    """Sur les parcelles à 1 de bois mort ou plus : densité moyenne (champignons du bois, parasite)."""
    bois, para, n = 0.0, 0.0, 0
    for e in gs["eco"].values():
        reseau = getattr(e, "reseaux", None)
        semaine = getattr(e, "bois_semaine", None)
        for r in range(e.rows):
            for c in range(e.cols):
                if (semaine[r][c] if semaine else e.bois_fresh_at(r, c)) >= 1.0:
                    n += 1
                    bois += e.mycelium.data[r][c]
                    para += reseau["parasite"][r][c] if reseau else 0.0
    return (bois / n, para / n) if n else (0.0, 0.0)


# Le pourpre à l'écran : seuils et règle de `visuals/PlantRenderer.Pourpre.cs`.
SEUIL = {"chlorose": .03, "asphyxie": .075, "secheresse": .01, "senescence": .1, "maladie": .075,
         "ombre": .02, "rongeur_racinaire": .2, "acclimatation": .05, "oidium": .05, "pourpre": .005}
DEVANT = ("secheresse", "asphyxie", "chlorose", "rongeur_racinaire", "maladie", "brulure")


def rougir(image, wiy, rouge):
    """Compte, dans l'image du pont, les plantes qui portent le pourpre et celles qui le montrent."""
    quand = "printemps" if wiy <= 8 else "été" if 14 <= wiy <= 26 else None
    if quand is None:
        return
    for p in image["plants"]:
        if p["dead"]:
            continue
        signes = {x["cause"]: x["intensity"] for x in p["leaf_symptoms"]}
        rouge[quand, "n"] += 1
        if signes.get("pourpre", 0.0) > 0.0:
            rouge[quand, "porte"] += 1
            rouge[quand, "pauvre"] += p.get("cause_pourpre") == "pauvre"
            cede = any(signes.get(c, -1.0) >= SEUIL.get(c, 0.0) for c in DEVANT)
            fort = max((v, k) for k, v in signes.items() if k in SEUIL)[1]
            rouge[quand, "montre"] += (not cede and fort == "pourpre"
                                       and signes["pourpre"] >= SEUIL["pourpre"])


def genes_et_pommiers(gs, nourris):
    """Gène de profondeur par terre, et la nourriture des pommiers sur l'année écoulée."""
    genes, vivants = {}, Counter()
    for t in gs["tiles"]:
        for p in t.plants:
            if p.is_alive:
                vivants[_cle(p)] += est_arbre(p)
                try:
                    genes.setdefault(t.soil_type, []).append(p.gene("profondeur_racines"))
                except KeyError:
                    pass
    ans = [sum(v) / len(v) for v in nourris.values()]
    return dict(profondeur={k: moyenne(v) for k, v in genes.items()}, arbres=dict(+vivants),
                pommiers=[moyenne(ans), round(min(ans), 3), len(ans)] if ans else None)


def photo(gs, ms, ms_pont=()):
    vus = [(p, gs["eco"][t.tile_id]) for t in gs["tiles"] for p in t.plants if p.is_alive]
    saison = None
    signes = Counter()
    for p, eco in vus:
        for nom, signe in SIGNES.items():
            signes[nom] += signe(p, eco, saison) > 0.0
        if "pourpre" in SIGNES:
            signes["pourpre_pauvre"] += S.cause_pourpre(p) == "pauvre"
    jeunes = Counter(_cle(p) for p, _ in vus if p.age_years < 3.0)
    partout = [x for e in gs["eco"].values() if hasattr(e, "reseaux")
               for ligne in e.reseaux["parasite"] for x in ligne]
    parasite = moyenne(partout)
    return dict(plantes=len(vus), especes=dict(Counter(_cle(p) for p, _ in vus).most_common()),
                jeunes=dict(jeunes), **{f"part_{k}": round(v / max(1, len(vus)), 3) for k, v in signes.items()},
                parasite=parasite, parasite_plots=[sum(x > 0.05 for x in partout),
                                                   sum(x > 0.2 for x in partout),
                                                   round(max(partout, default=0.0), 3)],
                asphyxiees=dict(Counter(_cle(p) for p, eco in vus if S.asphyxie(p, eco, saison) > 0.0)),
                terre=terre(gs), ms=round(moyenne(ms)), ms_pont=round(moyenne(ms_pont)),
                ms_max=round(max(ms, default=0)), **sol_vu(gs))


def main():
    graine, n, sortie = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    pont = "pont" in sys.argv[4:]
    for texte in sys.argv[4:]:
        if texte != "pont":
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
    arbres, rouge, ms_pont, prises, nourris = Arbres(), Counter(), [], [], {}
    arbres.semaine(gs)
    tick, du_tick = moteur.tick_semaine, []

    def tick_chronometre():
        """Le tick, chronométré seul. Le serveur vide le journal ensuite : on en garde une copie."""
        t0 = time.process_time()
        log = tick()
        du_tick[:] = [1000 * (time.process_time() - t0), list(log)]
        return log
    moteur.tick_semaine = tick_chronometre
    with open(sortie, "w") as f:
        def ecrire(**d):
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
            f.flush()
        ecrire(graine=graine, reglages=sys.argv[4:], quand="ouverture", sem=0, posees=sorted(posees),
               basses=sorted(basses), **photo(gs, []))
        for i in range(1, n + 1):
            semaine = gs["week"]
            suivi.avant_tick(moteur)
            if pont:
                t0 = time.process_time()
                image = serveur.cmd_step_week({})
                json.dumps(image, sort_keys=True, separators=(",", ":"))
                ms_pont.append(1000 * (time.process_time() - t0))
                rougir(image["snapshot"], wiy_de(semaine), rouge)
            else:
                moteur.tick_semaine()
            ms.append(du_tick[0])
            log = du_tick[1]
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
            for mort in arbres.semaine(gs):
                ecrire(quand="arbre mort", sem=i, **mort)
            prises.append(bois_pris(gs))
            for t in gs["tiles"]:
                for p in t.plants:
                    if p.is_alive and _cle(p) == "pommier" and getattr(p, "nutrition_sentie", None):
                        nourris.setdefault(id(p), []).append(p.nutrition_sentie[0])
            betes.update(faune(gs))
            quand = QUAND.get(wiy_de(semaine))
            if quand or i == n:
                p = photo(gs, ms, ms_pont)
                if quand == "fin d'année":
                    p.update(genes_et_pommiers(gs, nourris), bois_pris=[
                        [moyenne(x[k] for x in prises), round(max(x[k] for x in prises), 3)]
                        for k in (0, 1)])
                    if rouge:
                        p["rouge"] = {q: [round(rouge[q, k] / rouge[q, "n"], 3)
                                          for k in ("porte", "montre", "pauvre")]
                                      for q in ("printemps", "été") if rouge[q, "n"]}
                    prises, nourris = [], {}
                    rouge.clear()
                ecrire(quand=quand or "fin", sem=i, pousses=dict(pousses), passages=dict(+passages),
                       perdues=sorted(posees - set(p["especes"])), levees=dict(levees), ms_39=ms_39,
                       sans_jeune=sorted(basses - set(p["jeunes"])),
                       faune={k: round(v / len(ms), 2) for k, v in betes.items()}, **p)
                ms, pousses, betes, levees = [], Counter(), Counter(), Counter()
                ms_pont = []
        ecrire(quand="chronique", **suivi.brut())


main()
