"""EX-13, 16, 17 et 31 : trois ans de `full` sans jardinier, relus par quatre exigences.

L'eau du haut se lit dans `eau_haut`. Tant qu'il manque, EX-13 et EX-16 sont non observables ;
leur mesure cite alors `humidite`, la réserve unique d'aujourd'hui, à titre indicatif.
EX-16 compare chaque rive aux mêmes parcelles d'une partie jumelle ouverte avec `sans_riviere`
(DEC-37, 2026-12-24). Une rive = les deux rangs d'une tuile le long d'un côté bordé par la rivière ;
une tuile d'angle en a donc deux.
"""
from collections import defaultdict

from client_pont import Pont
from commun import (AUTOMNE, GRAINES, JUIN_AOUT, SEMAINES_AN, Absent, garder, juger, moyenne,
                    par_graine, verdict, vivantes)
from verdict import moteur_vise, rendre

SEMAINES, DEUX_ANS = 156, 104
AVEC_RIVIERE = (7, 2026)        # EX-16 : aucune rivière ne borde le jardin de la graine 42
COTES = ("nord", "est", "sud", "ouest")
GORGE = 1.2
moteur = moteur_vise()


def rive(tuile, cote):
    """Indices des deux rangs de parcelles du côté `cote` (0 = nord, puis dans le sens horaire :
    vérifié au pont, la rivière du côté 2 longe le bas des tuiles du sud, celle du 3 la gauche)."""
    L, C = tuile["rows"], tuile["cols"]
    dedans = {0: lambda r, c: r < 2, 1: lambda r, c: c >= C - 2,
              2: lambda r, c: r >= L - 2, 3: lambda r, c: c < 2}[cote]
    return {r * C + c for r in range(L) for c in range(C) if dedans(r, c)}


def borde(tuile, cote, taille=2000):
    x, y = tuile["origin_x_cm"], tuile["origin_y_cm"]
    return {0: y == 0, 1: x + tuile["cols"] * 50 >= taille,
            2: y + tuile["rows"] * 50 >= taille, 3: x == 0}[cote]


def jouer(graine, duree, **options):
    with Pont(moteur) as pont:
        tuiles = pont.init("full", graine, **options)["world"]["tiles"]
        snap = pont.snapshot()
        cotes = [c["cote"] for c in snap["ceinture"] if c["type"] == "riviere"]
        mares = [t for t, flaques in snap["eau_surface"].items() if flaques]
        champ = "eau_haut" if "eau_haut" in pont.champs() else "humidite"
        semaines = []
        for _ in range(duree):
            snap = pont.semaine()
            eau = {t: g["values"] for t, g in pont.champ(champ).items()}
            rives = {f"{t['id']} {COTES[c]}": moyenne(eau[t["id"]][i] for i in rive(t, c))
                     for t in tuiles for c in cotes if borde(t, c)}
            semaines.append({
                "an": snap["year"], "semaine": snap["week_in_year"], "rives": rives,
                "gorgees": {t: (sum(x > GORGE for x in v), len(v)) for t, v in eau.items()},
                "flaques": {t: len(f) for t, f in snap["eau_surface"].items()},
                "champignons": {t: c for t, c in snap["carpophores"].items() if c},
                "tourbe": {n: len(vivantes(snap, n)) for n in ("Sphaigne", "Rossolis")}})
        return {"champ": champ, "mares": mares, "semaines": semaines,
                "roche": [t["id"] for t in tuiles if "roche" in str(t.get("profil"))]}


def jouer_sans_riviere(graine):
    return jouer(graine, DEUX_ANS, sans_riviere=True)


# ── Lecture ────────────────────────────────────────────────────────────────
parties = par_graine(lambda g: garder(moteur, "trois_ans", jouer, g, SEMAINES))
champ = parties[42]["champ"]


def conclure(ex, tenu, mesure, graines=GRAINES):
    if champ != "eau_haut":
        raise Absent(f"champ absent du pont : eau_haut ; aujourd'hui, sur `humidite` : {mesure}")
    rendre(ex, verdict(tenu), mesure, graines)


def ex13():
    parts = {}
    for g, partie in parties.items():
        n = total = 0
        for s in partie["semaines"]:
            if s["an"] in (2, 3) and s["semaine"] in JUIN_AOUT:
                for t, (gorgees, taille) in s["gorgees"].items():
                    if t not in partie["mares"] + partie["roche"]:
                        n, total = n + gorgees, total + taille
        parts[g] = n / total
    conclure("EX-13", max(parts.values()) <= 0.1, "parcelles gorgées en été, ans 2 et 3 : "
             + ", ".join(f"{g} → {p:.0%}" for g, p in parts.items()))


def ex16():
    jumelles = par_graine(lambda g: garder(moteur, "sans_riviere", jouer_sans_riviere, g),
                          AVEC_RIVIERE)
    eau = {}
    for g in AVEC_RIVIERE:
        avec, sans = ([s["rives"] for s in p["semaines"] if s["an"] == 2]
                      for p in (parties[g], jumelles[g]))
        if not avec[0] or not len(avec) == len(sans) == SEMAINES_AN:
            raise Absent(f"graine {g} : aucune rive, ou an 2 incomplet")
        if avec == sans:
            raise Absent(f"graine {g} : `sans_riviere` n'a aucun effet")
        for r in avec[0]:
            eau[g, r] = moyenne(s[r] for s in avec), moyenne(s[r] for s in sans)
    rapports = {cle: a / b for cle, (a, b) in eau.items()}
    conclure("EX-16", min(rapports.values()) >= 0.9, "eau du haut avec la rivière / sans : "
             + ", ".join(f"{g} {r} → {q:.1%} ({eau[g, r][0]:.3f}/{eau[g, r][1]:.3f})"
                         for (g, r), q in sorted(rapports.items(), key=lambda x: x[1])),
             AVEC_RIVIERE)


def ex17():
    """La mare = l'eau de surface des tuiles qui en portent à l'ouverture ; une flaque de pluie
    ailleurs dans le jardin ne compte pas."""
    mesures, tenu = [], True
    for g, partie in parties.items():
        s = partie["semaines"][DEUX_ANS - 1]
        mare = sum(s["flaques"].get(t, 0) for t in partie["mares"])
        tenu &= mare > 0 and min(s["tourbe"].values()) > 0
        mesures.append(f"{g} → mare de {mare} parcelles, " + ", ".join(
            f"{e} {n}" + ("" if n else " (disparue après %d semaines)" % (1 + max(
                (i for i, x in enumerate(partie["semaines"]) if x["tourbe"][e]), default=-1)))
            for e, n in s["tourbe"].items()))
    rendre("EX-17", verdict(tenu), " ; ".join(mesures), GRAINES)


def ex31():
    """Sortie = un champignon visible qui ne l'était pas la semaine d'avant, au même endroit."""
    tenu, mesures, reseaux_nommes = True, [], True
    for g, partie in parties.items():
        avant, tuiles_par_semaine, calendrier = set(), {}, defaultdict(set)
        for n, s in enumerate(partie["semaines"][:DEUX_ANS]):
            ici = {(t, c[0], c[1], c[7], c[6]): c for t, cs in s["champignons"].items() for c in cs}
            neufs = {k: c for k, c in ici.items() if k not in avant}
            avant = set(ici)
            if s["semaine"] in AUTOMNE and neufs:
                tuiles_par_semaine[n] = len({k[0] for k in neufs})
                for c in neufs.values():
                    # 9ᵉ élément attendu : le réseau. À défaut, son rôle local d'aujourd'hui.
                    reseaux_nommes &= len(c) > 8
                    calendrier[c[8] if len(c) > 8 else c[5]].add(n)
        plus = max(tuiles_par_semaine.values(), default=0)
        distincts = len({frozenset(c) for c in calendrier.values()})
        tenu &= 0 < plus <= 4 and distincts == len(calendrier) >= 2
        mesures.append(f"{g} → {len(tuiles_par_semaine)} semaines de sortie, au plus {plus} "
                       f"tuiles sur 8 la même semaine, réseaux vus : "
                       f"{', '.join(sorted(calendrier)) or 'aucun'}, {distincts} calendriers")
    if tenu and not reseaux_nommes:
        raise Absent("le réseau de chaque champignon manque au pont ; " + " ; ".join(mesures))
    rendre("EX-31", verdict(tenu), " ; ".join(mesures), GRAINES)


for ex, juge, graines in (("EX-13", ex13, GRAINES), ("EX-16", ex16, AVEC_RIVIERE),
                          ("EX-17", ex17, GRAINES), ("EX-31", ex31, GRAINES)):
    juger((ex,), graines, juge)
