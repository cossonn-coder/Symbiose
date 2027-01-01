"""EX-18, EX-19, EX-20, EX-29, EX-30 : le temps commandé en cours de partie.

Chaque partie commandée a sa jumelle laissée à la nature, même graine. La partie s'ouvre
semaine 10 ; commander après `avant` semaines agit à partir de la suivante.
"""
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont, PontErreur
from commun import bilan, juger, memo, moyenne, sans_perf
from verdict import graines_visees, moteur_vise

MOTEUR = moteur_vise()
TROIS, DEUX, UNE = graines_visees(42, 7, 2026), graines_visees(42, 7), graines_visees(42)


def commander(p, **quoi):
    return p.envoyer("temps", op="commander", **quoi)


def releve(p, s):
    """Ce que la partie montre du temps et de ses effets."""
    sols = [t for tuile in s["temperature"].values() for ligne in tuile["t_sol"] for t in ligne]
    return {"semaine": s["week"], "weather": s["weather"], "ciel": s["ciel"],
            "commande": "temps_commande" in s,
            "eau": moyenne(p.champ("eau_haut")), "terre": moyenne(p.champ("temperature_sol")),
            "vent": moyenne(p.champ("vent")), "t_sol": sum(sols) / len(sols),
            "neige": min(t["snow"] for t in s["temperature"].values()),
            "neige_max": max(t["snow"] for t in s["temperature"].values()),
            "feuilles": {f"{a['species']} {a['tile']} {a['x_cm']} {a['y_cm']}":
                         (a["feuillage_bilan"], sum(x["intensity"] for x in a["leaf_symptoms"]
                                                    if x["cause"] == "grele"))
                         for a in s["plants"] if not a["dead"]}}


def partie(g, avant, apres, **commande):
    with Pont(MOTEUR) as p:
        p.init("full", g, essai_temps=True)
        for _ in range(avant):
            s = p.semaine()
        if commande:
            commander(p, **commande)
        for _ in range(apres):
            s = p.semaine()
        return releve(p, s)


def parties(graines, avant, apres, commandes):
    """{(graine, nom): relevé} ; la jumelle s'appelle « nature »."""
    demandes = [(g, nom) for g in graines for nom in ("nature", *commandes)]
    with ThreadPoolExecutor() as fils:
        return dict(zip(demandes, fils.map(lambda d: memo(
            MOTEUR, ["temps", d[0], avant, apres, commandes.get(d[1])],
            lambda: partie(d[0], avant, apres, **commandes.get(d[1], {}))), demandes)))


def evenements(*noms):
    return {n: {"evenement": n} for n in noms}


def ex18():
    p = parties(TROIS, 3, 4, evenements("pluie", "sec", "gel"))
    if {r["semaine"] for r in p.values()} != {17}:
        return None, "la lecture ne tombe pas semaine 17"
    pluie = [p[g, "pluie"]["eau"] - p[g, "nature"]["eau"] for g in TROIS]
    sec = [p[g, "sec"]["eau"] / p[g, "nature"]["eau"] for g in TROIS]
    gel = [p[g, "nature"]["terre"] - p[g, "gel"]["terre"] for g in TROIS]
    return (min(pluie) >= 0.4 and max(sec) <= 0.8 and min(gel) >= 8,
            f"pluie, eau + {min(pluie):.2f} au moins ; sec, eau × {max(sec):.2f} au plus ; "
            f"gel, terre {min(gel):.1f} °C plus froide au moins [n={len(TROIS)} graines]")


CURSEURS = {"doux": {"air_c": 31.0, "humidite": 0.25, "vent": 0.1, "pluie_mm": 0.0},
            "rude": {"air_c": -4.0, "humidite": 0.9, "vent": 1.3, "pluie_mm": 90.0}}
LECTURES = {"air_c": ("t_air", 0.5), "humidite": ("humidite_air", 0.03), "pluie_mm": ("pluie_mm", 1)}
# Le nom que le jeu donne aujourd'hui à chaque temps ; neige et redoux n'en ont pas encore.
NOMS = {"orage": "Orage", "canicule": "Canicule", "sec": "Sécheresse"}


def ex19():
    p = parties(DEUX, 3, 1, {**{n: {"curseurs": c} for n, c in CURSEURS.items()},
                             **evenements(*NOMS)})
    faux = []
    for g in DEUX:
        for nom, c in CURSEURS.items():
            r = p[g, nom]
            for curseur, (cle, marge) in LECTURES.items():
                lu = r["weather"].get(cle)
                if lu is None or abs(lu - c[curseur]) > marge:
                    faux.append(f"{nom}, graine {g} : weather.{cle} {lu}, curseur {c[curseur]}")
            force = r["weather"]["wind"]["force"]
            if abs(force - c["vent"]) > 0.05:
                faux.append(f"{nom}, graine {g} : vent {force}, curseur {c['vent']}")
        if not p[g, "rude"]["vent"] > p[g, "doux"]["vent"]:
            faux.append(f"graine {g} : le champ du vent ne suit pas le curseur")
        for nom in (*CURSEURS, *NOMS):
            r = p[g, nom]
            if r["ciel"]["evenement_courant"] != r["weather"]["kind"] \
                    or r["ciel"]["nebulosite"] != r["weather"]["nebulosite"]:
                faux.append(f"{nom}, graine {g} : ciel et weather se contredisent")
            if nom in NOMS and r["weather"]["kind"] != NOMS[nom]:
                faux.append(f"{nom}, graine {g} : le jeu affiche {r['weather']['kind']}")
            if not r["commande"]:
                faux.append(f"{nom}, graine {g} : rien ne dit que le temps est commandé")
        if p[g, "nature"]["commande"]:
            faux.append(f"graine {g} : la jumelle se dit commandée")
    return not faux, (f"{len(faux)} lecture(s) fausse(s)" + (f", dont {faux[0]}" if faux else "")
                      + f" ; {len(CURSEURS)} jeux de curseurs et {len(NOMS)} temps [n={len(DEUX)} graines]")


def suite_commandee(g, mode, liste=None):
    """12 semaines : gel commandé après 2 semaines, orage après 4, rendu après 6."""
    with Pont(MOTEUR) as p:
        p.init("full", g, essai_temps=True, **({"temps_commandes": liste} if mode == "rejouée" else {}))
        rendus = []
        for i in range(12):
            if mode == "commandée":
                if i == 2:
                    commander(p, evenement="gel")
                if i == 4:
                    commander(p, evenement="orage", curseurs={"air_c": 12.0})
                if i == 6:
                    p.envoyer("temps", op="rendre")
            # `temps_commande` décrit la commande, pas la partie : sa fin n'est connue qu'au rejeu.
            rendus.append({k: v for k, v in sans_perf(p.semaine()).items() if k != "temps_commande"})
        return rendus, p.envoyer("temps", op="lire")["commandes"]


def sans_annonce(s):
    """Le snapshot sans ce qui annonce les semaines à venir : en direct, le jeu ne peut pas
    annoncer une commande pas encore donnée ; rejoué avec la liste, il le peut."""
    return {**s, "weather": {k: v for k, v in s["weather"].items() if k != "signs"},
            "ciel": {k: s["ciel"][k] for k in ("evenement_courant", "nebulosite")}}


def ex20():
    def une(g):
        with ThreadPoolExecutor(3) as f:
            nature, a, b = f.map(lambda m: suite_commandee(g, m), ("nature", "commandée", "commandée"))
        rejouee, _ = suite_commandee(g, "rejouée", a[1])
        # L'humidité de l'air dépend aussi du jardin, que le gel a changé : hors comparaison.
        ciel = [[{k: v for k, v in s["weather"].items() if k != "humidite_air"} for s in x[6:]]
                for x in (nature[0], a[0])]
        change = any(x["weather"] != y["weather"] for x, y in zip(nature[0][2:6], a[0][2:6]))
        return [change, ciel[0] == ciel[1], a[0] == b[0],
                [*map(sans_annonce, a[0])] == [*map(sans_annonce, rejouee)], len(a[1])]
    with ThreadPoolExecutor() as fils:
        r = list(fils.map(lambda g: memo(MOTEUR, ["rendu", g], lambda: une(g)), DEUX))
    ok, mesure = bilan({
        "le temps commandé se voit d'abord": all(x[0] for x in r),
        "même temps que la jumelle dès la semaine rendue": all(x[1] for x in r),
        "deux parties aux mêmes commandes identiques": all(x[2] for x in r),
        "la liste relue rejoue la même partie": all(x[3] for x in r)})
    return ok, f"{mesure} ; {[x[4] for x in r]} commandes relues [n={len(DEUX)} graines]"


def ex29():
    p = parties(TROIS, 3, 2, evenements("neige", "grele", "orage"))
    points, abimees, froid = {}, [], []
    for g in TROIS:
        n, neige, grele, orage = (p[g, x] for x in ("nature", "neige", "grele", "orage"))
        froid.append(n["t_sol"] - neige["t_sol"])
        communes = set(n["feuilles"]) & set(grele["feuilles"])
        abimees.append(sum(grele["feuilles"][k][0] < n["feuilles"][k][0]
                           and grele["feuilles"][k][1] > n["feuilles"][k][1] for k in communes))
        points |= {
            f"graine {g} : sol blanc partout": neige["neige"] > 0,
            f"graine {g} : sol plus froid": froid[-1] > 0,
            f"graine {g} : feuilles abîmées par la grêle": abimees[-1] > 0,
            f"graine {g} : orage, plus d'eau": orage["eau"] > n["eau"],
            f"graine {g} : orage, plus de vent": orage["weather"]["wind"]["force"]
                > n["weather"]["wind"]["force"],
            f"graine {g} : pas de neige chez la jumelle": n["neige_max"] == 0}
    ok, mesure = bilan(points)
    return ok, (f"{mesure} ; manteau {min(p[g, 'neige']['neige'] for g in TROIS):.2f} au moins, sol "
                f"{min(froid):.1f} °C plus froid au moins, {abimees} plantes grêlées de plus que la jumelle")


def maitrise(g, mode):
    """Niveau de la fiche « météo » du joueur après 4 semaines de gel (semaines 14 à 17)."""
    options = {"naturel": {"temps_impose": {str(s): "gel" for s in (14, 15, 16, 17)}}}.get(
        mode, {"essai_temps": True})
    with Pont(MOTEUR) as p:
        p.init("full", g, **options)
        for i in range(7):
            if i == 3 and mode == "commandé":
                commander(p, evenement="gel")
            p.semaine()
        fiche = p.envoyer("encyclopedie", type="concept", cle="météo")["fiche"]
        return fiche["niveau_max"] if fiche else 0


def refus(g):
    with Pont(MOTEUR) as p:
        p.init("full", g)
        try:
            commander(p, evenement="gel")
        except PontErreur as e:
            return str(e).removeprefix("temps : ")
        return None


def ex30():
    with ThreadPoolExecutor() as fils:
        lignes = []
        for g in UNE:
            commande = fils.submit(maitrise, g, "commandé")
            nature, naturel = (fils.submit(maitrise, g, m) for m in ("nature", "naturel"))
            lignes.append((nature.result(), naturel.result(), commande.result(), refus(g)))
    if not all(naturel > nature for nature, naturel, _, _ in lignes):
        return None, f"même un gel naturel ne fait pas monter la maîtrise : {lignes}"
    ok, mesure = bilan({
        "la maîtrise monte comme pour un gel naturel": all(c == n for _, n, c, _ in lignes),
        "refusée hors essai, avec sa raison": all(r and len(r) > 10 and "inconnu" not in r
                                                  for *_, r in lignes)})
    return ok, (f"{mesure} ; niveau « météo » sans gel, gel naturel, gel commandé : "
                f"{[x[:3] for x in lignes]} ; refus : « {lignes[0][3]} »")


def si_connue(essai):
    """La commande existe-t-elle ? Le demander d'abord évite de jouer des parties pour rien."""
    def verifie():
        with Pont(MOTEUR) as p:
            p.init("smoke", 42, essai_temps=True)
            p.envoyer("temps", op="lire")
        return essai()
    return verifie


juger("EX-18", TROIS, "full", "temps commandé : pluie, sec, gel", si_connue(ex18))
juger("EX-19", DEUX, "full", "temps commandé : curseurs et événements", si_connue(ex19))
juger("EX-20", DEUX, "full", "temps commandé : gel, orage, puis rendu", si_connue(ex20))
juger("EX-29", TROIS, "full", "temps commandé : neige, grêle, orage", si_connue(ex29))
juger("EX-30", UNE, "full", "temps commandé : gel", si_connue(ex30))
