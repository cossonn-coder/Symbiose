"""EX-2, 32, 33, 34, 35 : dix ans sans jardinier, trois graines, automate éteint.

Une partie de 520 semaines par graine, et la même sur le jeu de DÉPART de l'epic, lancées
ensemble : c'est le témoin du temps processeur. Le jeu de départ est donné par la variable
d'environnement SYMBIOSE_MOTEUR_DEPART (son dossier `code`) ; son empreinte est vérifiée.
En ligne de base, le jeu visé EST le jeu de départ : il est joué deux fois.
"""
import os
from collections import Counter

from client_pont import Pont, _empreinte
from commun import (ANNUELLES, ARBRES, GRAINES, SEMAINES_AN, Absent, garder, juger, moyenne,
                    par_graine, verdict, vivantes)
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from verdict import moteur_vise, rendre

SEMAINES = 520
EMPREINTE_DEPART = "2f62448aaa9011787d2408849d4f76a1d51a7731b8ff7633779428ed6264197c"
TIC = os.sysconf("SC_CLK_TCK")


def cpu(pont):
    """Secondes de processeur du serveur depuis son lancement."""
    champs = open(f"/proc/{pont._serveur.pid}/stat").read().rsplit(")", 1)[1].split()
    return (int(champs[11]) + int(champs[12])) / TIC


def resume(p):
    return {c: p.get(c) for c in ("name", "tile", "x_cm", "y_cm", "stage_name", "dead", "etat",
                                  "age_years", "cause_bilan", "vitalite", "reserves",
                                  "feuillage_bilan", "bilan", "strate", "cycle")}


def jouer(moteur, graine, temoin):
    """`temoin` : seul le temps compte, on ne garde rien d'autre."""
    with Pont(moteur) as pont:
        pont.init("full", graine)
        ouverture = pont.snapshot()
        temps, comptes, arbres, releves = [cpu(pont)], [], [], {0: ouverture["plants"]}
        for s in range(1, SEMAINES + 1):
            snap = pont.semaine()
            if s % SEMAINES_AN == 0:
                temps.append(cpu(pont))
            if temoin:
                continue
            comptes.append(Counter(p["name"] for p in vivantes(snap)))
            arbres.append([resume(p) for p in snap["plants"] if p["name"] in ARBRES])
            if s in (9, SEMAINES):        # semaine 19, plein été de l'an 1 ; dernière semaine
                releves[s] = snap["plants"]
        if temoin:
            return {"temps": temps}
        parasite = pont.champ("reseau_parasite") if "reseau_parasite" in pont.champs() else None
        return {"temps": temps, "comptes": comptes, "arbres": arbres, "parasite": parasite,
                "releves": {s: [resume(p) for p in r] for s, r in releves.items()},
                "ceinture": [c["type"] for c in ouverture["ceinture"]],
                "chronique": pont.envoyer("perf_report")["chronique"]["brut"]}


def moteur_depart(vise):
    if _empreinte(Path(vise).resolve()) == EMPREINTE_DEPART:
        return vise
    depart = os.environ.get("SYMBIOSE_MOTEUR_DEPART")
    if not depart:
        raise Absent("jeu de départ non fourni (variable SYMBIOSE_MOTEUR_DEPART)")
    if _empreinte(Path(depart).resolve()) != EMPREINTE_DEPART:
        raise Absent("SYMBIOSE_MOTEUR_DEPART ne contient pas le jeu de départ de l'epic")
    return depart


moteur = moteur_vise()
try:
    depart, manque = moteur_depart(moteur), None
except Absent as a:
    depart, manque = None, str(a)


def paire(graine):
    """La partie visée et son témoin, lancés ensemble (donc sous la même charge)."""
    with ThreadPoolExecutor(2) as fils:
        vise = fils.submit(jouer, moteur, graine, False)
        temoin = fils.submit(jouer, depart, graine, True) if depart else None
        return vise.result() | {"temoin": temoin.result()["temps"] if temoin else None}


# ── Lecture ────────────────────────────────────────────────────────────────
# Le nom gardé porte la présence du témoin : le fournir après coup relance la mesure.
parties = par_graine(lambda g: garder(moteur, f"dix_ans_{bool(depart)}", paire, g))
CYCLES = {p["cycle"] for g in GRAINES for p in parties[g]["releves"]["0"]} - {None}
BASSES = ("sol", "basse", "moyenne")
fin = {g: [p for p in parties[g]["releves"][str(SEMAINES)] if not p["dead"]] for g in GRAINES}


def posees(graine, strates=None):
    """Vivaces posées à l'ouverture (dans ces strates, s'il y en a). La valeur « vivace » de
    `cycle` est SUPPOSÉE, l'exigence ne donne que son nom ; tant qu'il manque, la liste vient de
    l'encyclopédie, à titre indicatif."""
    if CYCLES and "vivace" not in CYCLES:
        raise Absent(f"`cycle` ne dit jamais « vivace » : {sorted(map(str, CYCLES))}")
    return {p["name"] for p in parties[graine]["releves"]["0"]
            if (p["cycle"] == "vivace" if CYCLES else p["name"] not in ANNUELLES)
            and (strates is None or p["strate"] in strates)}


def conclure(ex, tenu, mesure):
    if not CYCLES:
        raise Absent("clé absente de plants[] : cycle ; aujourd'hui, vivaces d'après "
                     f"l'encyclopédie : {mesure}")
    rendre(ex, verdict(tenu), mesure, GRAINES)


def ex2():
    if manque:
        raise Absent(manque)
    dix = {g: parties[g]["temps"][-1] / parties[g]["temoin"][-1] for g in GRAINES}
    dernier = {g: (parties[g]["temps"][-1] - parties[g]["temps"][-2])
               / (parties[g]["temoin"][-1] - parties[g]["temoin"][-2]) for g in GRAINES}
    m10, m1 = moyenne(dix.values()), moyenne(dernier.values())
    rendre("EX-2", verdict(m10 <= 1.2 and m1 <= 1.2),
           f"rapport moyen {m10:.2f} sur dix ans, {m1:.2f} sur la dixième année [n=3 graines ; "
           f"par graine {', '.join(f'{r:.2f}' for r in dix.values())}] ; "
           f"{moyenne(parties[g]['temps'][-1] for g in GRAINES):.0f} s de processeur "
           f"pour dix ans", GRAINES)


CLES_ARBRES = {"aulne", "bouleau", "cerisier", "charme", "chene", "figuier", "frene", "hetre",
               "noisetier", "noyer", "pommier", "sapin", "saule"}
DU_PARASITE = {"maladie", "parasite", "racines"}


def morts_du_parasite(brut):
    """{jeune: n} d'après la chronique, qui seule dit de quoi un arbre est mort (`cause_bilan` ne
    nomme jamais le parasite). SUPPOSÉ : il y est compté, avec d'autres, sous « maladie »."""
    def compte(cle):
        return sum(n for an in brut["annees"] + [brut["en_cours"] or {}]
                   for espece, causes in an.get(cle, {}).items() if espece in CLES_ARBRES
                   for cause, n in causes.items() if cause in DU_PARASITE)
    return {True: compte("morts_jeunes"), False: compte("morts") - compte("morts_jeunes")}


def ex32():
    """La chronique ne dit pas QUEL arbre est mort de maladie : on compte donc au plus haut, dans
    chaque classe d'âge, les arbres sains quatre semaines avant leur mort, quelle qu'en soit la
    cause, sans dépasser le nombre de morts de maladie."""
    if any(parties[g]["parasite"] is None for g in GRAINES):
        raise Absent("champ absent du pont : reseau_parasite")
    maxi = {g: max(max(t["values"]) for t in parties[g]["parasite"].values()) for g in GRAINES}
    morts, fautes = {}, {}
    for g in GRAINES:
        pied = [{(a["name"], a["tile"], a["x_cm"], a["y_cm"]): a for a in s if not a["dead"]}
                for s in parties[g]["arbres"]]
        sains = Counter(pied[s - 1][cle]["age_years"] < 1 for s in range(4, len(pied))
                        for cle in pied[s - 1].keys() - pied[s].keys()
                        if pied[s - 4].get(cle, {}).get("etat") == "sain")
        malades = morts_du_parasite(parties[g]["chronique"])
        morts[g] = sum(malades.values())
        fautes[g] = sum(min(malades[j], sains[j]) for j in (True, False))
    rendre("EX-32", verdict(min(maxi[7], maxi[2026]) > 0.05 and not any(fautes.values())),
           "parasite au plus fort / arbres morts de maladie / dont peut-être sains un mois avant : "
           + ", ".join(f"{g} → {maxi[g]:.3f}/{morts[g]}/{fautes[g]}" for g in GRAINES), GRAINES)


def ex33():
    depart = {g: posees(g) for g in GRAINES}
    restent = {g: depart[g] & {p["name"] for p in fin[g]} for g in GRAINES}
    disparues = Counter(e for g in GRAINES for e in depart[g] - restent[g])
    conclure("EX-33", all(6 * len(restent[g]) >= 5 * len(depart[g]) for g in GRAINES),
             ", ".join(f"{g} → {len(restent[g])} espèces sur {len(depart[g])}" for g in GRAINES)
             + " ; disparues partout : "
             + (", ".join(sorted(e for e, n in disparues.items() if n == 3)) or "aucune"))


def ex34():
    tenu, mesures = True, []
    for g in GRAINES:
        basses = posees(g, BASSES)
        jeunes = basses & {p["name"] for p in fin[g] if p["age_years"] < 3}
        vieilles = (basses & {p["name"] for p in fin[g]}) - jeunes
        tenu &= 2 * len(jeunes) >= len(basses)
        mesures.append(f"{g} → {len(jeunes)} sur {len(basses)}, dont "
                       f"{len(basses - jeunes - vieilles)} disparues et {len(vieilles)} sans jeune")
    conclure("EX-34", tenu, "vivaces basses posées qui ont un pied de moins de 3 ans : "
             + " ; ".join(mesures))


def ex35():
    """Fin d'année = toutes les 52 semaines depuis l'ouverture (« 520 semaines, dix relevés »).
    Le jardin s'ouvrant en semaine 10, la fin d'année du calendrier (semaine 52) donne aussi dix
    relevés : elle est citée dans la mesure, hors du verdict."""
    def annees(graine, premiere):
        """[(année, espèce la plus nombreuse, ses pieds, sa part du jardin)]"""
        fins = parties[graine]["comptes"][premiere - 1::SEMAINES_AN]
        return [(an, *max(c.items(), key=lambda x: x[1]), max(c.values()) / sum(c.values()))
                for an, c in enumerate(fins, 1)]

    def fautes(releves):
        return [r for r in releves if r[2] > 100 or r[3] > 1 / 3]

    mesures, tenu = [], True
    for g in GRAINES:
        releves, calendrier = annees(g, SEMAINES_AN), annees(g, SEMAINES_AN - 10)
        assert len(releves) == len(calendrier) == 10
        tenu &= not fautes(releves)
        haut, part = max(releves, key=lambda r: r[2]), max(releves, key=lambda r: r[3])
        mesures.append(
            f"{g} → au plus {haut[2]} pieds ({haut[1]}, an {haut[0]}) et {part[3]:.0%} du jardin "
            f"({part[1]}, an {part[0]}), années hors seuil : "
            f"{', '.join(str(r[0]) for r in fautes(releves)) or 'aucune'} "
            f"(fin d'année du calendrier : "
            f"{', '.join(str(r[0]) for r in fautes(calendrier)) or 'aucune'})")
    rendre("EX-35", verdict(tenu), " ; ".join(mesures), GRAINES)


for ex, juge in (("EX-2", ex2), ("EX-32", ex32), ("EX-33", ex33), ("EX-34", ex34), ("EX-35", ex35)):
    juger((ex,), GRAINES, juge)
