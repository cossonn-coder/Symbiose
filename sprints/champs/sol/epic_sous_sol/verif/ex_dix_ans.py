"""EX-2, 32, 33, 34, 35 : dix ans sans jardinier, trois graines, automate éteint.

Une partie de 520 semaines par graine, et la même sur le jeu de DÉPART de l'epic, lancées
ensemble : c'est le témoin du temps processeur. Le jeu de départ est donné par la variable
d'environnement SYMBIOSE_MOTEUR_DEPART (son dossier `code`) ; son empreinte est vérifiée.
En ligne de base, le jeu visé EST le jeu de départ : il est joué deux fois.
"""
import os
from collections import Counter

from client_pont import Pont, _empreinte
from commun import (ANNUELLES, ARBRES, GRAINES, LIGNEUSES, SEMAINES_AN, Absent, garder, juger,
                    moyenne, par_graine, verdict, vivantes)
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
                                  "feuillage_bilan", "bilan")}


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
VIVACES = {p["name"] for p in parties[42]["releves"]["0"]} - ANNUELLES
fin = {g: [p for p in parties[g]["releves"][str(SEMAINES)] if not p["dead"]] for g in GRAINES}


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


def ex32():
    """Un arbre mort du parasite alors qu'il était sain quatre semaines avant."""
    if any(parties[g]["parasite"] is None for g in GRAINES):
        raise Absent("champ absent du pont : reseau_parasite")
    maxi = {g: max(max(t["values"]) for t in parties[g]["parasite"].values()) for g in GRAINES}
    fautes, morts = [], 0
    for g in GRAINES:
        semaines = parties[g]["arbres"]
        pied = [{(a["name"], a["tile"], a["x_cm"], a["y_cm"]): a for a in s if not a["dead"]}
                for s in semaines]
        for s in range(1, len(pied)):
            for cle in pied[s - 1].keys() - pied[s].keys():
                cause = str(pied[s - 1][cle]["cause_bilan"])
                if "parasite" in cause or "armillaire" in cause or "pourridi" in cause:
                    morts += 1
                    if pied[max(0, s - 4)].get(cle, {}).get("etat") == "sain":
                        fautes.append((g, cle[0], s))
    tient = [g for g in (7, 2026) if maxi[g] > 0.05]
    rendre("EX-32", verdict(len(tient) == 2 and not fautes),
           "parasite au plus fort : " + ", ".join(f"{g} → {m:.3f}" for g, m in maxi.items())
           + f" ; {morts} arbres morts du parasite, dont {len(fautes)} sains un mois avant "
           f"{fautes[:3] or ''}", GRAINES)


def ex33():
    restent = {g: VIVACES & {p["name"] for p in fin[g]} for g in GRAINES}
    disparues = Counter(e for g in GRAINES for e in VIVACES - restent[g])
    rendre("EX-33", verdict(min(map(len, restent.values())) >= 30),
           ", ".join(f"{g} → {len(r)}" for g, r in restent.items())
           + f" sur {len(VIVACES)} ; disparues partout : "
           + ", ".join(sorted(e for e, n in disparues.items() if n == 3)), GRAINES)


def ex34():
    parts, vieilles = {}, Counter()
    for g in GRAINES:
        jeune = {}
        for p in fin[g]:
            if p["name"] in VIVACES - LIGNEUSES:
                jeune[p["name"]] = jeune.get(p["name"], False) or p["age_years"] < 3
        parts[g] = (sum(jeune.values()), len(jeune))
        vieilles.update(e for e, j in jeune.items() if not j)
    rendre("EX-34", verdict(all(n and j / n >= 0.5 for j, n in parts.values())),
           "espèces herbacées avec un pied de moins de 3 ans : "
           + ", ".join(f"{g} → {j} sur {n}" for g, (j, n) in parts.items())
           + (f" ; sans jeune : {', '.join(sorted(vieilles))}" if vieilles else ""), GRAINES)


def ex35():
    """Jugée au bout des dix ans, comme UC-7 (« il laisse passer dix ans, puis lit »). Le texte
    ne dit pas si la borne vaut aussi en route : les pics sont donnés dans la mesure, sans
    entrer dans le verdict."""
    mesures, tenu = [], True
    for g in GRAINES:
        espece, n = Counter(p["name"] for p in fin[g]).most_common(1)[0]
        tenu &= n <= 100 and n <= len(fin[g]) / 3
        pic, qui = max((k, e) for c in parties[g]["comptes"] for e, k in c.items())
        part, de = max((k / sum(c.values()), e) for c in parties[g]["comptes"]
                       for e, k in c.items())
        mesures.append(f"{g} → {espece} {n} pieds sur {len(fin[g])} ({n / len(fin[g]):.0%}) ; "
                       f"en route, pics de {pic} pieds ({qui}) et de {part:.0%} ({de})")
    rendre("EX-35", verdict(tenu), " ; ".join(mesures), GRAINES)


for ex, juge in (("EX-2", ex2), ("EX-32", ex32), ("EX-33", ex33), ("EX-34", ex34), ("EX-35", ex35)):
    juger((ex,), GRAINES, juge)
